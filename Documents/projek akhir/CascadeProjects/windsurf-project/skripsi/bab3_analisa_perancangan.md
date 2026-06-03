# BAB III ANALISA DAN PERANCANGAN SISTEM / METODOLOGI PENELITIAN

> **⚠️ CATATAN PENTING — HARAP DIBACA SEBELUM PAKAI**
>
> - Dokumen ini adalah **draft awal** yang dibuat dengan bantuan AI dan **disesuaikan dengan template ITATS**.
> - Sitasi menggunakan format **APA** sesuai contoh di buku panduan ITATS.
> - Diagram dalam bab ini masih dalam bentuk ASCII/pseudocode. Untuk skripsi final, sebaiknya dibuat ulang menggunakan draw.io, Lucidchart, atau Mermaid agar lebih rapi dan diberi caption "**Gambar 3.X**" sesuai aturan ITATS (caption di bawah gambar).
> - **Kamu bertanggung jawab penuh** atas isi tulisan ini saat sidang.

---

## 3.1 Metode Penelitian

Penelitian ini menggunakan metode **penelitian eksperimental** dengan
pendekatan **Research and Development** (R&D) (Sugiyono, 2019).
Pendekatan ini dipilih karena tujuan utama penelitian adalah
merancang, membangun, dan menguji sebuah produk berupa sistem
*chatbot* berbasis *Retrieval-Augmented Generation* (RAG), sekaligus
menganalisis kinerjanya secara kuantitatif.

Penelitian eksperimental diartikan sebagai penelitian yang dilakukan
dengan melakukan perlakuan (*treatment*) terhadap variabel yang
dikaji, kemudian mengamati dampaknya terhadap variabel terikat
(Creswell, 2014). Dalam konteks penelitian ini, variabel yang
dimanipulasi meliputi:

1. **Pilihan model LLM** — Gemini, OpenAI, Anthropic, atau Groq.
2. **Ukuran *chunk*** — variasi ukuran potongan dokumen.
3. **Nilai *top-k retrieval*** — jumlah *chunk* yang diambil per
   kueri.

Sedangkan variabel terikat yang diukur adalah **empat metrik
RAGAS**: *faithfulness*, *answer relevancy*, *context precision*,
dan *context recall*.

## 3.2 Alat dan Bahan Penelitian

### 3.2.1 Perangkat Keras

Seluruh proses pengembangan dan pengujian dilakukan pada satu unit
komputer dengan spesifikasi yang ditampilkan pada Tabel 3.1.

**Tabel 3.1**

*Spesifikasi Perangkat Keras*

| Komponen | Spesifikasi |
|----------|-------------|
| Model Perangkat | Apple MacBook Air (Model Identifier: MacBookAir10,1) |
| Prosesor | Apple M1 (8-*core*: 4 *performance* + 4 *efficiency*) |
| Memori (RAM) | 8 GB *unified memory* |
| Penyimpanan | 256 GB SSD |
| Sistem Operasi | macOS 15.0 Sequoia |
| Koneksi Internet | WiFi *broadband* (stabil, digunakan untuk panggilan API LLM) |

### 3.2.2 Perangkat Lunak

Daftar perangkat lunak yang digunakan ditampilkan pada Tabel 3.2.

**Tabel 3.2**

*Spesifikasi Perangkat Lunak*

| Kategori | Perangkat | Versi |
|----------|-----------|-------|
| Bahasa pemrograman | Python | 3.11.4 |
| *Framework* RAG | LangChain | 0.3.7 (langchain-core 0.3.63) |
| *Integrator* Gemini | langchain-google-genai | 2.0.5 |
| Basis data vektor | ChromaDB | 0.5.20 |
| *Document loader* | PyPDF | 5.1.0 |
| Model LLM | Gemini / OpenAI / Anthropic / Groq | (API) |
| Model *embedding* | Gemini / OpenAI | (API) |
| *Framework* evaluasi | RAGAS | 0.2.6 |
| *Backend web* | FastAPI | 0.115.6 |
| *Web server* | Uvicorn | 0.32.1 |
| Validasi *schema* | Pydantic | 2.13.3 |
| *Frontend* CSS | Tailwind CSS (CDN) | 3.x |
| IDE | Visual Studio Code / Windsurf | — |
| Kontrol versi | Git + GitHub | — |

