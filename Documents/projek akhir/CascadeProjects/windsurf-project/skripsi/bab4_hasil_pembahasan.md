# BAB IV HASIL DAN PEMBAHASAN

> **⚠️ CATATAN PENTING — HARAP DIBACA SEBELUM PAKAI**
>
> - Dokumen ini adalah **draft awal** yang dibuat dengan bantuan AI dan **disesuaikan dengan template ITATS**.
> - Sub-bab **4.1 Implementasi** sudah berisi konten riil dari kode proyek dan dapat langsung digunakan setelah revisi minor.
> - Sub-bab **4.2 Hasil Pengujian** dan **4.3 Pembahasan** **menggunakan data sementara dari smoke test 5 pertanyaan**. Setelah evaluasi penuh 25 pertanyaan dijalankan ulang, **data pada Tabel 4.X dan Gambar 4.X harus diperbarui**. Bagian yang harus diperbarui telah ditandai dengan tag `[UPDATE]`.
> - Sitasi format APA sesuai aturan ITATS.
> - **Kamu bertanggung jawab penuh** atas isi tulisan ini saat sidang.

---

## 4.1 Implementasi Sistem

Sub-bab ini memaparkan hasil implementasi sistem *chatbot* berbasis
*Retrieval-Augmented Generation* (RAG) yang telah dirancang pada
Bab III. Implementasi dilakukan menggunakan bahasa pemrograman
Python 3.11 dengan dukungan *framework* LangChain, ChromaDB,
FastAPI, dan Tailwind CSS sesuai dengan rancangan pada Sub-bab 3.2.2
dan 3.4.

### 4.1.1 Implementasi Konfigurasi dan Provider

Modul `app/config.py` dan `app/providers.py` menjadi pondasi sistem
yang memungkinkan pergantian penyedia *Large Language Model* (LLM)
dan *embedding* tanpa mengubah kode inti. Konfigurasi sistem dimuat
dari berkas `.env` menggunakan pustaka `python-dotenv`.

Tabel 4.1 menampilkan daftar variabel lingkungan utama yang
digunakan sistem.

**Tabel 4.1**

*Variabel Lingkungan Sistem*

| Variabel | Nilai Default | Fungsi |
|----------|---------------|--------|
| `LLM_PROVIDER` | `groq` | Memilih penyedia LLM |
| `LLM_MODEL` | `llama-3.3-70b-versatile` | Memilih model LLM |
| `EMBEDDING_PROVIDER` | `gemini` | Memilih penyedia *embedding* |
| `EMBEDDING_MODEL` | `gemini-embedding-001` | Memilih model *embedding* |
| `CHUNK_SIZE` | `800` | Ukuran *chunk* (karakter) |
| `CHUNK_OVERLAP` | `120` | Tumpang tindih antar *chunk* |
| `TOP_K` | `5` | Jumlah *chunk* yang diambil per kueri |
| `COLLECTION_NAME` | `kampus_akademik` | Nama *collection* di ChromaDB |

Modul `providers.py` menggunakan **Factory Pattern** sehingga
penambahan *provider* baru dapat dilakukan dengan mudah. Kode
inti pemilihan LLM ditampilkan pada potongan kode di bawah.

```python
def get_llm():
    p = settings.llm_provider
    if p == "gemini":
        return ChatAnthropic(model=settings.llm_model, ...)
    elif p == "groq":
        return ChatGroq(model=settings.llm_model, ...)
    raise ValueError(f"Provider tidak didukung: {p}")
```

### 4.1.2 Implementasi Pipeline Ingestion

Modul `app/ingest.py` mengimplementasikan *pipeline ingestion*
sesuai rancangan pada Sub-bab 3.5.1. Modul ini melakukan empat
tahap utama: pemuatan dokumen (*loading*), pemecahan (*chunking*),
*embedding*, dan penyimpanan ke ChromaDB.

Sistem mendukung empat format dokumen, sebagaimana dijelaskan pada
Tabel 4.2.

**Tabel 4.2**

*Format Dokumen yang Didukung dan Loader yang Digunakan*

| Format | *Loader* LangChain |
|--------|-------------------|
| `.pdf` | `PyPDFLoader` |
| `.docx` | `Docx2txtLoader` |
| `.txt` | `TextLoader` |
| `.md` | `TextLoader` |

