"""Evaluasi kuantitatif RAG Chatbot dengan RAGAS.

Metrik yang dihitung:
    - faithfulness        : apakah jawaban grounded di konteks (anti-halusinasi)
    - answer_relevancy    : apakah jawaban relevan dengan pertanyaan
    - context_precision   : apakah konteks relevan diurutkan paling atas
    - context_recall      : apakah info ground truth tercover di konteks

Cara pakai:
    python -m app.evaluation                                    # evaluasi semua pertanyaan
    python -m app.evaluation --max 5                            # batasi 5 pertanyaan (test cepat)
    python -m app.evaluation --dataset path.json
    python -m app.evaluation --skip-eval                        # cuma generate jawaban tanpa hitung metrik
    python -m app.evaluation --predictions-from prev.csv        # skip Step 1, langsung evaluasi pakai CSV lama
    python -m app.evaluation --judge-provider gemini            # override LLM provider untuk RAGAS judge
    python -m app.evaluation --judge-model gemini-2.5-flash     # override model judge

Output (di data/eval/results/):
    - predictions_<ts>.csv   : jawaban model + ground truth + konteks
    - scores_<ts>.csv        : skor metrik per pertanyaan
    - summary_<ts>.md        : ringkasan markdown (skor rata-rata + konfigurasi)
"""
from __future__ import annotations

import argparse
import ast
import json
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from datasets import Dataset
from tqdm import tqdm

from app.config import (
    DEFAULT_LLM_MODELS,
    ROOT_DIR,
    VALID_LLM_PROVIDERS,
    Settings,
    get_settings,
)
from app.providers import get_embeddings, get_llm
from app.rag import answer

DEFAULT_DATASET = ROOT_DIR / "data" / "eval" / "eval_dataset.json"
RESULTS_DIR = ROOT_DIR / "data" / "eval" / "results"


# --------- Step 1: Generate jawaban dengan RAG ---------
def load_dataset(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"Dataset harus berupa list of dict, dapat: {type(data)}")
    return data


def run_rag_predictions(
    items: list[dict[str, Any]], delay: float = 4.0
) -> list[dict[str, Any]]:
    """Untuk setiap pertanyaan, jalankan RAG dan kumpulkan jawaban + retrieved contexts.

    Args:
        items: list dict dengan key 'question' & 'ground_truth'.
        delay: jeda antar pertanyaan (detik) untuk menghindari rate limit free tier.
    """
    results: list[dict[str, Any]] = []
    for it in tqdm(items, desc="Generate jawaban"):
        question = it["question"]
        gt = it["ground_truth"]
        start = time.perf_counter()
        try:
            res = answer(question, history=[])
            contexts = res.contexts if res.contexts else [""]
            response_text = res.answer
        except Exception as e:  # noqa: BLE001
            print(f"\n[WARN] Gagal jawab id={it.get('id')}: {e}")
            contexts = [""]
            response_text = f"[ERROR] {e}"
        latency = time.perf_counter() - start

        results.append(
            {
                "id": it.get("id"),
                "category": it.get("category", ""),
                "user_input": question,
                "response": response_text,
                "retrieved_contexts": contexts,
                "reference": gt,
                "latency_seconds": round(latency, 3),
            }
        )
        if delay > 0:
            time.sleep(delay)
    return results