### 3.2.3 Bahan (Data)

Bahan penelitian berupa **enam dokumen Prosedur Operasi Standar
(POS)** resmi yang dikeluarkan oleh Bagian Promosi dan Penerimaan
Mahasiswa Baru (PPMB) Institut Teknologi Adhi Tama Surabaya (ITATS),
seluruhnya tertanggal 22 Januari 2024 (revisi ke-01). Daftar
dokumen ditunjukkan pada Tabel 3.3.

**Tabel 3.3**

*Daftar Dokumen Sumber Knowledge Base*

| No | Nama Dokumen | Nomor Dokumen | Topik Utama |
|----|--------------|---------------|-------------|
| 1 | POS Pendaftaran Maba Prodi Sarjana Reguler | 1.2.4/ITATS/POS/PPMB/03B | Alur pendaftaran S1 jalur reguler |
| 2 | POS Pendaftaran Maba Prodi Pascasarjana Reguler | 1.2.4/ITATS/POS/PPMB/03G | Alur pendaftaran S2/S3 jalur reguler |
| 3 | POS Penggantian NPM-Pindah Jalur Pendaftaran | 1.2.4/ITATS/POS/PPMB/03C | Pindah Program Studi sebelum perkuliahan |
| 4 | POS Pelaksanaan Rekognisi Pembelajaran Lampau (RPL) | 1.2.4/ITATS/POS/PPMB/03D | Pelaksanaan asesmen RPL Tipe A1 dan A2 |
| 5 | POS Pindah Tahun Ajaran Akademik | 1.2.4/ITATS/POS/PPMB/03E | Pengalihan tahun ajaran bagi MABA |
| 6 | POS Prosedur Penerimaan Rekognisi Pembelajaran Lampau (RPL) | 1.2.4/ITATS/POS/PPMB/03F | Penerimaan calon peserta RPL |

Format dokumen yang didukung oleh sistem adalah `.pdf`, `.docx`,
`.txt`, dan `.md`. Seluruh dokumen disimpan pada direktori
`data/raw/` dalam struktur proyek dan dimuat menggunakan *loader*
`PyPDFLoader` (LangChain Community) sebagaimana dijelaskan pada
Sub-bab 3.5.1.

## 3.3 Tahapan Penelitian

Penelitian ini dilaksanakan melalui enam tahap sebagaimana
ditunjukkan pada Gambar 3.1. Setiap tahap menghasilkan keluaran yang
menjadi masukan bagi tahap berikutnya.

```
┌──────────────────────────┐
│ 1. Studi Literatur       │  — Tinjauan RAG, LLM, RAGAS
└──────────┬───────────────┘
           ▼
┌──────────────────────────┐
│ 2. Pengumpulan Data      │  — 6 dokumen POS PPMB + dataset Q&A
└──────────┬───────────────┘
           ▼
┌──────────────────────────┐
│ 3. Perancangan Sistem    │  — Arsitektur RAG + UI
└──────────┬───────────────┘
           ▼
┌──────────────────────────┐
│ 4. Implementasi          │  — Kode Python: ingest, rag, api
└──────────┬───────────────┘
           ▼
┌──────────────────────────┐
│ 5. Pengujian (RAGAS)     │  — Evaluasi 4 metrik, variasi parameter
└──────────┬───────────────┘
           ▼
┌──────────────────────────┐
│ 6. Analisis & Pelaporan  │  — Interpretasi hasil + kesimpulan
└──────────────────────────┘
```

**Gambar 3.1** Diagram Alur Penelitian

### 3.3.1 Studi Literatur

