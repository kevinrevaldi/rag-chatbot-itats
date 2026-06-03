"""Ekstrak Tabel 4.6 (Skenario 3) dari mapping JSON + file scores_*.csv.

Pakai bersama scripts/run_chunk_topk_grid.py:

    .venv/bin/python -m scripts.extract_grid_results \\
        --mapping data/eval/results/grid_results_<TS>.json

Output:
1. Tabel Markdown 4.6 (siap copy ke skripsi/bab4_hasil_pembahasan.md).
2. Tabel latensi (untuk Tabel 4.7 versi Skenario 3).
3. CSV ringkas grid_summary_<TS>.csv di folder yang sama.

Kalau --mapping tidak diberikan, skrip otomatis pilih grid_results_*.json
terbaru di data/eval/results/.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT_DIR / "data" / "eval" / "results"

METRICS = ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]


def find_latest_mapping() -> Path:
    candidates = sorted(RESULTS_DIR.glob("grid_results_*.json"),
                        key=lambda p: p.stat().st_mtime)
    if not candidates:
        raise FileNotFoundError(
            "Tidak ada grid_results_*.json di data/eval/results/. "
            "Jalankan scripts.run_chunk_topk_grid dulu."
        )
    return candidates[-1]


def aggregate_run(scores_path: Path, predictions_path: Path | None) -> dict:
    """Hitung mean per metrik + statistik latensi untuk satu run."""
    out: dict[str, float | int | None] = {}
    if scores_path.exists():
        df = pd.read_csv(scores_path)
        for m in METRICS:
            out[m] = float(df[m].mean()) if m in df.columns else None
            out[f"{m}_n"] = int(df[m].notna().sum()) if m in df.columns else 0
        out["rows"] = int(len(df))
    else:
        for m in METRICS:
            out[m] = None
            out[f"{m}_n"] = 0
        out["rows"] = 0

    if predictions_path is not None and predictions_path.exists():
        dfp = pd.read_csv(predictions_path)
        if "latency_seconds" in dfp.columns:
            lat = dfp["latency_seconds"].dropna()
            out["latency_avg"] = float(lat.mean()) if len(lat) else None
            out["latency_median"] = float(lat.median()) if len(lat) else None
        else:
            out["latency_avg"] = None
            out["latency_median"] = None
    else:
        out["latency_avg"] = None
        out["latency_median"] = None

    return out


def fmt(x, digits: int = 4) -> str:
    return f"{x:.{digits}f}" if x is not None else "—"


def main() -> None:
    parser = argparse.ArgumentParser(description="Ekstrak Tabel 4.6 dari grid mapping.")
    parser.add_argument("--mapping", type=Path, default=None,
                        help="path grid_results_<TS>.json (default: yang paling baru)")
    parser.add_argument("--out", type=Path, default=None,
                        help="path CSV summary (default: grid_summary_<TS>.csv)")
    args = parser.parse_args()

    mapping_path = args.mapping or find_latest_mapping()
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    runs = mapping.get("runs", [])
    print(f"[INFO] Mapping  : {mapping_path.name}")
    print(f"[INFO] Generator: {mapping.get('llm_provider')}/{mapping.get('llm_model')}")
    print(f"[INFO] Judge    : {mapping.get('judge_provider')}/{mapping.get('judge_model')}")
    print(f"[INFO] Runs     : {len(runs)}")
    print()

    rows: list[dict] = []
    for r in runs:
        scores_file = r.get("scores_file")
        preds_file = r.get("predictions_file")
        if not scores_file:
            print(f"[WARN] chunk={r['chunk_size']}, top_k={r['top_k']}: tidak ada scores_file.")
            continue
        scores_path = RESULTS_DIR / scores_file
        preds_path = RESULTS_DIR / preds_file if preds_file else None
        agg = aggregate_run(scores_path, preds_path)
        rows.append({
            "chunk_size": r["chunk_size"],
            "chunk_overlap": r.get("chunk_overlap"),
            "top_k": r["top_k"],
            "rows": agg["rows"],
            **{m: agg[m] for m in METRICS},
            **{f"{m}_n": agg[f"{m}_n"] for m in METRICS},
            "latency_avg": agg["latency_avg"],
            "latency_median": agg["latency_median"],
            "ts": r.get("eval_ts"),
        })

    if not rows:
        print("[WARN] Tidak ada run valid untuk diagregat.")
        return

    df = pd.DataFrame(rows).sort_values(["chunk_size", "top_k"]).reset_index(drop=True)

    out_path = args.out or (mapping_path.parent / mapping_path.name.replace("grid_results_", "grid_summary_").replace(".json", ".csv"))
    df.to_csv(out_path, index=False)
    print(f"[INFO] CSV ringkas: {out_path}")
    print()

    print("=" * 70)
    print("TABEL 4.6 — Pengaruh Chunk Size dan Top-K (Skenario 3)")
    print("=" * 70)
    print()
    print("| Chunk Size | Top-K | Faithfulness | Answer Rel. | Ctx Prec. | Ctx Recall | n valid |")
    print("|-----------:|------:|-------------:|------------:|----------:|-----------:|--------:|")
    for _, row in df.iterrows():
        ns = [int(row[f"{m}_n"]) for m in METRICS]
        n_str = f"{min(ns)}/{int(row['rows'])}"
        is_baseline = row["chunk_size"] == 800 and row["top_k"] == 5
        cs_s = "**800**" if is_baseline else str(int(row["chunk_size"]))
        k_s = "**5**" if is_baseline else str(int(row["top_k"]))
        print(
            f"| {cs_s} | {k_s} | "
            f"{fmt(row['faithfulness'])} | {fmt(row['answer_relevancy'])} | "
            f"{fmt(row['context_precision'])} | {fmt(row['context_recall'])} | "
            f"{n_str} |"
        )
    print()
    print("> Catatan: baris **bold** = konfigurasi baseline (chunk_size=800, top_k=5).")
    print()

    print("=" * 70)
    print("LATENSI per Kombinasi (untuk Tabel 4.7 / narasi 4.3.4)")
    print("=" * 70)
    print()
    print("| Chunk Size | Top-K | Latensi Avg (s) | Latensi Median (s) |")
    print("|-----------:|------:|----------------:|-------------------:|")
    for _, row in df.iterrows():
        print(
            f"| {int(row['chunk_size'])} | {int(row['top_k'])} | "
            f"{fmt(row['latency_avg'], 2)} | {fmt(row['latency_median'], 2)} |"
        )
    print()

    df["mean_metric"] = df[METRICS].mean(axis=1)
    best = df.loc[df["mean_metric"].idxmax()]
    print("=" * 70)
    print("REKOMENDASI")
    print("=" * 70)
    print(f"Konfigurasi terbaik (mean 4 metrik): "
          f"chunk_size={int(best['chunk_size'])}, top_k={int(best['top_k'])} "
          f"-> mean={best['mean_metric']:.4f}")
    print()


if __name__ == "__main__":
    main()