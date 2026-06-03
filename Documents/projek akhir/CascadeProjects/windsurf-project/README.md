# RAG Chatbot Akademik 🎓

Chatbot berbasis **Retrieval-Augmented Generation (RAG)** untuk menjawab
pertanyaan seputar **Prosedur Operasi Standar (POS) Bagian Promosi dan
Penerimaan Mahasiswa Baru (PPMB) ITATS** — mencakup pendaftaran MABA
Sarjana/Pascasarjana, Rekognisi Pembelajaran Lampau (RPL), penggantian
NPM/pindah jalur, dan pindah tahun ajaran — dalam **Bahasa Indonesia**.

## 🧠 Arsitektur

```
Dokumen (PDF/DOCX/TXT)
        │
        ▼
   [ Loader ] ──► [ Splitter ] ──► [ Embedding (Gemini) ] ──► [ ChromaDB ]
                                                                   │
User question ──► [ Embedding ] ──► [ Similarity Search top-K ] ◄──┘
                                            │
                                            ▼
                              [ Prompt + Context + History ]
                                            │
                                            ▼
                              [ LLM Gemini 2.5 Flash ]
                                            │
                                            ▼
                              Jawaban + Daftar Sumber
```

## 🧰 Teknologi

| Komponen     | Pilihan                                                                          |
| ------------ | -------------------------------------------------------------------------------- |
| Bahasa       | Python 3.11+                                                                     |
| Framework    | LangChain                                                                        |
| LLM          | **Multi-provider**: Google Gemini / OpenAI / Anthropic Claude (pilih via `.env`) |
| Embedding    | **Multi-provider**: Google Gemini / OpenAI                                       |
| Vector DB    | ChromaDB (local, persistent)                                                     |
| UI           | Streamlit                                                                        |

### Pilih provider via `.env`

```env
LLM_PROVIDER=gemini          # gemini | openai | anthropic
EMBEDDING_PROVIDER=gemini    # gemini | openai
LLM_MODEL=                   # kosongkan = pakai default per provider
EMBEDDING_MODEL=
GOOGLE_API_KEY=...
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
```

**Default model per provider:**

| Provider    | LLM default               | Embedding default              | Catatan                             |
| ----------- | ------------------------- | ------------------------------ | ----------------------------------- |
| `gemini`    | `gemini-2.5-flash`        | `models/gemini-embedding-001`  | Gratis tier (RPM/RPD terbatas)      |
| `openai`    | `gpt-4o-mini`             | `text-embedding-3-small`       | Berbayar                            |
| `anthropic` | `claude-3-5-haiku-latest` | _(pakai gemini/openai)_        | Berbayar                            |
| `groq`      | `llama-3.3-70b-versatile` | _(pakai gemini/openai)_        | **Gratis** ~14.400 RPD, super cepat |

⚠️ Saat **mengganti `EMBEDDING_PROVIDER`**, dimensi vektor akan berubah →
**wajib** jalankan ulang ingest dengan reset:

```bash
python -m app.ingest --reset
```

## 📁 Struktur Folder

```
.
├── app/
│   ├── config.py          # konfigurasi & env loader
│   ├── providers.py       # factory LLM & Embedding (gemini/openai/anthropic)
│   ├── prompts.py         # template prompt Bahasa Indonesia
│   ├── ingest.py          # pipeline: load → chunk → embed → simpan
│   ├── rag.py             # pipeline: retrieve → generate
│   ├── evaluation.py      # evaluasi RAGAS (faithfulness, relevancy, dll)
│   └── api.py             # FastAPI: /api/chat, /api/info, serve web/
├── web/
│   └── index.html         # Web UI modern (Tailwind + dark theme)
├── ui/
│   └── streamlit_app.py   # UI chat alternatif (Streamlit)
├── data/
│   ├── raw/               # ⬅️ taruh dokumen kamu di sini
│   ├── vector_store/      # index ChromaDB (auto-generated)
│   └── eval/
│       ├── eval_dataset.json   # 25 Q&A ground truth
│       └── results/            # output evaluasi RAGAS (auto-generated)
├── .env.example
├── requirements.txt
└── README.md
```

## 🚀 Cara Menjalankan (5 langkah)

### 1) Siapkan Python environment

```bash
python -m venv .venv
source .venv/bin/activate           # macOS / Linux
# .venv\Scripts\activate            # Windows

pip install -r requirements.txt
```

### 2) Dapatkan API key Gemini (gratis)

- Buka https://aistudio.google.com/app/apikey
- Klik **Create API key** → salin.

### 3) Buat file `.env`

```bash
cp .env.example .env
```

Lalu edit `.env`:

```
GOOGLE_API_KEY=PASTE_API_KEY_KAMU_DI_SINI
```

### 4) Tambahkan dokumen sumber

Letakkan file PDF / DOCX / TXT / MD ke folder `data/raw/`.
Proyek ini menggunakan enam berkas POS PPMB ITATS sebagai contoh
*knowledge base*.

Lalu jalankan **ingest**:

```bash
python -m app.ingest          # ingest semua file di data/raw
# atau
python -m app.ingest --reset  # hapus index lama lalu ingest ulang
```

### 5) Jalankan chatbot

**Web UI modern (FastAPI + Tailwind)** — rekomendasi:

```bash
uvicorn app.api:app --reload --port 8000
```

Lalu buka http://localhost:8000

**Streamlit (UI alternatif sederhana)**:

```bash
streamlit run ui/streamlit_app.py
```

**CLI (terminal)**:

```bash
python -m app.rag
```

## 📊 Evaluasi Otomatis (RAGAS)

Untuk skripsi, ukur kualitas chatbot dengan **4 metrik standar RAG**:

| Metrik               | Arti                                                              |
| -------------------- | ----------------------------------------------------------------- |
| `faithfulness`       | Apakah jawaban grounded di konteks (anti-halusinasi)              |
| `answer_relevancy`   | Apakah jawaban relevan dengan pertanyaan                          |
| `context_precision`  | Apakah konteks yang relevan diurutkan paling atas                 |
| `context_recall`     | Apakah info di ground truth tercover oleh konteks yang di-retrieve |

**Cara pakai:**

```bash
# Test cepat dengan 5 pertanyaan
python -m app.evaluation --max 5

# Evaluasi penuh (25 pertanyaan)
python -m app.evaluation

# Pakai dataset eval lain
python -m app.evaluation --dataset path/to/dataset.json
```

**Output** tersimpan di `data/eval/results/`:
- `predictions_<ts>.csv` — jawaban model + ground truth
- `scores_<ts>.csv` — skor metrik per pertanyaan
- `summary_<ts>.md` — ringkasan markdown (skor rata-rata + konfigurasi)

⚠️ **Tip**: evaluasi RAGAS butuh banyak LLM call (~5-9 per pertanyaan).
Pakai `LLM_PROVIDER=groq` untuk hindari rate limit Gemini gratis.

## 🧪 Contoh Pertanyaan (untuk dokumen contoh)

- "Bagaimana prosedur pendaftaran mahasiswa baru program Sarjana?"
- "Apa saja syarat pendaftaran maba program Pascasarjana?"
- "Apa itu RPL dan bagaimana prosedur pengajuannya?"
- "Apa perbedaan RPL Tipe A1 dan A2?"
- "Bagaimana cara pindah jalur pendaftaran atau ganti NPM?"
- "Bagaimana prosedur pindah tahun ajaran akademik?"

## 🔬 Tips untuk Skripsi

1. **Eksperimen pembanding** — jadikan ini bagian "kontribusi":
   - Bandingkan `chunk_size` 500 vs 800 vs 1200.
   - Bandingkan `top_k` 3 vs 5 vs 8.
   - Bandingkan dengan/tanpa re-ranker.
2. **Evaluasi otomatis** — gunakan **RAGAS**:
   - Metrik: `faithfulness`, `answer_relevancy`, `context_precision`,
     `context_recall`.
   - Buat dataset evaluasi 30–50 (pertanyaan, jawaban_referensi).
3. **Analisis error** — kelompokkan kasus chatbot salah jawab dan
   diskusikan penyebab (retrieval miss vs generation hallucination).

## 🛠 Troubleshooting

- **`<API_KEY> belum diisi di .env`** → isi key sesuai provider yang kamu pilih
  di `LLM_PROVIDER` / `EMBEDDING_PROVIDER`.
- **`LLM_PROVIDER tidak valid`** → nilai harus `gemini`, `openai`, atau `anthropic`.
- **`Tidak ada dokumen yang ditemukan`** → pastikan ada file `.pdf/.docx/.txt/.md`
  di `data/raw/`.
- **Hasil tidak update / dimensi vektor mismatch** → jalankan
  `python -m app.ingest --reset` (wajib setelah ganti `EMBEDDING_PROVIDER`).
- **Rate limit Gemini gratis** → tunggu 60 detik, atau ganti `LLM_MODEL=gemini-2.0-flash`
  / `gemini-flash-latest` di `.env`, atau aktifkan billing untuk paid tier.
- **OpenAI `insufficient_quota`** → cek saldo di https://platform.openai.com/usage.

## 📜 Lisensi

Bebas digunakan untuk keperluan akademik / proyek akhir.