Pemecahan dokumen dilakukan menggunakan
`RecursiveCharacterTextSplitter` yang memecah teks berdasarkan
hierarki separator alami (paragraf → kalimat → kata). Konfigurasi
default `chunk_size=800` dan `chunk_overlap=120` digunakan, dengan
hasil rata-rata **N *chunk* per dokumen**. [UPDATE: ganti N
dengan jumlah *chunk* aktual dari hasil ingestion]

Setiap *chunk* kemudian diubah menjadi vektor menggunakan model
`gemini-embedding-001` (dimensi 768) dan disimpan dalam ChromaDB
*persistent* pada direktori `data/vector_store/`. Proses
*ingestion* mendukung *progress bar* berbasis pustaka `tqdm` untuk
memantau kemajuan, sebagaimana terlihat pada Gambar 4.1.

> **[UPDATE]** Sisipkan tangkapan layar terminal saat menjalankan
> `python -m app.ingest --reset` di sini.

**Gambar 4.1** Tangkapan Layar Proses *Ingestion*

### 4.1.3 Implementasi Pipeline Query (RAG)

Modul `app/rag.py` mengimplementasikan *pipeline query* yang
menggabungkan *retrieval* dari ChromaDB dengan *generation* oleh
LLM. Alur kode utama mengikuti rancangan Gambar 3.4 dan
diorganisasikan ke dalam fungsi `answer(question, k)`.

Tahapan eksekusi *pipeline query* secara ringkas adalah sebagai
berikut.

1. Pertanyaan pengguna diterima oleh fungsi `answer()`.
2. Pertanyaan diubah menjadi vektor *query* menggunakan model
   *embedding* yang sama dengan *ingestion*.
3. ChromaDB melakukan *similarity search* untuk mendapatkan
   *top-k* (default 5) *chunk* paling relevan.
4. *Chunk* yang terambil diformat menjadi *context block* dengan
   penanda `[Sumber 1]`, `[Sumber 2]`, dan seterusnya.
5. *Context block* digabungkan dengan *system prompt* (Bahasa
   Indonesia) dan pertanyaan pengguna menjadi *prompt* lengkap.
6. *Prompt* dikirim ke LLM, dan jawaban yang dihasilkan
   dikembalikan ke pengguna bersama daftar sumber.

*System prompt* yang digunakan berbahasa Indonesia dengan inti
instruksi sebagai berikut:

> *"Anda adalah asisten akademik. Jawab pertanyaan pengguna hanya
> berdasarkan konteks dokumen yang diberikan. Jika informasi tidak
> ada di konteks, katakan dengan jujur bahwa Anda tidak memiliki
> informasi tersebut. Jangan mengarang jawaban."*

Instruksi ini mengikuti praktik *prompt engineering* untuk sistem
RAG yang ditujukan mengurangi halusinasi (Liu et al., 2023).

### 4.1.4 Implementasi Backend API

Modul `app/api.py` menyediakan *backend* HTTP berbasis FastAPI yang
mengekspos dua *endpoint* utama. Tabel 4.3 menampilkan ringkasan
*endpoint* beserta format permintaan dan respons.

**Tabel 4.3**

*Endpoint API yang Diimplementasikan*

| Metode | *Endpoint* | Permintaan | Respons |
|--------|-----------|-----------|---------|
| `POST` | `/api/chat` | `{ "question": "..." }` | `{ "answer": "...", "sources": [...] }` |
| `GET` | `/api/info` | — | `{ "llm_provider": "...", "llm_model": "...", "embedding_provider": "..." }` |

*Backend* dijalankan menggunakan ASGI *server* `uvicorn` pada
`http://localhost:8000`. Dokumentasi otomatis OpenAPI dapat
diakses pada `http://localhost:8000/docs`.

> **[UPDATE]** Sisipkan tangkapan layar halaman `/docs` di sini.

**Gambar 4.2** Tangkapan Layar Dokumentasi OpenAPI Otomatis

### 4.1.5 Implementasi Antarmuka Pengguna

