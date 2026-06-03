# Tutorial Lengkap — RAG Chatbot ITATS

Panduan praktis untuk **(A) menjalankan program** dan **(B) menjalankan evaluasi Bab 4** (kualitas jawaban + kecepatan respons) skripsi RAG Chatbot POS PPMB ITATS.

> Project path:
> `/Users/revaldi/Documents/projek akhir/CascadeProjects/windsurf-project`

---

## Daftar Isi

- [Bagian A — Menjalankan Program](#bagian-a--menjalankan-program)
  - [A.1 Prasyarat](#a1-prasyarat)
  - [A.2 Setup `.env` (API Key)](#a2-setup-env-api-key)
  - [A.3 Ingest Dokumen ke Vector Store](#a3-ingest-dokumen-ke-vector-store)
  - [A.4 Menjalankan Backend (FastAPI)](#a4-menjalankan-backend-fastapi)
  - [A.5 Mengakses Web UI](#a5-mengakses-web-ui)
  - [A.6 Test Lewat CLI (Opsional)](#a6-test-lewat-cli-opsional)
- [Bagian B — Evaluasi Bab 4 (Kualitas + Kecepatan)](#bagian-b--evaluasi-bab-4-kualitas--kecepatan)
  - [B.1 Konsep Singkat](#b1-konsep-singkat)
  - [B.2 Skenario 1: Baseline (25 Pertanyaan)](#b2-skenario-1-baseline-25-pertanyaan)
  - [B.3 Skenario 2: Variasi LLM (Bandingkan 4 Provider)](#b3-skenario-2-variasi-llm-bandingkan-4-provider)
  - [B.4 Skenario 3: Variasi Chunk Size & Top-K](#b4-skenario-3-variasi-chunk-size--top-k)
  - [B.5 Membaca Hasil Evaluasi](#b5-membaca-hasil-evaluasi)
  - [B.6 Generate Grafik untuk Bab 4](#b6-generate-grafik-untuk-bab-4)
  - [B.7 Hemat Kuota (Re-run Tanpa Bakar Token)](#b7-hemat-kuota-re-run-tanpa-bakar-token)
- [Bagian C — Troubleshooting](#bagian-c--troubleshooting)

---

## Bagian A — Menjalankan Program

### A.1 Prasyarat

| Item | Versi |
|------|-------|
| macOS / Linux / Windows | — |
| Python | 3.11+ |
| Virtual env | `.venv` (sudah ada di proyek) |
| API key Gemini | Wajib (free tier cukup) |

Cek versi Python:
```bash
python3 --version
```

### A.2 Setup `.env` (API Key)

File `.env` sudah ada di root proyek. Pastikan **minimal** isi berikut sudah benar:

```bash
# LLM (jawaban chatbot)
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash

# Embedding (vector representation dokumen)
EMBEDDING_PROVIDER=gemini
EMBEDDING_MODEL=models/gemini-embedding-001

# API key Gemini (dapat di https://aistudio.google.com/app/apikey)
GOOGLE_API_KEY=AIzaSy_xxx_GANTI_DENGAN_KEY_KAMU

# Parameter chunking & retrieval (default sudah optimal)
CHUNK_SIZE=800
CHUNK_OVERLAP=120
TOP_K=5
COLLECTION_NAME=kampus_akademik
DATA_DIR=data/raw
VECTOR_DIR=data/vector_store
```

**Cek status config:**
```bash
grep -E "^(LLM_|EMBEDDING_|TOP_K|CHUNK_)" .env
```

### A.3 Ingest Dokumen ke Vector Store

> **Skip langkah ini kalau vector store sudah ada** (cek folder `data/vector_store/` ada isinya). Tinggal langsung ke A.4.

Letakkan 6 PDF POS PPMB di `data/raw/`, lalu jalankan:

```bash
.venv/bin/python -m app.ingest --reset
```

Flag `--reset` akan menghapus dan membangun ulang vector store dari nol.

**Output yang muncul:**
```
[INFO] Memuat dokumen dari data/raw/...
[INFO] 6 file dimuat (26 halaman).
[INFO] Memecah teks menjadi chunks (size=800, overlap=120)...
[INFO] 68 chunks dihasilkan.
[INFO] Embedding 68 chunks dengan gemini-embedding-001...
[INFO] Tersimpan ke ChromaDB: data/vector_store/
[OK] Ingest selesai.
```

Estimasi waktu: **1–2 menit** (tergantung koneksi internet).

### A.4 Menjalankan Backend (FastAPI)

**Mode default (akses lokal saja):**
```bash
.venv/bin/python -m uvicorn app.api:app --host 127.0.0.1 --port 8000 --reload
```

**Mode jaringan (bisa diakses dari device lain di WiFi yang sama):**
```bash
.venv/bin/python -m uvicorn app.api:app --host 0.0.0.0 --port 8000 --reload
```

Untuk cek IP lokal:
```bash
ipconfig getifaddr en0
```
Lalu akses dari device lain: `http://<IP_LOKAL>:8000`

**Tanda server siap:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

**Cek API berjalan:**
```bash
curl http://127.0.0.1:8000/api/info
```

Output yang diharapkan (JSON):
```json
{
  "llm_provider": "gemini",
  "llm_model": "gemini-2.5-flash",
  "embedding_provider": "gemini",
  "embedding_model": "models/gemini-embedding-001",
  "top_k": 5,
  "collection": "kampus_akademik"
}
```

### A.5 Mengakses Web UI

Buka browser:
- **UI Chatbot:** http://127.0.0.1:8000
- **Dokumentasi API (Swagger):** http://127.0.0.1:8000/docs

**Coba 3 pertanyaan uji:**
1. "Apa syarat pendaftaran mahasiswa baru program Sarjana Reguler di ITATS?"
2. "Apa perbedaan RPL Tipe A1 dan A2?"
3. "Bagaimana prosedur pindah Program Studi sebelum perkuliahan dimulai?"

Setiap jawaban akan menampilkan **kartu sumber dokumen** (snippet + nomor halaman PDF asli).

### A.6 Test Lewat CLI (Opsional)

Tanpa server, langsung tanya lewat terminal:

```bash
.venv/bin/python -m app.rag
```

Ketik pertanyaan, lalu tekan Enter. Ketik `keluar` untuk berhenti.

---

## Bagian B — Evaluasi Bab 4 (Kualitas + Kecepatan)

### B.1 Konsep Singkat

Evaluasi Bab 4 mengukur **dua hal utama**:

**1. Kualitas Jawaban — 4 metrik RAGAS (0.0 – 1.0, makin tinggi makin baik):**

| Metrik | Arti | Batas Minimum (Tabel 3.9) |
|--------|------|---------------------------|
| `faithfulness` | Jawaban sesuai isi dokumen? (anti-halusinasi) | ≥ 0.80 |
| `answer_relevancy` | Jawaban relevan dengan pertanyaan? | ≥ 0.75 |
| `context_precision` | Chunk relevan ada di peringkat atas? | ≥ 0.75 |
| `context_recall` | Info ground truth tercover di chunk yang diambil? | ≥ 0.80 |

**2. Kecepatan Jawaban — latensi per pertanyaan (detik):**
- Rata-rata, median, minimum, maksimum, total
- Otomatis dicatat di kolom `latency_seconds` pada `predictions_<TS>.csv`

### B.2 Skenario 1: Baseline (25 Pertanyaan)

Konfigurasi default sesuai Tabel 3.7 di Bab 3.

**Step 1 — Pastikan server BACKEND TIDAK BERJALAN** (evaluasi pakai RAG langsung, bukan via HTTP):
```bash
pkill -f "uvicorn app.api:app"
```

**Step 2 — Jalankan evaluasi penuh:**

```bash
.venv/bin/python -m app.evaluation --delay 4
```

Penjelasan flag:
- `--delay 4` = jeda 4 detik antar pertanyaan (anti rate-limit Gemini free tier)

**Estimasi waktu:** ~10–15 menit (25 Q × ~25 detik per Q).

**Output yang muncul di terminal:**
```
[INFO] Memuat 25 pertanyaan dari eval_dataset.json.

[STEP 1/2] Generate jawaban dengan RAG…
Generate jawaban: 100%|████████| 25/25 [08:32<00:00]

[STEP 2/2] Hitung metrik RAGAS…
[INFO] Mengevaluasi 25 pertanyaan dengan RAGAS
[INFO] Judge LLM: gemini / gemini-2.5-flash
[INFO] Setiap pertanyaan butuh ~4-8 LLM calls untuk metrik. Sabar ya…

=== FILE TERSIMPAN ===
  predictions : data/eval/results/predictions_20260511_233045.csv
  scores      : data/eval/results/scores_20260511_233045.csv
  summary     : data/eval/results/summary_20260511_233045.md

=== RINGKASAN ===
# Hasil Evaluasi RAG — 20260511_233045
## Konfigurasi
- LLM           : `gemini` / `gemini-2.5-flash`
...
## Latensi (detik per pertanyaan)
| Statistik | Nilai (detik) |
|---|---|
| Rata-rata | 5.23 |
| Median    | 4.87 |
...
## Skor Rata-rata
| Metrik | Skor |
|---|---|
| `faithfulness` | 0.9420 |
| `answer_relevancy` | 0.8853 |
| `context_precision` | 0.9125 |
| `context_recall` | 0.9600 |
```

**Test cepat (5 pertanyaan saja):**
```bash
.venv/bin/python -m app.evaluation --max 5 --delay 2
```

### B.3 Skenario 2: Variasi LLM (Bandingkan 4 Provider)

Jalankan evaluasi yang sama dengan **4 provider berbeda** untuk membandingkan kualitas + kecepatan + biaya.

**Step-by-step:**

**(1) Gemini (default — sudah jalan di B.2)**

**(2) Groq:**
```bash
# Edit .env: ganti LLM_PROVIDER=groq dan LLM_MODEL=llama-3.3-70b-versatile
# Pastikan GROQ_API_KEY valid.
.venv/bin/python -m app.evaluation --delay 2
```

**(3) OpenAI:**
```bash
# Edit .env: ganti LLM_PROVIDER=openai dan LLM_MODEL=gpt-4o-mini
# Pastikan OPENAI_API_KEY valid.
.venv/bin/python -m app.evaluation --delay 2
```

**(4) Anthropic:**
```bash
# Edit .env: ganti LLM_PROVIDER=anthropic dan LLM_MODEL=claude-3-5-haiku-latest
# Pastikan ANTHROPIC_API_KEY valid.
.venv/bin/python -m app.evaluation --delay 2
```

**Tips:** simpan setiap hasil ke folder berbeda agar tidak tertukar:
```bash
.venv/bin/python -m app.evaluation --delay 2 --output data/eval/results/groq_run
```

Hasil ini akan mengisi **Tabel 4.5** dan **Tabel 4.7** di Bab 4.

### B.4 Skenario 3: Variasi Chunk Size & Top-K

Skenario ini menguji sensitivitas sistem terhadap parameter retrieval.

**Untuk setiap kombinasi `chunk_size × top_k`:**

**(1) Edit `.env`** — ubah `CHUNK_SIZE` dan `TOP_K`.

**(2) Re-ingest** vector store (chunk size berubah berarti chunks beda):
```bash
.venv/bin/python -m app.ingest --reset
```

**(3) Jalankan evaluasi:**
```bash
.venv/bin/python -m app.evaluation --delay 2 --output data/eval/results/chunk800_topk5
```

**Kombinasi yang harus diuji (Tabel 4.6 di Bab 4):**

| Chunk Size | Top-K | Folder Output |
|-----------:|------:|---------------|
| 400 | 3 | `chunk400_topk3` |
| 400 | 5 | `chunk400_topk5` |
| 400 | 7 | `chunk400_topk7` |
| 800 | 3 | `chunk800_topk3` |
| **800** | **5** | `chunk800_topk5` (baseline) |
| 800 | 7 | `chunk800_topk7` |
| 1200 | 3 | `chunk1200_topk3` |
| 1200 | 5 | `chunk1200_topk5` |
| 1200 | 7 | `chunk1200_topk7` |

**Saran:** kalau token terbatas, cukup jalankan 3 kombinasi paling kontras: `400/5`, `800/5`, `1200/5`.

### B.5 Membaca Hasil Evaluasi

Setiap run menghasilkan **3 file** di `data/eval/results/`:

**1. `predictions_<TS>.csv`** — jawaban model per pertanyaan
- Kolom: `id`, `category`, `user_input`, `response`, `retrieved_contexts`, `reference`, **`latency_seconds`**
- **Gunakan untuk:** analisis kualitatif jawaban + kecepatan per pertanyaan

**2. `scores_<TS>.csv`** — skor RAGAS per pertanyaan
- Kolom: `user_input`, `response`, `faithfulness`, `answer_relevancy`, `context_precision`, `context_recall`
- **Gunakan untuk:** tabel & grafik Bab 4, analisis per kategori

**3. `summary_<TS>.md`** — ringkasan markdown
- Berisi: konfigurasi run, **statistik latensi** (rata-rata, median, min, max, total), skor rata-rata
- **Gunakan untuk:** copy-paste ke Bab 4.2.1

**Contoh quick-look skor rata-rata via terminal:**
```bash
.venv/bin/python -c "
import pandas as pd
import glob
latest = sorted(glob.glob('data/eval/results/scores_*.csv'))[-1]
df = pd.read_csv(latest)
print(f'File: {latest}')
print(df[['faithfulness','answer_relevancy','context_precision','context_recall']].mean().round(4))
"
```

**Contoh quick-look latensi:**
```bash
.venv/bin/python -c "
import pandas as pd
import glob
latest = sorted(glob.glob('data/eval/results/predictions_*.csv'))[-1]
df = pd.read_csv(latest)
print(f'File: {latest}')
print(df['latency_seconds'].describe().round(2))
"
```

### B.6 Generate Grafik untuk Bab 4

**Gambar 4.4 — Grafik per kategori (4 subplot):**

```bash
.venv/bin/python <<'PY'
import glob
import pandas as pd
import matplotlib.pyplot as plt

# Ambil scores terbaru + predictions (untuk kategori)
latest_scores = sorted(glob.glob('data/eval/results/scores_*.csv'))[-1]
latest_pred = sorted(glob.glob('data/eval/results/predictions_*.csv'))[-1]

scores = pd.read_csv(latest_scores)
pred = pd.read_csv(latest_pred)

# Merge kategori dari predictions ke scores
scores['category'] = pred['category'].values[: len(scores)]

# Group by kategori → rata-rata
metrics = ['faithfulness', 'answer_relevancy', 'context_precision', 'context_recall']
grouped = scores.groupby('category')[metrics].mean()

# Simpan CSV per kategori
grouped.to_csv('data/eval/results/metrics_per_category.csv')

# Plot 4 subplot
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()
for i, m in enumerate(metrics):
    ax = axes[i]
    grouped[m].plot(kind='bar', ax=ax, color='steelblue')
    ax.set_title(m.replace('_', ' ').title(), fontsize=13)
    ax.set_xlabel('Kategori')
    ax.set_ylabel('Skor')
    ax.set_ylim(0, 1.05)
    mean_val = grouped[m].mean()
    ax.axhline(y=mean_val, color='red', linestyle='--', label=f'Mean: {mean_val:.3f}')
    ax.legend(loc='lower right')
    ax.tick_params(axis='x', rotation=30)
plt.tight_layout()
out = 'data/eval/results/figure_4_4_metrics_per_category.png'
plt.savefig(out, dpi=300, bbox_inches='tight')
print(f'Gambar 4.4 disimpan: {out}')
print(f'CSV per kategori: data/eval/results/metrics_per_category.csv')
PY
```

**Grafik latensi per pertanyaan (bonus untuk Bab 4.3):**

```bash
.venv/bin/python <<'PY'
import glob
import pandas as pd
import matplotlib.pyplot as plt

latest = sorted(glob.glob('data/eval/results/predictions_*.csv'))[-1]
df = pd.read_csv(latest)

fig, ax = plt.subplots(figsize=(12, 5))
ax.bar(df['id'], df['latency_seconds'], color='teal')
ax.axhline(y=df['latency_seconds'].mean(), color='red', linestyle='--',
           label=f'Rata-rata: {df["latency_seconds"].mean():.2f}s')
ax.set_xlabel('ID Pertanyaan')
ax.set_ylabel('Latensi (detik)')
ax.set_title('Kecepatan Respons RAG per Pertanyaan')
ax.legend()
plt.tight_layout()
out = 'data/eval/results/figure_latency_per_question.png'
plt.savefig(out, dpi=300, bbox_inches='tight')
print(f'Grafik latensi disimpan: {out}')
PY
```

### B.7 Hemat Kuota (Re-run Tanpa Bakar Token)

Kalau kamu mau **re-run RAGAS judge saja** tanpa generate jawaban ulang (hemat token):

```bash
.venv/bin/python -m app.evaluation \
  --predictions-from data/eval/results/predictions_20260511_233045.csv
```

Ganti `<TS>` dengan timestamp file predictions yang sudah ada.

Bisa juga **pakai judge LLM yang berbeda** (mis. generate dengan Groq, judge dengan Gemini):
```bash
.venv/bin/python -m app.evaluation \
  --predictions-from data/eval/results/predictions_20260511_233045.csv \
  --judge-provider gemini \
  --judge-model gemini-2.5-flash
```

---

## Bagian C — Troubleshooting

### Error: `GOOGLE_API_KEY tidak diset`
**Solusi:** Generate API key di https://aistudio.google.com/app/apikey, paste ke `.env`.

### Error: `401 AuthenticationError` (Groq/OpenAI/Anthropic)
**Penyebab:** API key invalid atau di-revoke.
**Solusi:** Generate ulang di console provider yang bersangkutan.

### Error: `RateLimitError` saat evaluasi
**Penyebab:** Free tier quota tercapai (Gemini: 15 RPM, Groq: TPD harian).
**Solusi:**
1. Naikkan `--delay 4` jadi `--delay 8`.
2. Tunggu quota reset (biasanya 1 menit untuk RPM, 24 jam untuk TPD).
3. Pakai `--predictions-from` untuk skip Step 1.

### Server tidak start (port 8000 sudah dipakai)
```bash
# Cek proses yang pakai port 8000
lsof -i :8000

# Kill proses tersebut
pkill -f "uvicorn app.api:app"
```

### Vector store error / empty results
```bash
# Re-ingest dari nol
.venv/bin/python -m app.ingest --reset
```

### `.venv` tidak ada / corrupt
```bash
# Bikin venv baru
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Mau cek struktur output evaluasi
```bash
ls -la data/eval/results/
```

---

## Quick Reference (Copy-Paste Ready)

```bash
# 1. Start server (akses lokal)
.venv/bin/python -m uvicorn app.api:app --host 127.0.0.1 --port 8000 --reload

# 2. Start server (akses jaringan)
.venv/bin/python -m uvicorn app.api:app --host 0.0.0.0 --port 8000 --reload

# 3. Ingest ulang dokumen
.venv/bin/python -m app.ingest --reset

# 4. Eval baseline 25 Q (Bab 4 Skenario 1)
.venv/bin/python -m app.evaluation --delay 4

# 5. Eval cepat 5 Q (smoke test)
.venv/bin/python -m app.evaluation --max 5 --delay 2

# 6. Re-run judge saja (hemat token)
.venv/bin/python -m app.evaluation --predictions-from data/eval/results/predictions_<TS>.csv

# 7. CLI chatbot (tanpa UI)
.venv/bin/python -m app.rag

# 8. Cek API info
curl http://127.0.0.1:8000/api/info
```

---

**Catatan penting untuk skripsi:**
- File `summary_<TS>.md` adalah tempat utama untuk menyalin angka ke **Tabel 4.4** dan deskripsi 4.2.1.
- File `predictions_<TS>.csv` kolom `latency_seconds` adalah data utama untuk **Tabel 4.7** (perbandingan kecepatan).
- File `metrics_per_category.csv` dipakai untuk **Tabel analisis per kategori** dan **Gambar 4.4**.
- Selalu **catat timestamp run** di Bab 4 untuk reproducibility.