Pada tahap ini dilakukan tinjauan terhadap literatur yang relevan
dengan topik RAG, LLM, *word embedding*, *vector database*, dan
kerangka evaluasi RAGAS. Hasil tahap ini menjadi landasan teori
yang dipaparkan pada Bab II.

### 3.3.2 Pengumpulan Data

Pada tahap ini dilakukan pengumpulan dua jenis data:

1. **Dokumen sumber (*knowledge base*)** — enam dokumen Prosedur
   Operasi Standar (POS) dari Bagian Promosi dan Penerimaan
   Mahasiswa Baru (PPMB) ITATS yang digunakan sebagai basis
   pengetahuan *chatbot* (rincian pada Tabel 3.3).
2. **Dataset evaluasi (*ground truth*)** — 25 pasang pertanyaan dan
   jawaban yang disusun oleh peneliti berdasarkan dokumen sumber,
   untuk digunakan pada tahap evaluasi RAGAS. Rincian dataset
   dijelaskan pada Sub-bab 3.6.

### 3.3.3 Perancangan Sistem

Tahap perancangan mencakup:

1. Perancangan arsitektur sistem secara keseluruhan (Sub-bab 3.4).
2. Perancangan *pipeline ingestion* untuk memproses dokumen menjadi
   vektor (Sub-bab 3.5.1).
3. Perancangan *pipeline query* untuk menjawab pertanyaan pengguna
   (Sub-bab 3.5.2).

### 3.3.4 Implementasi

Tahap implementasi menghasilkan kode sumber dalam bahasa Python yang
mencakup modul konfigurasi, *provider* LLM, *ingestion*, *RAG
pipeline*, *backend* API, dan antarmuka pengguna (Sub-bab 3.8).

### 3.3.5 Pengujian

Tahap pengujian dilakukan melalui kerangka **RAGAS** dengan empat
metrik utama dan tiga skenario variasi parameter (Sub-bab 3.7).

### 3.3.6 Analisis dan Pelaporan

Hasil pengujian diinterpretasikan untuk menjawab rumusan masalah,
dituangkan dalam pembahasan Bab IV, dan diakhiri dengan kesimpulan
pada Bab V.

## 3.4 Arsitektur Sistem

Sistem *chatbot* RAG yang dibangun terdiri atas **empat lapisan**
seperti ditunjukkan pada Gambar 3.2.

```
┌────────────────────────────────────────────────────┐
│  LAPISAN PRESENTASI (Frontend)                     │
│  - Web UI (HTML + Tailwind CSS + JavaScript)       │
│  - Streamlit UI (alternatif)                       │
└──────────────────────┬─────────────────────────────┘
                       │ HTTP / JSON
                       ▼
┌────────────────────────────────────────────────────┐
│  LAPISAN API (Backend)                             │
│  - FastAPI                                         │
│  - Endpoint: /api/chat, /api/info                  │
└──────────────────────┬─────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────┐
│  LAPISAN RAG (Core Logic)                          │
│  ┌──────────────┐  ┌────────────────────────────┐  │
│  │  Retriever   │  │        Generator           │  │
│  │  (ChromaDB)  │──▶│  (LLM: Gemini/OpenAI/    │  │
│  │              │  │   Anthropic/Groq)          │  │
│  └──────────────┘  └────────────────────────────┘  │
└──────────────────────┬─────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────┐
│  LAPISAN DATA                                      │
│  - Dokumen mentah (data/raw/)                      │
│  - Vector store (data/vector_store/)               │
│  - Dataset evaluasi (data/eval/)                   │
└────────────────────────────────────────────────────┘
```

**Gambar 3.2** Arsitektur Sistem

### 3.4.1 Lapisan Presentasi

Lapisan presentasi menyediakan antarmuka bagi pengguna untuk
berinteraksi dengan *chatbot*. Dua antarmuka dikembangkan:

1. **Web UI modern** berbasis HTML + Tailwind CSS + JavaScript
   (*vanilla*), memuat tampilan gelap (*dark theme*), indikator
   pengetikan, dan *card* sumber dokumen.