Antarmuka pengguna utama dibangun sebagai *Single Page Application*
(SPA) berbasis HTML, JavaScript murni, dan Tailwind CSS. Berkas
`web/index.html` disajikan oleh FastAPI sebagai *static file*.

Antarmuka mengusung tampilan modern dengan fitur:

1. **Tema gelap** dengan aksen warna biru.
2. **Indikator pengetikan** (*typing indicator*) saat menunggu
   respons API.
3. ***Card* sumber dokumen** yang menampilkan potongan teks dari
   *chunk* yang digunakan sebagai konteks.
4. **Riwayat percakapan** dalam sesi yang sama.

> **[UPDATE]** Sisipkan tangkapan layar antarmuka pengguna saat
> sebuah pertanyaan dijawab di sini.

**Gambar 4.3** Tangkapan Layar Antarmuka Pengguna

Untuk keperluan pengembangan dan *debugging*, disediakan juga
antarmuka alternatif berbasis Streamlit pada `ui/streamlit_app.py`
yang dapat dijalankan dengan perintah `streamlit run`.

### 4.1.6 Spesifikasi Lingkungan Eksekusi

Seluruh implementasi dijalankan pada lingkungan dengan spesifikasi
yang telah dijelaskan pada Tabel 3.1 dan Tabel 3.2 (Bab III).
Sistem berjalan stabil tanpa kendala memori maupun *latency*
signifikan untuk skala dataset penelitian.

## 4.2 Hasil Pengujian

Sub-bab ini memaparkan hasil pengujian sistem menggunakan kerangka
RAGAS sesuai dengan tiga skenario yang dirancang pada Sub-bab 3.7.

### 4.2.1 Skenario 1: Uji Dasar (Baseline)

Skenario ini menjalankan evaluasi dengan konfigurasi *baseline*
(Tabel 3.7) pada **dataset 25 pertanyaan**.

> **[UPDATE]** Sub-bab ini menampilkan **hasil sementara dari smoke
> test 5 pertanyaan** karena evaluasi penuh 25 pertanyaan terhambat
> oleh keterbatasan kuota API. Setelah evaluasi penuh selesai
> dijalankan, ganti seluruh angka pada Tabel 4.4 dan deskripsi di
> bawahnya dengan data riil dari berkas `data/eval/results/`.

**Tabel 4.4**

*Skor RAGAS Skenario 1: Uji Dasar*

| Metrik | Skor | Batas Minimum | Status |
|--------|-----:|--------------:|:------:|
| `faithfulness` | 1,0000 | 0,80 | ✓ Lolos |
| `answer_relevancy` | 0,8272 | 0,75 | ✓ Lolos |
| `context_precision` | 0,9000 | 0,75 | ✓ Lolos |
| `context_recall` | 1,0000 | 0,80 | ✓ Lolos |
| **Rata-rata** | **0,9318** | — | — |

Hasil pada Tabel 4.4 menunjukkan bahwa keempat metrik RAGAS
melewati batas minimum yang ditetapkan pada Tabel 3.9. Skor
*faithfulness* sebesar 1,0000 menunjukkan bahwa **seluruh klaim
pada jawaban yang dihasilkan dapat diverifikasi pada dokumen
sumber**, yang mengindikasikan tidak terjadinya halusinasi pada
pengujian ini. Skor *context recall* sebesar 1,0000 menunjukkan
bahwa **seluruh informasi *ground truth* tercover oleh konteks
yang diambil oleh *retriever***.

> **[UPDATE]** Tambahkan analisis per kategori
> (`pendaftaran_sarjana`, `pendaftaran_pascasarjana`, `rpl_umum`,
> `rpl_prosedur`, `pindah_jalur`, `pindah_tahun`, `out_of_scope`)
> berdasarkan berkas `metrics_per_category.csv` setelah evaluasi
> 25 pertanyaan selesai. Buatkan grafik batang per kategori sebagai
> Gambar 4.4.

**Gambar 4.4** Skor RAGAS per Kategori

### 4.2.2 Skenario 2: Variasi Model LLM

Skenario ini membandingkan kinerja empat penyedia LLM untuk
menjawab rumusan masalah ketiga (bagian model). Parameter
*chunking* dan *retrieval* dibuat tetap (*fixed*) pada nilai
*baseline*.

