"""Re-judge ulang seluruh predictions di grid mapping memakai judge lain.

Dipakai kalau judge run pertama gagal (mis. Gemini judge mengembalikan NaN
karena `LLMDidNotFinishException`). Skrip ini:
  1. Baca grid_results_<TS>.json terbaru (atau --mapping).
  2. Untuk tiap run, baca predictions_<TS>.csv → re-evaluate via RAGAS.
  3. Tulis scores_<TS>_rejudge.csv baru.
  4. Tulis grid_results_<TS>_rejudge.json yang menunjuk ke scores baru.

Pakai:
    .venv/bin/python -m scripts.rejudge_grid \
        --judge-provider groq \
        --judge-model llama-3.3-70b-versatile

Lalu ekstrak ulang dengan mapping baru:
    .venv/bin/python -m scripts.extract_grid_results \
        --mapping data/eval/results/grid_results_<TS>_rejudge.json
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pandas as pd

from app.config import DEFAULT_LLM_MODELS, VALID_LLM_PROVIDERS, get_settings
from app.evaluation import evaluate_with_ragas

ROOT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT_DIR / "data" / "eval" / "results"


def find_latest_mapping() -> Path:
    candidates = sorted(
        RESULTS_DIR.glob("grid_results_*.json"),
        key=lambda p: p.stat().st_mtime,
    )
    # Hindari file _rejudge supaya tidak loop dirinya sendiri.
    candidates = [p for p in candidates if "_rejudge" not in p.stem]
    if not candidates:
        raise FileNotFoundError("Tidak ada grid_results_*.json di data/eval/results/.")
    return candidates[-1]


def predictions_to_dataset(df: pd.DataFrame) -> list[dict]:
    """Konversi CSV predictions ke format yang diterima evaluate_with_ragas."""
    items: list[dict] = []
    for _, row in df.iterrows():
        contexts = row.get("retrieved_contexts", "")
        if isinstance(contexts, str):
            try:
                contexts_list = json.loads(contexts)
            except (json.JSONDecodeError, TypeError):
                contexts_list = [contexts] if contexts else []
        else:
            contexts_list = []

        items.append({
            "user_input": row["user_input"],
            "response": row.get("response", ""),
            "retrieved_contexts": contexts_list,
            "reference": row.get("reference", ""),
        })
    return items


def main() -> None:
    parser = argparse.ArgumentParser(description="Re-judge grid predictions.")
    parser.add_argument("--mapping", type=Path, default=None)
    parser.add_argument("--judge-provider", type=str, default="groq",
                        choices=sorted(VALID_LLM_PROVIDERS))
    parser.add_argument("--judge-model", type=str, default=None)
    parser.add_argument("--delay", type=float, default=2.0,
                        help="jeda detik antar run (cegah rate limit)")
    args = parser.parse_args()

    mapping_path = args.mapping or find_latest_mapping()
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    runs = mapping.get("runs", [])
    print(f"[INFO] Mapping input  : {mapping_path.name}")
    print(f"[INFO] Total runs     : {len(runs)}")

    base = get_settings()
    judge_provider = args.judge_provider.lower()
    judge_model = args.judge_model or DEFAULT_LLM_MODELS.get(judge_provider, base.llm_model)
    judge_settings = replace(base, llm_provider=judge_provider, llm_model=judge_model)
    print(f"[INFO] Judge          : {judge_provider}/{judge_model}")
    print()

    new_runs: list[dict] = []
    for i, run in enumerate(runs, 1):
        cs = run["chunk_size"]
        tk = run["top_k"]
        pred_file = run.get("predictions_file")
        if not pred_file:
            print(f"[{i}/{len(runs)}] chunk={cs}, top_k={tk}: predictions_file tidak ada, skip.")
            new_runs.append(run)
            continue

        pred_path = RESULTS_DIR / pred_file
        if not pred_path.exists():
            print(f"[{i}/{len(runs)}] chunk={cs}, top_k={tk}: {pred_file} tidak ditemukan, skip.")
            new_runs.append(run)
            continue

        print(f"[{i}/{len(runs)}] chunk={cs}, top_k={tk} → re-judge predictions {pred_file}")
        df = pd.read_csv(pred_path)
        dataset = predictions_to_dataset(df)

        try:
            scores_df = evaluate_with_ragas(dataset, settings=judge_settings)
        except Exception as e:  # noqa: BLE001
            print(f"  [ERROR] Re-judge gagal: {e!r}")
            new_runs.append(run)
            continue

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_scores_name = f"scores_{ts}_cs{cs}_k{tk}_rejudge.csv"
        new_scores_path = RESULTS_DIR / new_scores_name
        scores_df.to_csv(new_scores_path, index=False)
        valid = scores_df[
            ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]
        ].notna().all(axis=1).sum()
        print(f"  [OK] Saved: {new_scores_name} | valid={valid}/{len(scores_df)}")

        run_out = dict(run)
        run_out["scores_file"] = new_scores_name
        run_out["judge_provider"] = judge_provider
        run_out["judge_model"] = judge_model
        run_out["eval_ts_rejudge"] = ts
        new_runs.append(run_out)

        if i < len(runs) and args.delay > 0:
            time.sleep(args.delay)

    out_name = mapping_path.name.replace(".json", "_rejudge.json")
    out_path = RESULTS_DIR / out_name
    new_mapping = dict(mapping)
    new_mapping["runs"] = new_runs
    new_mapping["judge_provider"] = judge_provider
    new_mapping["judge_model"] = judge_model
    new_mapping["rejudge_ts"] = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path.write_text(json.dumps(new_mapping, indent=2, ensure_ascii=False))
    print()
    print(f"[OK] Mapping baru tersimpan: {out_path}")
    print()
    print("Ekstrak ulang dengan:")
    print(f"  .venv/bin/python -m scripts.extract_grid_results --mapping {out_path}")


if __name__ == "__main__":
    main()
