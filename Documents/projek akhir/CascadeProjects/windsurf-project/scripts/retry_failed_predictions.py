"""Regenerate HANYA predictions yang response-nya [ERROR].

Cara pakai (dari root proyek):
    .venv/bin/python -m scripts.retry_failed_predictions \
        --input data/eval/results/predictions_20260512_215444.csv \
        --delay 6

Alur:
    1. Load predictions lama dari CSV.
    2. Filter baris yang response-nya diawali "[ERROR]".
    3. Re-run `answer()` untuk baris itu saja (hemat kuota).
    4. Merge hasil baru + baris valid lama.
    5. Simpan sebagai `predictions_retried_<ts>.csv` di folder yang sama.

Setelah dapat CSV baru, jalankan RAGAS judge seperti biasa:
    .venv/bin/python -m app.evaluation \
        --predictions-from data/eval/results/predictions_retried_<TS>.csv \
        --judge-provider groq \
        --judge-model llama-3.3-70b-versatile
"""
from __future__ import annotations

import argparse
import ast
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from app.rag import answer


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--input",
        required=True,
        help="Path ke predictions CSV yang ingin di-retry.",
    )
    p.add_argument(
        "--delay",
        type=float,
        default=6.0,
        help="Jeda detik antar retry (anti rate-limit). Default: 6.",
    )
    p.add_argument(
        "--output-dir",
        default=None,
        help="Folder output. Default: folder yang sama dengan --input.",
    )
    return p.parse_args()


def _parse_contexts(raw):
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str):
        try:
            parsed = ast.literal_eval(raw)
            return parsed if isinstance(parsed, list) else [str(raw)]
        except (ValueError, SyntaxError):
            return [str(raw)]
    return [""]


def main() -> None:
    args = parse_args()
    input_path = Path(args.input).resolve()
    if not input_path.exists():
        raise SystemExit(f"File tidak ditemukan: {input_path}")

    out_dir = Path(args.output_dir).resolve() if args.output_dir else input_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[INFO] Load predictions dari: {input_path.name}")
    df = pd.read_csv(input_path)
    total = len(df)

    err_mask = df["response"].astype(str).str.startswith("[ERROR]")
    err_df = df[err_mask].copy()
    ok_df = df[~err_mask].copy()
    n_err = len(err_df)
    n_ok = len(ok_df)

    print(f"[INFO] Total baris : {total}")
    print(f"[INFO] Valid       : {n_ok}")
    print(f"[INFO] Error (retry): {n_err}")
    if n_err == 0:
        print("[OK] Tidak ada baris error. Tidak perlu retry.")
        return

    print(f"\n[INFO] Retry {n_err} pertanyaan dengan delay {args.delay}s...\n")
    for idx, row in tqdm(
        err_df.iterrows(), total=n_err, desc="Retry generate"
    ):
        question = str(row["user_input"])
        start = time.perf_counter()
        try:
            res = answer(question, history=[])
            contexts = res.contexts if res.contexts else [""]
            response_text = res.answer
        except Exception as e:  # noqa: BLE001
            print(f"\n[WARN] Masih gagal id={row.get('id')}: {e}")
            contexts = [""]
            response_text = f"[ERROR] {e}"
        latency = round(time.perf_counter() - start, 3)

        err_df.at[idx, "response"] = response_text
        err_df.at[idx, "retrieved_contexts"] = str(contexts)
        err_df.at[idx, "latency_seconds"] = latency

        if args.delay > 0:
            time.sleep(args.delay)

    # Merge kembali, jaga urutan asli berdasarkan id kalau ada, lalu index
    merged = pd.concat([ok_df, err_df], axis=0)
    if "id" in merged.columns:
        merged = merged.sort_values("id").reset_index(drop=True)
    else:
        merged = merged.sort_index()

    # Verifikasi jumlah baris retry yang sekarang valid
    still_err = merged["response"].astype(str).str.startswith("[ERROR]").sum()
    now_valid = total - still_err

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_dir / f"predictions_retried_{ts}.csv"
    merged.to_csv(out_path, index=False)

    print("\n=== RESULT ===")
    print(f"Total baris : {total}")
    print(f"Valid akhir : {now_valid}")
    print(f"Masih error : {still_err}")
    print(f"\n[OK] Tersimpan: {out_path}")
    print("\nLangkah selanjutnya:")
    print(
        f"  .venv/bin/python -m app.evaluation \\\n"
        f"      --predictions-from {out_path.relative_to(Path.cwd()) if out_path.is_relative_to(Path.cwd()) else out_path} \\\n"
        f"      --judge-provider groq \\\n"
        f"      --judge-model llama-3.3-70b-versatile"
    )


if __name__ == "__main__":
    main()