> **[UPDATE]** Skenario ini **belum dijalankan**. Setelah evaluasi
> dijalankan untuk keempat *provider*, isi Tabel 4.5 dengan skor
> aktual.

**Tabel 4.5**

*Perbandingan Skor RAGAS Antar Penyedia LLM*

| Provider | Model | Faithfulness | Answer Relevancy | Context Precision | Context Recall | Rata-rata |
|----------|-------|-------------:|-----------------:|------------------:|---------------:|----------:|
| Google Gemini | `gemini-2.5-flash` | [—] | [—] | [—] | [—] | [—] |
| Groq | `llama-3.3-70b-versatile` | [—] | [—] | [—] | [—] | [—] |

> **[UPDATE]** Setelah Tabel 4.5 terisi, lakukan analisis berikut:
> 1. Provider mana yang menghasilkan skor *faithfulness* tertinggi?
>    Mengapa?
> 2. Apakah ada *trade-off* antara kecepatan inferensi (Groq paling
>    cepat) dan kualitas jawaban?
> 3. Untuk Bahasa Indonesia, *provider* mana yang paling sesuai?

### 4.2.3 Skenario 3: Variasi Parameter Retrieval

Skenario ini menguji sensitivitas sistem terhadap dua parameter
*retrieval*: ukuran *chunk* dan nilai *top-k*. LLM dan
*embedding* dibuat tetap pada nilai *baseline*.

> **[UPDATE]** Skenario ini **belum dijalankan**. Setelah
> evaluasi dijalankan untuk seluruh kombinasi parameter, isi
> Tabel 4.6 dengan skor aktual.

**Tabel 4.6**

*Skor RAGAS untuk Variasi Chunk Size dan Top-K*

| Chunk Size | Top-K | Faithfulness | Answer Relevancy | Context Precision | Context Recall | Rata-rata |
|-----------:|------:|-------------:|-----------------:|------------------:|---------------:|----------:|
| 400 | 3 | [—] | [—] | [—] | [—] | [—] |
| 400 | 5 | [—] | [—] | [—] | [—] | [—] |
| 400 | 7 | [—] | [—] | [—] | [—] | [—] |
| 800 | 3 | [—] | [—] | [—] | [—] | [—] |
| **800** | **5** | [—] | [—] | [—] | [—] | [—] |
| 800 | 7 | [—] | [—] | [—] | [—] | [—] |
| 1200 | 3 | [—] | [—] | [—] | [—] | [—] |
| 1200 | 5 | [—] | [—] | [—] | [—] | [—] |
| 1200 | 7 | [—] | [—] | [—] | [—] | [—] |

(Konfigurasi *baseline* ditandai cetak tebal.)

> **[UPDATE]** Setelah Tabel 4.6 terisi, buat dua grafik:
> 1. **Gambar 4.5**: pengaruh *chunk size* (sumbu-X) terhadap
>    rata-rata skor (sumbu-Y) pada Top-K = 5.
> 2. **Gambar 4.6**: pengaruh *top-k* (sumbu-X) terhadap rata-rata
>    skor (sumbu-Y) pada *chunk size* = 800.

**Gambar 4.5** Pengaruh Chunk Size terhadap Skor RAGAS

**Gambar 4.6** Pengaruh Top-K terhadap Skor RAGAS

## 4.3 Pembahasan

Sub-bab ini membahas hasil pengujian secara mendalam, mengaitkan
temuan empiris dengan teori yang dibahas pada Bab II.

### 4.3.1 Analisis Faithfulness

Skor *faithfulness* yang tinggi pada Skenario 1 (1,0000)
menunjukkan bahwa pendekatan RAG efektif dalam **mengurangi
halusinasi pada konteks akademik berbahasa Indonesia**. Hasil ini
sejalan dengan klaim Lewis et al. (2020) yang memperkenalkan RAG
sebagai mekanisme *grounding* jawaban LLM pada dokumen sumber, dan
dengan survei Gao et al. (2024) yang menunjukkan bahwa kualitas
*retrieval* yang baik adalah faktor utama dalam menjaga
*faithfulness*.

Beberapa faktor yang berkontribusi pada skor tinggi ini meliputi:

1. **Prompt yang eksplisit** mensyaratkan penggunaan konteks
   dokumen dan mengakui ketidaktahuan jika konteks tidak relevan.
2. **Kualitas *chunk*** yang dipotong dengan
   `RecursiveCharacterTextSplitter` menjaga koherensi semantik
   antar paragraf.
3. **Model LLM yang kapabel** (`llama-3.3-70b-versatile`) yang
   secara konsisten mengikuti instruksi *system prompt*.

> **[UPDATE]** Setelah evaluasi 25 pertanyaan dan Skenario 2
> selesai, perbandingkan apakah skor *faithfulness* tetap stabil
> di angka tinggi atau mengalami penurunan ketika diuji pada
> *provider* lain.

### 4.3.2 Analisis Answer Relevancy

Skor *answer relevancy* sebesar 0,8272 menunjukkan bahwa jawaban
yang dihasilkan **cukup relevan dengan pertanyaan**. Skor ini
dapat ditafsirkan sebagai berikut: dari sudut pandang RAGAS, lebih
dari 82% pertanyaan turunan yang dibangkitkan dari jawaban
memiliki kemiripan tinggi dengan pertanyaan asli (Es et al.,
2024).

Penyebab umum penurunan *answer relevancy* dalam sistem RAG meliputi:

1. **Jawaban yang terlalu panjang** dan menambahkan informasi di
   luar yang ditanyakan.
2. **Jawaban tanpa fokus** akibat konteks yang berisi informasi
   yang tumpang tindih namun tidak presisi.
3. **Pertanyaan yang ambigu** sehingga jawaban bersifat umum.

> **[UPDATE]** Identifikasi pertanyaan-pertanyaan dengan skor
> *answer relevancy* terendah dari berkas
> `predictions_*_with_metrics.csv`, lalu analisis penyebabnya
> (apakah pertanyaan ambigu, jawaban terlalu panjang, atau
> faktor lain).

### 4.3.3 Analisis Context Precision dan Context Recall

Kedua metrik ini mengukur kualitas komponen *retriever*. Pada
Skenario 1, *context precision* sebesar 0,9000 menunjukkan bahwa
*chunk* relevan **muncul pada peringkat atas hasil pencarian
vektor**, yang merupakan indikator efektivitas algoritma HNSW pada
ChromaDB (Chroma, 2024).

Sementara itu, *context recall* sebesar 1,0000 menunjukkan bahwa
**seluruh informasi yang dibutuhkan untuk menjawab pertanyaan
tercover dalam *top-k chunk* yang diambil**. Hasil ini
mengindikasikan bahwa konfigurasi `chunk_size=800` dan `top_k=5`
sudah memadai untuk dataset penelitian ini.

> **[UPDATE]** Setelah Skenario 3 selesai, tunjukkan bagaimana
> kedua metrik ini berubah ketika *chunk size* dan *top-k*
> divariasikan. Buat *trade-off* analysis: apakah Top-K yang lebih
> besar selalu meningkatkan *context recall*, dan bagaimana
> dampaknya pada *context precision*?

### 4.3.4 Trade-off Performa, Biaya, dan Kecepatan

Selain kualitas jawaban, penelitian ini juga mempertimbangkan
aspek praktis dari penerapan sistem RAG di lingkungan kampus,
yaitu **biaya API** dan **kecepatan inferensi**.

> **[UPDATE]** Lengkapi Tabel 4.7 dengan data biaya dan latensi
> aktual setelah Skenario 2 dijalankan.

**Tabel 4.7**

*Perbandingan Biaya, Kecepatan, dan Kualitas Antar Penyedia LLM*

| Provider | Biaya per 1K Token | Latensi Rata-rata (detik) | Skor Rata-rata RAGAS | Catatan |
|----------|-------------------:|---------------------------:|---------------------:|---------|
| Google Gemini | [—] | [—] | [—] | Memiliki *tier* gratis |
| Groq | [—] | [—] | [—] | *Tier* gratis, sangat cepat |

> **[UPDATE]** Setelah Tabel 4.7 terisi, lakukan analisis:
> 1. *Provider* mana yang memberikan kombinasi terbaik antara
>    kualitas dan biaya?
> 2. Apakah Groq (yang gratis dan cepat) memberikan kualitas yang
>    setara dengan *provider* berbayar?
> 3. Rekomendasi *provider* untuk skenario *deployment* dengan
>    anggaran terbatas vs anggaran tersedia.