def load_predictions_from_csv(path: Path) -> list[dict[str, Any]]:
    """Muat predictions yang sudah pernah dihasilkan oleh `run_rag_predictions`.

    Berguna untuk re-run RAGAS judge tanpa membakar kuota API lagi pada Step 1.
    Kolom `retrieved_contexts` di CSV disimpan sebagai string repr list, jadi
    perlu di-parse balik dengan `ast.literal_eval`.
    """
    df = pd.read_csv(path)
    required = {"user_input", "response", "retrieved_contexts", "reference"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(
            f"CSV {path.name} tidak punya kolom wajib: {sorted(missing)}"
        )

    predictions: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        ctx_raw = row["retrieved_contexts"]
        if isinstance(ctx_raw, str):
            try:
                contexts = ast.literal_eval(ctx_raw)
                if not isinstance(contexts, list):
                    contexts = [str(ctx_raw)]
            except (ValueError, SyntaxError):
                contexts = [str(ctx_raw)]
        elif isinstance(ctx_raw, list):
            contexts = ctx_raw
        else:
            contexts = [""]

        try:
            latency = float(row.get("latency_seconds")) if pd.notna(row.get("latency_seconds")) else None
        except (TypeError, ValueError):
            latency = None
        predictions.append(
            {
                "id": row.get("id"),
                "category": row.get("category", ""),
                "user_input": str(row["user_input"]),
                "response": str(row["response"]),
                "retrieved_contexts": contexts,
                "reference": str(row["reference"]),
                "latency_seconds": latency,
            }
        )
    return predictions


# --------- Step 2: Hitung metrik RAGAS ---------
def evaluate_with_ragas(
    predictions: list[dict[str, Any]],
    settings: Settings | None = None,
) -> pd.DataFrame:
    # Import dilakukan lazy di sini agar `--skip-eval` tidak butuh ragas siap.
    from ragas import evaluate
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from ragas.llms import LangchainLLMWrapper
    from ragas.metrics import (
        answer_relevancy,
        context_precision,
        context_recall,
        faithfulness,
    )
    from ragas.run_config import RunConfig

    if settings is None:
        settings = get_settings()
    settings.validate()

    judge_llm = LangchainLLMWrapper(get_llm(settings))
    judge_emb = LangchainEmbeddingsWrapper(get_embeddings(settings))

    # Skip baris yang error sebelum diserahkan ke RAGAS
    clean = [p for p in predictions if not str(p["response"]).startswith("[ERROR]")]
    if not clean:
        raise RuntimeError("Tidak ada hasil valid untuk dievaluasi (semua error).")

    ds = Dataset.from_list(
        [
            {
                "user_input": p["user_input"],
                "response": p["response"],
                "retrieved_contexts": p["retrieved_contexts"],
                "reference": p["reference"],
            }
            for p in clean
        ]
    )

    # max_workers=1 supaya sequential & ramah rate limit free tier.
    run_config = RunConfig(max_workers=1, timeout=180, max_retries=3)

    print(f"\n[INFO] Mengevaluasi {len(clean)} pertanyaan dengan RAGAS")
    print(f"[INFO] Judge LLM: {settings.llm_provider} / {settings.llm_model}")
    print("[INFO] Setiap pertanyaan butuh ~4-8 LLM calls untuk metrik. Sabar ya…\n")

    result = evaluate(
        dataset=ds,
        metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
        llm=judge_llm,
        embeddings=judge_emb,
        run_config=run_config,
        raise_exceptions=False,
    )
    return result.to_pandas()


# --------- Step 3: Simpan output ---------
def save_results(
    predictions: list[dict[str, Any]],
    scores: pd.DataFrame | None,
    out_dir: Path,
    settings: Settings | None = None,
) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    if settings is None:
        settings = get_settings()
    paths: dict[str, Path] = {}

    pred_path = out_dir / f"predictions_{ts}.csv"
    pd.DataFrame(predictions).to_csv(pred_path, index=False)
    paths["predictions"] = pred_path

    summary_lines = [
        f"# Hasil Evaluasi RAG — {ts}",
        "",
        "## Konfigurasi",
        f"- LLM           : `{settings.llm_provider}` / `{settings.llm_model}`",
        f"- Embedding     : `{settings.embedding_provider}` / `{settings.embedding_model}`",
        f"- Top-K         : `{settings.top_k}`",
        f"- Chunk size    : `{settings.chunk_size}`",
        f"- Chunk overlap : `{settings.chunk_overlap}`",
        f"- Jumlah Q&A    : **{len(predictions)}**",
        "",
    ]

    # Statistik latensi (kecepatan respons RAG)
    latencies = [
        p.get("latency_seconds")
        for p in predictions
        if isinstance(p.get("latency_seconds"), (int, float))
    ]
    if latencies:
        lat_series = pd.Series(latencies)
        summary_lines += [
            "## Latensi (detik per pertanyaan)",
            "",
            "| Statistik | Nilai (detik) |",
            "|---|---|",
            f"| Rata-rata | {lat_series.mean():.2f} |",
            f"| Median    | {lat_series.median():.2f} |",
            f"| Minimum   | {lat_series.min():.2f} |",
            f"| Maksimum  | {lat_series.max():.2f} |",
            f"| Total     | {lat_series.sum():.2f} |",
            "",
        ]

    if scores is not None and not scores.empty:
        scores_path = out_dir / f"scores_{ts}.csv"
        scores.to_csv(scores_path, index=False)
        paths["scores"] = scores_path

        metric_cols = [
            c
            for c in scores.columns
            if c not in {"user_input", "response", "retrieved_contexts", "reference"}
            and pd.api.types.is_numeric_dtype(scores[c])
        ]
        means = {c: float(scores[c].mean(skipna=True)) for c in metric_cols}

        summary_lines += [
            "## Skor Rata-rata",
            "",
            "| Metrik | Skor |",
            "|---|---|",
        ]
        for k, v in means.items():
            summary_lines.append(f"| `{k}` | {v:.4f} |")
        summary_lines.append("")
    else:
        summary_lines += ["## Skor", "", "_(evaluasi RAGAS dilewati)_", ""]

    summary_lines.append("## File Output")
    for k, p in paths.items():
        summary_lines.append(f"- `{p.name}` ({k})")

    summary_path = out_dir / f"summary_{ts}.md"
    summary_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    paths["summary"] = summary_path

    return paths


# --------- CLI ---------
def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluasi RAG Chatbot dengan RAGAS")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET,
        help="path JSON dataset eval (default: data/eval/eval_dataset.json)",
    )
    parser.add_argument(
        "--max",
        type=int,
        default=None,
        help="batasi N pertanyaan untuk testing cepat (default: semua)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=4.0,
        help="jeda detik antar pertanyaan saat generate (hindari rate limit)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=RESULTS_DIR,
        help="folder output hasil (default: data/eval/results/)",
    )
    parser.add_argument(
        "--skip-eval",
        action="store_true",
        help="lewati hitung metrik RAGAS, hanya generate jawaban (debug)",
    )
    parser.add_argument(
        "--predictions-from",
        type=Path,
        default=None,
        help="path CSV predictions yang sudah ada; kalau diset, Step 1 (RAG) dilewati.",
    )
    parser.add_argument(
        "--judge-provider",
        type=str,
        default=None,
        choices=sorted(VALID_LLM_PROVIDERS),
        help="override LLM provider yang dipakai untuk RAGAS judge (default: ikut .env).",
    )
    parser.add_argument(
        "--judge-model",
        type=str,
        default=None,
        help="override model LLM untuk judge (default: model rekomendasi provider).",
    )
    args = parser.parse_args()

    # --- Step 1: predictions ---
    if args.predictions_from is not None:
        if not args.predictions_from.exists():
            raise FileNotFoundError(f"File CSV tidak ditemukan: {args.predictions_from}")
        print(f"[INFO] Memuat predictions dari {args.predictions_from.name} (skip Step 1).")
        predictions = load_predictions_from_csv(args.predictions_from)
        print(f"[INFO] {len(predictions)} predictions berhasil dimuat.")
    else:
        items = load_dataset(args.dataset)
        if args.max:
            items = items[: args.max]
        print(f"[INFO] Memuat {len(items)} pertanyaan dari {args.dataset.name}.")

        print("\n[STEP 1/2] Generate jawaban dengan RAG…")
        predictions = run_rag_predictions(items, delay=args.delay)

    # --- Step 2: RAGAS judge ---
    scores: pd.DataFrame | None = None
    judge_settings: Settings | None = None
    if not args.skip_eval:
        print("\n[STEP 2/2] Hitung metrik RAGAS…")
        if args.judge_provider is not None:
            base = get_settings()
            judge_provider = args.judge_provider.lower()
            judge_model = args.judge_model or DEFAULT_LLM_MODELS.get(judge_provider, base.llm_model)
            judge_settings = replace(base, llm_provider=judge_provider, llm_model=judge_model)
            print(
                f"[INFO] Override judge LLM: provider={judge_provider!r}, model={judge_model!r}"
            )
            scores = evaluate_with_ragas(predictions, settings=judge_settings)
        else:
            scores = evaluate_with_ragas(predictions)

    paths = save_results(predictions, scores, args.output, settings=judge_settings)

    print("\n=== FILE TERSIMPAN ===")
    for k, p in paths.items():
        print(f"  {k:12s}: {p}")
    print("\n=== RINGKASAN ===")
    print(paths["summary"].read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