2. **Streamlit UI** sebagai alternatif sederhana untuk pengembangan
   dan *debugging*.

### 3.4.2 Lapisan API

Lapisan API dibangun dengan **FastAPI** dan menyediakan dua
*endpoint* utama yang ditampilkan pada Tabel 3.4.

**Tabel 3.4**

*Endpoint API*

| Metode | *Endpoint* | Fungsi |
|--------|-----------|--------|
| `POST` | `/api/chat` | Menerima pertanyaan, mengembalikan jawaban + sumber |
| `GET` | `/api/info` | Mengembalikan informasi konfigurasi (model, *provider*) |

### 3.4.3 Lapisan RAG

Lapisan inti yang terdiri dari dua komponen:

1. **Retriever** — menggunakan ChromaDB untuk mencari *chunk*
   dokumen paling relevan dengan pertanyaan pengguna.
2. **Generator** — menggunakan LLM yang dipilih (sesuai konfigurasi
   `.env`) untuk menghasilkan jawaban berbasis konteks.

### 3.4.4 Lapisan Data

Lapisan data menyimpan tiga jenis data:

1. **Dokumen mentah** pada `data/raw/`.
2. **Basis data vektor** pada `data/vector_store/`, dihasilkan oleh
   *pipeline ingestion*.
3. **Dataset evaluasi dan hasil RAGAS** pada `data/eval/`.

## 3.5 Perancangan Pipeline

### 3.5.1 Pipeline Ingestion (Offline)

*Pipeline ingestion* dijalankan satu kali (atau setiap kali dokumen
diperbarui) untuk mengubah dokumen mentah menjadi representasi
vektor yang tersimpan di ChromaDB. Alur proses ditunjukkan pada
Gambar 3.3.

```
[Dokumen .pdf/.docx/.txt]
         │
         ▼
   ┌──────────┐
   │  Loader  │  ← LangChain DocumentLoaders
   └─────┬────┘
         │  Document(page_content, metadata)
         ▼
   ┌──────────────────────────────────┐
   │ RecursiveCharacterTextSplitter   │
   │  - chunk_size = 800              │
   │  - chunk_overlap = 120           │
   └─────┬────────────────────────────┘
         │  List[Document]
         ▼
   ┌──────────────────────────────────┐
   │ Embedding Model                  │
   │  (gemini-embedding-001 atau      │
   │   text-embedding-3-small)        │
   └─────┬────────────────────────────┘
         │  Vector (768 atau 1536 dim)
         ▼
   ┌──────────────────────────────────┐
   │ ChromaDB (collection)            │
   │  - Persistent di data/vector_store │
   └──────────────────────────────────┘
```

**Gambar 3.3** Pipeline Ingestion

Parameter yang digunakan pada tahap ini ditampilkan pada Tabel 3.5.

**Tabel 3.5**

*Parameter Pipeline Ingestion*

| Parameter | Nilai Default | Sumber |
|-----------|--------------|--------|
| `chunk_size` | 800 karakter | `.env` / `CHUNK_SIZE` |
| `chunk_overlap` | 120 karakter | `.env` / `CHUNK_OVERLAP` |
| `collection_name` | `kampus_akademik` | `.env` / `COLLECTION_NAME` |

Nilai default dipilih berdasarkan rekomendasi LangChain untuk
dokumen berbahasa natural dan akan divariasikan pada Sub-bab 3.7.

### 3.5.2 Pipeline Query (Online)

*Pipeline query* dijalankan setiap kali pengguna mengajukan
pertanyaan. Alur proses ditunjukkan pada Gambar 3.4.

