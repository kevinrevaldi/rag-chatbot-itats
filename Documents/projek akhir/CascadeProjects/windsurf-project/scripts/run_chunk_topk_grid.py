"""Helper untuk Skenario 3 (Tabel 4.6) — loop chunk_size × top_k otomatis.

Script ini:
1. Loop kombinasi chunk_size ∈ {400, 800, 1200} × top_k ∈ {3, 5, 7} (default).
2. Update `.env` (CHUNK_SIZE, CHUNK_OVERLAP=15% chunk_size, TOP_K).
3. Re-ingest HANYA saat chunk_size berubah (3 ingest, bukan 9).
4. Jalankan `python -m app.evaluation` untuk setiap kombinasi.
5. Simpan mapping kombinasi → timestamp output ke JSON, supaya
   `extract_grid_results.py` bisa langsung membentuk Tabel 4.6.
6. Resumable: skip kombinasi yang sudah ada di mapping JSON.

Cara pakai (default 9 kombinasi):

    .venv/bin/python -m scripts.run_chunk_topk_grid \\
        --judge-provider gemini \\
        --judge-model gemini-2.5-flash

Pilih kombinasi tertentu saja:

    .venv/bin/python -m scripts.run_chunk_topk_grid \\
        --chunk-sizes 400 800 \\
        --top-ks 5 \\
        --judge-provider gemini

Resume run yang terputus (otomatis baca mapping JSON terakhir):

    .venv/bin/python -m scripts.run_chunk_topk_grid --resume <PATH_JSON>
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"
RESULTS_DIR = ROOT_DIR / "data" / "eval" / "results"
LOGS_DIR = RESULTS_DIR  # log per run disimpan bareng csv supaya rapi


def update_env(updates: dict[str, str]) -> None:
    """Update key=value di .env (preserve baris lain)."""
    if not ENV_PATH.exists():
        raise FileNotFoundError(f"{ENV_PATH} tidak ditemukan.")
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    seen: set[str] = set()
    new_lines: list[str] = []
    for line in lines:
        m = re.match(r"^([A-Z_][A-Z0-9_]*)=", line)
        if m and m.group(1) in updates:
            new_lines.append(f"{m.group(1)}={updates[m.group(1)]}")
            seen.add(m.group(1))
        else:
            new_lines.append(line)
    # Append yang belum ada.
    for k, v in updates.items():
        if k not in seen:
            new_lines.append(f"{k}={v}")
    ENV_PATH.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def run_cmd(cmd: list[str], log_path: Path | None = None) -> int:
    """Jalankan command, stream output ke stdout + (opsional) log file."""
    print(f"\n[CMD] {' '.join(cmd)}")
    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("w", encoding="utf-8") as logf:
            proc = subprocess.Popen(
                cmd, cwd=str(ROOT_DIR), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1,
            )
            assert proc.stdout is not None
            for line in proc.stdout:
                sys.stdout.write(line)
                logf.write(line)
            return proc.wait()
    else:
        return subprocess.call(cmd, cwd=str(ROOT_DIR))


def latest_eval_ts() -> str | None:
    """Return timestamp string dari file scores_*.csv terbaru (after run)."""
    files = sorted(RESULTS_DIR.glob("scores_2*.csv"), key=lambda p: p.stat().st_mtime)
    if not files:
        return None
    m = re.match(r"scores_(\d{8}_\d{6})\.csv", files[-1].name)
    return m.group(1) if m else None


def main() -> None:
    parser = argparse.ArgumentParser(description="Grid runner untuk Skenario 3 Tabel 4.6")
    parser.add_argument("--chunk-sizes", type=int, nargs="+", default=[200, 400, 800],
                        help="daftar chunk_size yang akan diuji (default: 200 400 800)")
    parser.add_argument("--top-ks", type=int, nargs="+", default=[3, 5, 6],
                        help="daftar top_k yang akan diuji (default: 3 5 6)")
    parser.add_argument("--overlap-ratio", type=float, default=0.15,
                        help="rasio chunk_overlap / chunk_size (default: 0.15)")
    parser.add_argument("--llm-provider", default="gemini",
                        help="generator LLM (default: gemini)")
    parser.add_argument("--llm-model", default="gemini-2.5-flash",
                        help="generator model (default: gemini-2.5-flash)")
    parser.add_argument("--judge-provider", default="gemini",
                        help="judge LLM untuk RAGAS (default: gemini)")
    parser.add_argument("--judge-model", default="gemini-2.5-flash",
                        help="judge model (default: gemini-2.5-flash)")
    parser.add_argument("--delay", type=float, default=4.0,
                        help="--delay yang dikirim ke app.evaluation (default: 4)")
    parser.add_argument("--resume", type=Path, default=None,
                        help="path mapping JSON untuk resume run yang terputus")
    parser.add_argument("--dry-run", action="store_true",
                        help="hanya print rencana, tanpa eksekusi")
    args = parser.parse_args()

    # Setup mapping JSON.
    if args.resume is not None:
        mapping_path = args.resume
        if not mapping_path.exists():
            raise FileNotFoundError(f"Mapping JSON tidak ditemukan: {mapping_path}")
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
        print(f"[RESUME] Lanjutkan dari {mapping_path.name} ({len(mapping['runs'])} run sebelumnya).")
    else:
        ts_grid = datetime.now().strftime("%Y%m%d_%H%M%S")
        mapping_path = RESULTS_DIR / f"grid_results_{ts_grid}.json"
        mapping = {
            "started_at": ts_grid,
            "llm_provider": args.llm_provider,
            "llm_model": args.llm_model,
            "judge_provider": args.judge_provider,
            "judge_model": args.judge_model,
            "runs": [],
        }
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        mapping_path.write_text(json.dumps(mapping, indent=2), encoding="utf-8")

    done_keys = {(r["chunk_size"], r["top_k"]) for r in mapping["runs"]}

    # Bangun grid (chunk-major supaya ingest cuma 1x per chunk_size).
    plan: list[tuple[int, int]] = []
    for cs in args.chunk_sizes:
        for k in args.top_ks:
            if (cs, k) in done_keys:
                print(f"[SKIP] chunk={cs}, top_k={k} sudah ada di mapping.")
                continue
            plan.append((cs, k))

    if not plan:
        print("[INFO] Tidak ada kombinasi baru untuk dijalankan.")
        print(f"[INFO] Mapping: {mapping_path}")
        return

    print(f"[PLAN] {len(plan)} kombinasi akan dijalankan:")
    for cs, k in plan:
        print(f"   - chunk_size={cs}, top_k={k}")

    if args.dry_run:
        print("[DRY-RUN] Selesai. Hapus --dry-run untuk eksekusi.")
        return

    # Set generator LLM via .env (judge dilewatkan via CLI).
    update_env({"LLM_PROVIDER": args.llm_provider, "LLM_MODEL": args.llm_model})

    last_chunk: int | None = None
    for idx, (cs, k) in enumerate(plan, start=1):
        print(f"\n{'=' * 70}")
        print(f"[{idx}/{len(plan)}] chunk_size={cs}, top_k={k}")
        print(f"{'=' * 70}")

        overlap = int(round(cs * args.overlap_ratio))
        update_env({
            "CHUNK_SIZE": str(cs),
            "CHUNK_OVERLAP": str(overlap),
            "TOP_K": str(k),
        })

        # Re-ingest hanya kalau chunk_size berubah.
        if cs != last_chunk:
            ts_log = datetime.now().strftime("%Y%m%d_%H%M%S")
            ingest_log = LOGS_DIR / f"grid_ingest_chunk{cs}_{ts_log}.log"
            print(f"[INGEST] chunk_size={cs}, overlap={overlap} -> {ingest_log.name}")
            rc = run_cmd(
                [".venv/bin/python", "-m", "app.ingest", "--reset"],
                log_path=ingest_log,
            )
            if rc != 0:
                print(f"[FATAL] Ingest gagal (rc={rc}). Stop grid.")
                sys.exit(rc)
            last_chunk = cs
        else:
            print(f"[SKIP-INGEST] chunk_size sama ({cs}), reuse vector store.")

        # Jalankan eval.
        ts_log = datetime.now().strftime("%Y%m%d_%H%M%S")
        eval_log = LOGS_DIR / f"grid_eval_chunk{cs}_topk{k}_{ts_log}.log"
        rc = run_cmd(
            [
                ".venv/bin/python", "-m", "app.evaluation",
                "--delay", str(args.delay),
                "--judge-provider", args.judge_provider,
                "--judge-model", args.judge_model,
            ],
            log_path=eval_log,
        )

        eval_ts = latest_eval_ts()
        run_entry = {
            "chunk_size": cs,
            "chunk_overlap": overlap,
            "top_k": k,
            "exit_code": rc,
            "eval_ts": eval_ts,
            "eval_log": eval_log.name,
            "scores_file": f"scores_{eval_ts}.csv" if eval_ts else None,
            "predictions_file": f"predictions_{eval_ts}.csv" if eval_ts else None,
            "summary_file": f"summary_{eval_ts}.md" if eval_ts else None,
        }
        mapping["runs"].append(run_entry)
        mapping_path.write_text(json.dumps(mapping, indent=2), encoding="utf-8")

        if rc != 0:
            print(f"[WARN] Eval gagal/sebagian (rc={rc}). Lanjut ke kombinasi berikutnya.")
        else:
            print(f"[OK] Selesai. ts={eval_ts}, scores=scores_{eval_ts}.csv")

        # Jeda kecil antar run supaya rate limit lebih lega.
        time.sleep(2)

    print(f"\n{'=' * 70}")
    print(f"[DONE] {len(mapping['runs'])} run total tercatat di {mapping_path.name}")
    print(f"[NEXT] Ekstrak Tabel 4.6 dengan:")
    print(f"   .venv/bin/python -m scripts.extract_grid_results --mapping {mapping_path}")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()
