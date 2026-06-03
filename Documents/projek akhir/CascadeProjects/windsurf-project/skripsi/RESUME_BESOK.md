# RESUME BESOK — Lanjut Eval Skenario 1

> Tanggal terakhir: **12 Mei 2026, 22:10 WIB**
> Stop karena quota Gemini RPD habis + Groq TPD habis setelah 3 run eval hari ini.
> Reset quota:
> - **Gemini RPD** (500 req/hari): reset **13 Mei jam 14:00 WIB**
> - **Groq TPD** (100K tokens/hari): reset **13 Mei jam ~22:00 WIB** (24 jam dari saat habis)

---

## Status Per 12 Mei 2026 (Malam Ini)

### Sudah Dijalankan Hari Ini

- Run eval ke-3 `20260512_213540`: Step 1 OK, Step 2 semua NaN (Gemini quota habis)
- Run eval ke-4 `20260512_215444`: pakai Groq judge dari predictions_213540
  - **Step 1 statistik:** 19/25 predictions valid, 6 error (kuota Gemini LLM habis saat run sebelumnya)
  - **Step 2 statistik:** Groq TPD habis di ~70%, hanya 6-7 Q dapat skor lengkap
  - **Skor partial (n=6-7):** faithfulness 0.7513, answer_relevancy 0.8412, context_precision 0.8944, context_recall 1.0000
  - **Latency:** avg 4.59s, median 3.67s, min 2.99s, max 9.30s
- Script baru: `scripts/retry_failed_predictions.py` untuk regenerate 6 Q error saja (hemat quota)

### 6 Predictions Yang HARUS Di-regenerate

| id | category | question |
|---:|----------|----------|
| 5 | pendaftaran_sarjana | Kapan NPM mahasiswa baru diterbitkan dalam prosedur pendaftaran... |
| 6 | pendaftaran_pascasarjana | Bagaimana cara mendaftar program Pascasarjana Reguler di ITATS... |
| 7 | pendaftaran_pascasarjana | Apa ruang lingkup POS Pendaftaran MABA Pascasarjana di ITATS... |
| 8 | pendaftaran_pascasarjana | Apa peraturan yang menjadi dasar penerimaan MABA program Pascasarjana... |
| 21 | pindah_jalur | Bagaimana tahapan penghapusan dan penerbitan NPM baru saat pindah... |
| 25 | out_of_scope | Siapa nama Presiden Indonesia saat ini?... |

---

## 🎯 CHECKLIST BESOK (13 Mei 2026)

### Fase 1 — Jam ≥ 14:00 WIB (Gemini Reset)

**Step A: Regenerate 6 Q yang error pakai Gemini (hemat ~30 detik + ~6 request)**

```bash
cd /Users/revaldi/Documents/projek\ akhir/CascadeProjects/windsurf-project

# 1a. Cek vector store masih utuh (harus 68)
.venv/bin/python -c "from langchain_chroma import Chroma; from app.config import get_settings; from app.providers import get_embeddings; s = get_settings(); print('Chunks:', Chroma(collection_name=s.collection_name, embedding_function=get_embeddings(s), persist_directory=str(s.vector_dir))._collection.count())"

# 1b. Regenerate 6 Q yang [ERROR] saja
.venv/bin/python -m scripts.retry_failed_predictions \
    --input data/eval/results/predictions_20260512_215444.csv \
    --delay 6

# Output: predictions_retried_<TS>.csv di folder yang sama.
# Catat TS baru ini untuk Fase 2.
```

### Fase 2 — Jam ≥ 22:00 WIB (Groq Reset) — ATAU langsung setelah Fase 1 kalau pakai provider lain

**Step B: Re-judge 25 Q lengkap dengan Groq**

```bash
# Ganti <TS_RETRIED> dengan timestamp dari Step A
.venv/bin/python -m app.evaluation \
    --predictions-from data/eval/results/predictions_retried_<TS_RETRIED>.csv \
    --judge-provider groq \
    --judge-model llama-3.3-70b-versatile
```

**Estimasi:** ~10 menit. Akan konsumsi ~80K Groq tokens (masih dalam 100K limit).

**Alternatif kalau Groq TPD juga habis:** pakai Gemini judge (ganti flag ke `--judge-provider gemini --judge-model gemini-2.5-flash`).

### Fase 3 — Update Bab 4

**Step C: Update Bab 4 dengan skor aktual n=25**

Ganti placeholder `[X]` di `skripsi/bab4_hasil_pembahasan.md`:
- Tabel 4.4 (Skenario 1): 4 metrik RAGAS
- Tabel 4.7 (Latensi): mean, median, min, max, total
- Narasi 4.2.1 & 4.3: analisis per kategori (7 kategori)

**Step D: Generate grafik per kategori (Gambar 4.4)**