```
[Pertanyaan pengguna]
         │
         ▼
   ┌──────────────────────┐
   │ Embedding Model      │
   │ (sama dgn ingestion) │
   └─────┬────────────────┘
         │  Query vector
         ▼
   ┌──────────────────────────┐
   │ ChromaDB Similarity      │
   │ Search (top-k = 5)       │
   └─────┬────────────────────┘
         │  5 chunk relevan
         ▼
   ┌──────────────────────────────────┐
   │ Prompt Template (Bahasa Indo)    │
   │  system + context + question     │
   └─────┬────────────────────────────┘
         │
         ▼
   ┌──────────────────────────┐
   │ LLM (Gemini/OpenAI/      │
   │  Anthropic/Groq)         │
   └─────┬────────────────────┘
         │
         ▼
   [Jawaban + Sumber Dokumen]
```

**Gambar 3.4** Pipeline Query

**Template prompt** yang digunakan (dalam Bahasa Indonesia) terdiri
atas tiga bagian:

1. **System prompt** — mendefinisikan peran dan aturan (mis.
   "Jawab hanya berdasarkan konteks. Jika tidak ada di konteks,
   katakan bahwa Anda tidak memiliki informasi tersebut.").
2. **Context block** — berisi 5 *chunk* dokumen hasil *retrieval*,
   diformat dengan penanda `[Sumber 1]`, `[Sumber 2]`, dan
   seterusnya.
3. **Question block** — pertanyaan pengguna.

## 3.6 Perancangan Dataset Evaluasi

Untuk mengukur kinerja sistem, peneliti menyusun **dataset evaluasi
beranotasi** sebanyak **25 pasang pertanyaan dan jawaban referensi
(*ground truth*)**. Dataset disimpan dalam format JSON pada berkas
`data/eval/eval_dataset.json`.

### 3.6.1 Struktur Dataset

Setiap entri dataset memiliki empat atribut:

```json
{
  "id": 1,
  "category": "pendaftaran_sarjana",
  "question": "Bagaimana langkah awal pendaftaran mahasiswa baru program Sarjana jalur Reguler di ITATS?",
  "ground_truth": "Calon pendaftar mengakses laman pmb.itats.ac.id, memilih menu 'Daftar', kemudian memilih program Sarjana melalui jalur Reguler. Sistem secara otomatis akan mengarahkan pendaftar untuk membuat akun pendaftaran, lalu pendaftar login menggunakan akun yang sudah dibuat untuk mengisi formulir pendaftaran awal."
}
```

- `id` — identifikasi unik setiap pertanyaan.
- `category` — kategori pertanyaan, untuk analisis per kategori.
- `question` — pertanyaan yang akan diuji.
- `ground_truth` — jawaban referensi yang digunakan RAGAS untuk
  menghitung *context recall*.

### 3.6.2 Distribusi Kategori

Dataset terdiri atas tujuh kategori dengan distribusi sebagaimana
ditunjukkan pada Tabel 3.6.

**Tabel 3.6**

*Distribusi Dataset Evaluasi*

| No | Kategori | Jumlah | Contoh Pertanyaan |
|----|----------|--------|-------------------|
| 1 | `pendaftaran_sarjana` | 5 | "Bagaimana langkah awal pendaftaran mahasiswa baru program Sarjana jalur Reguler?" |
| 2 | `pendaftaran_pascasarjana` | 4 | "Bagaimana cara mendaftar program Pascasarjana Reguler di ITATS?" |
| 3 | `rpl_umum` | 5 | "Apa perbedaan RPL Tipe A1 dan RPL Tipe A2 di ITATS?" |
| 4 | `rpl_prosedur` | 4 | "Berapa batas waktu maksimal Perguruan Tinggi melakukan asesmen RPL?" |
| 5 | `pindah_jalur` | 4 | "Siapa yang berhak mengajukan permohonan pindah Program Studi di ITATS?" |
| 6 | `pindah_tahun` | 2 | "Bagaimana prosedur mengajukan pindah tahun ajaran akademik?" |
| 7 | `out_of_scope` | 1 | "Siapa nama Presiden Indonesia saat ini?" (uji *refusal*) |
| | **Total** | **25** | |

Kategori `out_of_scope` sengaja dimasukkan untuk menguji kemampuan
*chatbot* **menolak menjawab** saat pertanyaan berada di luar
dokumen sumber, sesuai prinsip *grounded answer*.

### 3.6.3 Proses Penyusunan Dataset

Dataset disusun dengan prosedur:

1. **Ekstraksi fakta** dari dokumen sumber oleh peneliti.
2. **Formulasi pertanyaan** yang merefleksikan pertanyaan nyata
   mahasiswa (berdasarkan observasi dan pengalaman).
3. **Penulisan jawaban referensi** berdasarkan teks asli dokumen,
   sehingga setiap jawaban dapat diverifikasi.
4. **Validasi silang** — memastikan setiap pertanyaan dapat
   dijawab dari dokumen sumber.

## 3.7 Skenario Pengujian

Penelitian ini menjalankan **tiga skenario pengujian** untuk
menjawab tiga rumusan masalah. Skenario-skenario ini dirancang untuk
mengisolasi satu variabel independen pada setiap skenario.

### 3.7.1 Skenario 1: Uji Dasar (*Baseline*)

Skenario ini menjalankan evaluasi RAGAS dengan konfigurasi default
untuk menjawab rumusan masalah pertama dan kedua, yakni mengukur
kinerja dasar sistem. Konfigurasi *baseline* ditampilkan pada Tabel
3.7.

**Tabel 3.7**

*Konfigurasi Skenario Uji Dasar*

| Parameter | Nilai |
|-----------|-------|
| LLM | `llama-3.3-70b-versatile` (Groq) |
| Embedding | `gemini-embedding-001` |
| Chunk size | 800 |
| Chunk overlap | 120 |
| Top-K | 5 |
| Jumlah pertanyaan | 25 |

**Keluaran:** skor rata-rata keempat metrik RAGAS, disertai
analisis per kategori.

### 3.7.2 Skenario 2: Variasi Model LLM

Skenario ini membandingkan kinerja empat penyedia LLM untuk
menjawab rumusan masalah ketiga (bagian model).

**Variabel:** `LLM_PROVIDER` divariasikan menjadi:

1. Google Gemini (`gemini-2.5-flash`)
2. OpenAI (`gpt-4o-mini`)
3. Anthropic (`claude-3-5-haiku-latest`)
4. Groq (`llama-3.3-70b-versatile`)

Parameter lain dibuat tetap (*fixed*) pada nilai *baseline*.

**Keluaran:** tabel perbandingan empat model × empat metrik.

### 3.7.3 Skenario 3: Variasi Parameter Retrieval

Skenario ini menguji sensitivitas sistem terhadap parameter
*retrieval* untuk menjawab rumusan masalah ketiga (bagian
parameter).

**Variabel:**

1. **Chunk size** — divariasikan pada 400, 800, 1200 (karakter).
2. **Top-K** — divariasikan pada 3, 5, 7.

LLM dan *embedding* dibuat tetap pada nilai *baseline*.

**Keluaran:** tabel skor RAGAS untuk setiap kombinasi, diikuti
analisis *trade-off* antara kualitas jawaban dan konsumsi token.

## 3.8 Struktur Implementasi

Kode sumber penelitian diorganisasikan ke dalam struktur direktori
sebagaimana ditunjukkan pada Gambar 3.5.

```
windsurf-project/
├── app/
│   ├── config.py          # Konfigurasi & env loader
│   ├── providers.py       # Factory LLM & Embedding (multi-provider)
│   ├── prompts.py         # Template prompt Bahasa Indonesia
│   ├── ingest.py          # Pipeline: load → chunk → embed → simpan
│   ├── rag.py             # Pipeline: retrieve → generate
│   ├── evaluation.py      # Runner evaluasi RAGAS
│   └── api.py             # FastAPI: endpoint /api/chat & /api/info
├── web/
│   └── index.html         # Frontend Tailwind CSS
├── ui/
│   └── streamlit_app.py   # UI alternatif berbasis Streamlit
├── data/
│   ├── raw/               # Dokumen sumber
│   ├── vector_store/      # Basis data vektor ChromaDB
│   └── eval/
│       ├── eval_dataset.json   # Dataset 25 Q&A
│       └── results/            # Hasil evaluasi RAGAS
├── skripsi/               # Dokumen skripsi (draft)
├── .env                   # Konfigurasi sensitif (tidak di-commit)
├── .env.example           # Template konfigurasi
└── requirements.txt       # Daftar paket Python
```

**Gambar 3.5** Struktur Direktori Proyek

### 3.8.1 Modul Utama

Tanggung jawab masing-masing modul ditampilkan pada Tabel 3.8.

**Tabel 3.8**

*Modul Utama dan Tanggung Jawab*

| Modul | Tanggung Jawab | LOC* |
|-------|----------------|-----|
| `app/config.py` | Memuat dan memvalidasi konfigurasi `.env` | ~130 |
| `app/providers.py` | Factory untuk LLM dan *embedding* multi-*provider* | ~110 |
| `app/ingest.py` | Pipeline *ingestion* (*load*, *chunk*, *embed*, *store*) | ~120 |
| `app/rag.py` | Pipeline *query* (*retrieve*, *generate*) | ~110 |
| `app/evaluation.py` | Runner RAGAS + penyimpanan hasil CSV/MD | ~240 |
| `app/api.py` | *Backend* FastAPI dan *static file server* | ~90 |

\*LOC = *Lines of Code* (jumlah baris kode, perkiraan).

### 3.8.2 Pola Desain yang Digunakan

1. **Factory Pattern** — pada `app/providers.py`, digunakan untuk
   mempermudah pergantian penyedia LLM/*embedding* tanpa mengubah
   kode inti.
2. **Dataclass** — pada `Settings` (`app/config.py`) dan
   `RAGAnswer` (`app/rag.py`), untuk merepresentasikan objek
   konfigurasi dan hasil secara terstruktur.
3. **Dependency via environment** — semua kredensial dan
   konfigurasi dimuat dari berkas `.env`, sehingga kode bebas dari
   nilai *hard-coded*.

## 3.9 Metrik Evaluasi

Empat metrik RAGAS yang digunakan telah dijelaskan pada Sub-bab
2.9. Kriteria keberhasilan (*success criteria*) yang ditetapkan
untuk penelitian ini ditampilkan pada Tabel 3.9.

**Tabel 3.9**

*Kriteria Keberhasilan Skor RAGAS*

| Metrik | Batas Minimum | Keterangan |
|--------|---------------|-----------|
| `faithfulness` | ≥ 0,80 | Mayoritas jawaban *grounded* pada konteks |
| `answer_relevancy` | ≥ 0,75 | Jawaban relevan dengan pertanyaan |
| `context_precision` | ≥ 0,75 | *Chunk* relevan muncul pada peringkat atas |
| `context_recall` | ≥ 0,80 | Informasi *ground truth* tercover di konteks |

Batas minimum ini mengacu pada publikasi RAGAS dan praktik industri
(Es et al., 2024), yang menunjukkan bahwa sistem RAG dengan skor
≥ 0,75 untuk semua metrik sudah dapat dipertimbangkan layak
*deploy* pada skala terbatas.

---

## Daftar Pustaka (Format APA — Susunan Alfabetis)

> **Catatan**: referensi di Bab III sebagian besar tumpang tindih
> dengan Bab II. Pada laporan akhir, semua referensi digabung dalam
> satu **Daftar Pustaka** di akhir dokumen skripsi.

Creswell, J. W. (2014). *Research design: Qualitative,
   quantitative, and mixed methods approaches* (4th ed.). Sage
   Publications.

Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2024).
   RAGAS: Automated evaluation of retrieval augmented generation.
   *Proceedings of the 18th Conference of the European Chapter of
   the Association for Computational Linguistics (EACL)*, 150–158.

Sugiyono. (2019). *Metode penelitian kuantitatif, kualitatif, dan
   R&D*. Bandung: Alfabeta.