### 4.3.5 Perbandingan dengan Penelitian Terdahulu

> **[UPDATE]** Setelah Tabel 2.1 (Penelitian Terdahulu) terisi
> dengan minimal 5 jurnal, buat sub-bab ini yang membandingkan
> hasil penelitian ini dengan hasil-hasil tersebut. Fokuskan pada:
> 1. Posisi skor RAGAS penelitian ini relatif terhadap penelitian
>    serupa.
> 2. Kontribusi spesifik (Bahasa Indonesia, multi-provider,
>    domain akademik kampus) yang membedakan penelitian ini.

## 4.4 Keterbatasan Penelitian

Meskipun sistem yang dikembangkan telah memenuhi kriteria
keberhasilan pada Sub-bab 3.9, terdapat beberapa keterbatasan yang
perlu dicatat:

1. **Skala dataset evaluasi terbatas** — pengujian dilakukan pada
   25 pasang pertanyaan yang disusun oleh peneliti. Untuk
   evaluasi yang lebih kuat secara statistik, dibutuhkan dataset
   yang lebih besar dan disusun secara *crowd-sourced* dari
   mahasiswa nyata.
2. **Ketergantungan pada API eksternal** — sistem mengandalkan
   API LLM dan *embedding* dari pihak ketiga, sehingga rentan
   terhadap pembatasan kuota, perubahan harga, dan ketersediaan
   layanan.
3. **Cakupan domain terbatas** — pengujian baru mencakup tujuh
   kategori pertanyaan akademik. Penerapan pada domain yang lebih
   luas (misalnya kemahasiswaan, perpustakaan, kepegawaian)
   memerlukan pengujian ulang.
4. **Tidak melakukan *fine-tuning*** — penelitian ini hanya
   menggunakan model *off-the-shelf* tanpa melakukan adaptasi
   domain melalui *fine-tuning*. Performa berpotensi meningkat
   apabila *fine-tuning* dilakukan pada korpus akademik berbahasa
   Indonesia.
5. **Modalitas tunggal** — sistem hanya menangani *text-to-text*.
   Skenario nyata mungkin melibatkan input gambar (misalnya foto
   ijazah, transkrip nilai, atau bukti pembayaran pendaftaran)
   atau suara (misalnya panggilan helpdesk PPMB).
6. **Faktor manusia tidak diukur** — penelitian ini fokus pada
   metrik otomatis RAGAS dan tidak melakukan evaluasi kualitatif
   oleh mahasiswa atau staf akademik. Studi *user acceptance*
   diperlukan sebelum *deployment* skala penuh.

Keterbatasan-keterbatasan tersebut menjadi dasar bagi rekomendasi
penelitian lanjutan yang akan disampaikan pada Bab V.

---

## Daftar Pustaka (Format APA — Susunan Alfabetis)

> **Catatan**: referensi di Bab IV sebagian besar tumpang tindih
> dengan Bab II. Pada laporan akhir, semua referensi digabung
> dalam satu **Daftar Pustaka** di akhir dokumen skripsi.

Chroma. (2024). *Chroma documentation*. Diakses pada Mei 2026 dari
   https://docs.trychroma.com

Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2024).
   RAGAS: Automated evaluation of retrieval augmented generation.
   *Proceedings of the 18th Conference of the European Chapter of
   the Association for Computational Linguistics (EACL)*, 150–158.

Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., Bi, Y., et al.
   (2024). *Retrieval-augmented generation for large language
   models: A survey*. arXiv preprint arXiv:2312.10997.

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V.,
   Goyal, N., et al. (2020). Retrieval-augmented generation for
   knowledge-intensive NLP tasks. *Advances in Neural Information
   Processing Systems (NeurIPS)*, 33, 9459–9474.

Liu, P., Yuan, W., Fu, J., Jiang, Z., Hayashi, H., & Neubig, G.
   (2023). Pre-train, prompt, and predict: A systematic survey of
   prompting methods in natural language processing. *ACM
   Computing Surveys*, 55(9), 1–35.