Lihat `tutorial.md` Bagian B.6.

### Fase 4 — Screenshot (Bisa Kapan Saja)

- Gambar 4.1: Terminal `python -m app.ingest --reset` ← sudah ada sample di `skripsi/ingest_output_sample.txt`
- Gambar 4.2: Swagger UI di `http://127.0.0.1:8000/docs`
- Gambar 4.3: Web UI + card sumber dokumen

### Fase 5 — Finishing

- Isi Tabel 3.1 (spek HW) di `skripsi/bab3_analisa_perancangan.md`
- Isi identitas di `skripsi/bagian_awal.md`

---

## Catatan Penting

- **JANGAN re-ingest** — vector store sudah valid (68 chunks).
- **JANGAN re-run `app.evaluation` dari awal** — predictions 19/25 sudah valid, cukup retry 6 Q error.
- Script `scripts/retry_failed_predictions.py` khusus dibuat untuk besok — 1x jalankan, selesai.
- **Keamanan:** GROQ_API_KEY `gsk_HIL3a...` sudah di-log di chat. Setelah selesai, **revoke key ini** di https://console.groq.com/keys
- **Tutorial lengkap:** `tutorial.md` di root proyek.

---

## Catatan Lama (Mei 5, 2026)

> Tanggal: **5 Mei 2026, 14:10 WIB**
> Dibuat karena Groq Free Tier TPD (Tokens Per Day) kehabisan di tengah full eval 25 Q.
> Quota reset setiap hari ke waktu yang sama (~14:00 WIB besok, 6 Mei 2026).

---

## 🔴 Apa yang Terjadi Hari Ini

1. Draft skripsi:
   - ✅ Bab 1 (Pendahuluan) — `skripsi/bab1_pendahuluan.md`
   - ✅ Bab 2 (Landasan Teori) — `skripsi/bab2_landasan_teori.md`
   - ✅ Bab 3 (Metodologi) — `skripsi/bab3_metodologi.md`
2. Evaluasi RAGAS:
   - ✅ Generate 25 jawaban (Step 1) — tersimpan di
     `data/eval/results/predictions_20260505_141045.csv`
   - ❌ RAGAS judge (Step 2) — **berhenti di job 43/100** karena
     Groq TPD habis (Limit: 100,000 tokens/hari untuk Llama 3.3 70B)
   - File partial dipindahkan ke folder
     `data/eval/results/partial_failed_20260505_141045/`

## 🟢 Apa yang Dilakukan BESOK (setelah quota reset)

### Opsi A — Re-run Full Eval (termudah)

Jalankan ulang full evaluation. Step 1 (generate) akan meregenerasi jawaban.

```bash
# Pastikan .env masih: LLM_PROVIDER=groq, LLM_MODEL=llama-3.3-70b-versatile
.venv/bin/python -m app.evaluation --delay 2
```

Estimasi waktu: ~20 menit. Token: akan habis lagi kalau dijalankan 2x dalam 1 hari.

### Opsi B — Gunakan Predictions Yang Sudah Ada (HEMAT TOKEN)

Predictions sudah tersimpan di
`predictions_20260505_141045.csv`. Yang diperlukan hanya rerun judge step.

**Catatan**: fitur `--predictions-file` belum ada. Tinggal minta Cascade
tambahkan flag tersebut ke `app/evaluation.py` sebelum run. Kira-kira 10
menit code change.

### Opsi C — Bypass: Judge pakai Gemini, Generate tetap Groq

Proper secara riset (pisah LLM generator & judge). Butuh code change di
`app/evaluation.py` untuk override `evaluator_llm` di `ragas.evaluate()`
pakai Gemini.

## ⚠️ Catatan Penting

- **Jangan run eval 2x dalam 1 hari** dengan LLM_MODEL yang sama di Groq
  free tier — pasti kena TPD lagi.
- Kalau perlu run banyak skenario (Skenario 2 & 3 di Bab 3), pakai
  `llama-3.1-8b-instant` (TPD 500K, 5× lebih besar).
- Atau split: 70B untuk final result, 8B untuk eksperimen.

## 📂 File Yang Harus Dijaga

- `data/eval/results/predictions_20260505_141045.csv` — 25 jawaban 70B
  (valid, bisa dipakai untuk judge besok)
- `data/eval/results/predictions_20260504_230037.csv` +
  `scores_20260504_230037.csv` — hasil smoke test 5 Q (baseline)

## 🎯 Next Sesion Quick Start

Buka Cascade, kirim:

```
lanjut full eval 25 Q (pakai predictions yang sudah ada)
```

Cascade akan:
1. Cek quota Groq (harusnya sudah reset)
2. Tambahkan fitur `--predictions-file` di `app/evaluation.py`
3. Re-run judge step only → ~15 menit
4. Lanjut draft Bab 4 dengan data konkret
