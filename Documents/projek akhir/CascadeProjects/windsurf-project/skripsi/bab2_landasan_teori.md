# BAB II LANDASAN TEORI

> **⚠️ CATATAN PENTING — HARAP DIBACA SEBELUM PAKAI**
>
> - Dokumen ini adalah **draft awal** yang dibuat dengan bantuan AI dan **disesuaikan dengan template ITATS** (sitasi APA, daftar pustaka alfabetis).
> - Tabel "Penelitian Terdahulu" pada sub-bab 2.1 wajib kamu isi sendiri dengan minimal 5 jurnal terkait (cari di Google Scholar / IEEE / arXiv).
> - **Kamu bertanggung jawab penuh** atas isi tulisan ini saat sidang.

---

## 2.1 Penelitian Terdahulu

Sebelum melakukan penelitian, peneliti melakukan tinjauan terhadap
penelitian-penelitian sebelumnya yang relevan dengan topik
*Retrieval-Augmented Generation* (RAG) dan implementasi *chatbot*
berbasis *Large Language Model* (LLM). Tinjauan ini bertujuan untuk
mengidentifikasi metode, hasil, serta celah penelitian (*research
gap*) yang dapat dilanjutkan oleh penelitian ini.

Tinjauan dilakukan terhadap lima penelitian yang dipublikasikan dalam
rentang tahun 2024–2025 dan memiliki keterkaitan langsung dengan
topik penelitian ini, baik dari sisi metode (RAG), domain (layanan
akademik perguruan tinggi), bahasa (Indonesia), maupun kerangka
evaluasi (RAGAS). Ringkasan kelima penelitian tersebut ditampilkan
pada Tabel 2.1.

**Tabel 2.1**

*Ringkasan Penelitian Terdahulu*

| No | Penulis (Tahun) | Judul | Metode | Hasil | Perbedaan dgn Penelitian Ini |
|----|-----------------|-------|--------|-------|------------------------------|
| 1 | Christian, Adamlu, Yu, & Suhartono (2025) | *Bridging Language Gaps with Adaptive RAG: Improving Indonesian Language Question Answering* | *Adaptive RAG* dengan *classifier* kompleksitas pertanyaan + *machine translation* untuk *data augmentation* | *Classifier* kompleksitas pertanyaan handal, namun strategi *multi-retrieval* menunjukkan inkonsistensi yang menurunkan kinerja keseluruhan | Penelitian ini fokus pada **domain spesifik** (POS Penerimaan Mahasiswa Baru ITATS) dan **multi-provider LLM**, bukan *open-domain QA*; tidak menggunakan *adaptive routing* |
| 2 | Sugiarto, Sokibi, & Rizkiyah (2024) | *Chatbot Layanan Akademik Calon Mahasiswa UCIC Menggunakan Metode Retrieval-Augmented Generation* | RAG menggunakan Python, LangChain, FAISS, dan model GPT untuk layanan akademik calon mahasiswa di Universitas Catur Insan Cendekia | Skor ROUGE-1 = 0,50 dan ROUGE-L = 0,48; sistem mampu memberikan respons relevan terhadap pertanyaan calon mahasiswa | Penelitian ini menggunakan **ChromaDB** (bukan FAISS), evaluasi **RAGAS** dengan empat metrik (bukan ROUGE) yang lebih sesuai untuk RAG, serta membandingkan **empat penyedia LLM** (Gemini, OpenAI, Anthropic, Groq) pada studi kasus PPMB ITATS |
| 3 | Hartono, Setiawan, & Singh (2025) | *Retrieval Augmented Generation-Based Chatbot for Prospective and Current University Students* | Membandingkan RAG (*base*) vs RAG (*fine-tuned*) menggunakan Gemma2-2b-it; data berasal dari WhatsApp, situs web, dan PDF kampus; evaluasi RAGAS + *precision*/*recall*/*similarity* | RAG *base* unggul: *faithfulness* 0,78; *answer relevancy* 0,64; *context precision* 0,81; *context recall* 0,68; skor RAGAS keseluruhan 0,72 | Penelitian ini membandingkan **empat penyedia LLM** (Gemini, OpenAI, Anthropic, Groq) yang diakses melalui API, bukan satu model lokal (Gemma2-2b-it) yang di-*fine-tune* |
| 4 | Saman, dkk. (2025) | *A RAG-Based Academic Information Chatbot Using Lightweight LLaMA and Indo-Sentence-BERT* | RAG dengan model LLaMA versi *lightweight* dan model *embedding* Indo-Sentence-BERT yang khusus dilatih untuk Bahasa Indonesia | Sistem mampu memberikan jawaban relevan dan akurat berbasis dokumen akademik dengan kebutuhan komputasi rendah | Penelitian ini menggunakan **model komersial via API** (Gemini, OpenAI, Anthropic, Groq) dan *embedding* `gemini-embedding-001`, bukan model lokal *lightweight*; domain spesifik POS PPMB ITATS dengan dataset 25 pertanyaan beranotasi |
| 5 | Swacha & Gracel (2025) | *Retrieval-Augmented Generation (RAG) Chatbots for Education: A Survey of Applications* | Tinjauan literatur (*systematic survey*) terhadap penerapan *chatbot* RAG dalam dunia pendidikan | Mengidentifikasi RAG sebagai solusi efektif untuk menanggulangi halusinasi LLM pada konteks pendidikan, serta mengulas berbagai studi kasus implementasi | Penelitian ini bersifat **implementasi konkret** pada studi kasus ITATS (bukan tinjauan), dilengkapi evaluasi kuantitatif RAGAS dan analisis pengaruh konfigurasi parameter |

Berdasarkan tinjauan tersebut, penelitian ini berkontribusi pada tiga
hal yang membedakannya dari penelitian-penelitian sebelumnya. *Pertama*,
implementasi RAG dilakukan pada **korpus dokumen Prosedur Operasi
Standar (POS) Bagian Promosi dan Penerimaan Mahasiswa Baru (PPMB)
ITATS** berbahasa Indonesia, yang merupakan domain spesifik yang
belum tercakup pada studi-studi sebelumnya. *Kedua*, evaluasi
kuantitatif menggunakan kerangka **RAGAS** dengan empat metrik utama,
yang dirancang khusus untuk mengukur kualitas sistem RAG (Es et al.,
2024) dan belum digunakan secara luas pada studi RAG berbahasa
Indonesia. *Ketiga*, penelitian ini melakukan **perbandingan empiris
antar empat penyedia LLM** (Google Gemini, OpenAI, Anthropic, dan
Groq) pada tugas yang sama, sehingga memberikan rekomendasi
konfigurasi terbaik bagi kebutuhan layanan informasi calon
mahasiswa kampus dengan beragam tingkat anggaran.

## 2.2 Natural Language Processing (NLP)

*Natural Language Processing* (NLP) adalah cabang ilmu komputer dan
kecerdasan buatan yang berfokus pada interaksi antara komputer dengan
bahasa alami manusia (Jurafsky & Martin, 2024). Tujuan utama NLP
adalah memungkinkan komputer untuk memahami, menafsirkan, dan
menghasilkan teks atau ucapan sebagaimana manusia berkomunikasi.

Beberapa tugas utama dalam NLP yang relevan dengan penelitian ini
antara lain:

1. **Question Answering (QA)** — sistem yang menerima pertanyaan
   dalam bahasa alami dan menghasilkan jawaban yang relevan, baik
   dengan menarik teks dari dokumen sumber (*extractive QA*) maupun
   dengan menghasilkan jawaban baru (*generative QA*) (Chen & Yih,
   2020).
2. **Information Retrieval (IR)** — proses pencarian dokumen atau
   potongan informasi yang relevan terhadap kueri pengguna dari
   sebuah koleksi dokumen (Manning et al., 2008).
3. **Text Generation** — proses menghasilkan teks baru yang
   gramatikal dan kontekstual berdasarkan input tertentu, biasanya
   menggunakan model generatif (Gatt & Krahmer, 2018).

Penelitian ini menggabungkan ketiga tugas tersebut: *chatbot*
menerima pertanyaan (QA), mencari potongan dokumen relevan (IR), lalu
menghasilkan jawaban berbasis konteks tersebut (Generation).

## 2.3 Large Language Model (LLM)

*Large Language Model* (LLM) adalah model bahasa berbasis *neural
network* dengan miliaran parameter yang dilatih pada korpus teks
berskala besar (Zhao et al., 2023). LLM modern umumnya dibangun di
atas arsitektur **Transformer** yang diperkenalkan oleh Vaswani et
al. (2017), yang menggunakan mekanisme *self-attention* untuk
memodelkan hubungan jangka panjang antar token dalam suatu urutan
teks.

### 2.3.1 Arsitektur Transformer

Arsitektur Transformer memiliki dua komponen utama, yaitu *encoder*
dan *decoder*. Pada model generatif seperti GPT, hanya bagian
*decoder* yang digunakan, sementara model seperti BERT hanya
menggunakan *encoder*. Mekanisme *self-attention* memungkinkan model
memperhatikan seluruh konteks input secara paralel, sehingga lebih
efisien dibanding arsitektur sebelumnya seperti *Recurrent Neural
Network* (RNN) atau *Long Short-Term Memory* (LSTM) (Vaswani et al.,
2017).

### 2.3.2 Tahapan Pelatihan LLM

Pelatihan LLM modern umumnya melalui tiga tahap (Ouyang et al.,
2022):

1. **Pre-training** — model dilatih pada korpus teks umum berskala
   besar (misalnya *web crawl*, Wikipedia, buku) untuk mempelajari
   pola bahasa secara umum.
2. **Supervised Fine-Tuning (SFT)** — model disempurnakan pada
   dataset spesifik dengan pasangan input-output beranotasi.
3. **Reinforcement Learning from Human Feedback (RLHF)** — model
   dioptimasi berdasarkan preferensi manusia agar menghasilkan
   jawaban yang aman, membantu, dan sesuai harapan.

### 2.3.3 Model LLM yang Digunakan dalam Penelitian

Penelitian ini menggunakan dan membandingkan empat penyedia LLM yang
ditampilkan pada Tabel 2.2.

**Tabel 2.2**

*Penyedia LLM yang Digunakan dalam Penelitian*

| Penyedia | Model Default | Karakteristik |
|----------|---------------|---------------|
| Google Gemini | `gemini-2.5-flash` | Memiliki *tier* gratis, multi-modal, cocok untuk Bahasa Indonesia |
| OpenAI | `gpt-4o-mini` | Berbayar, kualitas tinggi, dokumentasi luas |
| Anthropic | `claude-3-5-haiku-latest` | Berbayar, fokus pada *helpfulness* dan *safety* |
| Groq (Llama) | `llama-3.3-70b-versatile` | *Tier* gratis dengan *rate limit* tinggi, inferensi sangat cepat |

### 2.3.4 Keterbatasan LLM

Meskipun memiliki kemampuan generatif yang impresif, LLM memiliki
dua keterbatasan signifikan yang menjadi motivasi penggunaan RAG:

1. **Halusinasi (*hallucination*)** — kecenderungan menghasilkan
   informasi yang tidak akurat atau fiktif namun terdengar
   meyakinkan (Ji et al., 2023).
2. ***Knowledge cutoff*** — pengetahuan model terbatas pada data
   yang digunakan saat pelatihan dan tidak mencakup informasi
   terbaru atau dokumen privat (Kandpal et al., 2023).

## 2.4 Word Embedding

*Word embedding* adalah representasi vektor numerik dari kata atau
potongan teks pada ruang berdimensi tinggi, di mana teks yang
memiliki makna serupa memiliki posisi yang berdekatan (Mikolov et
al., 2013). Representasi ini memungkinkan komputer untuk mengukur
kemiripan semantik antar teks.

### 2.4.1 Konsep Dasar

Konsep *word embedding* didasarkan pada hipotesis distribusional
yang menyatakan bahwa kata-kata yang muncul dalam konteks serupa
cenderung memiliki makna serupa (Harris, 1954). Model klasik seperti
Word2Vec dan GloVe (Pennington et al., 2014) menghasilkan vektor
statis untuk setiap kata, sementara model modern seperti BERT dan
model embedding berbasis Transformer menghasilkan vektor
*kontekstual*, di mana representasi sebuah kata bergantung pada
kata-kata lain di sekitarnya.

### 2.4.2 Sentence Embedding

*Sentence embedding* atau *passage embedding* adalah perluasan
konsep *word embedding* untuk merepresentasikan kalimat atau
paragraf utuh sebagai satu vektor (Reimers & Gurevych, 2019). Model
*sentence embedding* yang umum digunakan dalam sistem RAG antara
lain:

1. `gemini-embedding-001` dari Google (dimensi 768)
2. `text-embedding-3-small` dari OpenAI (dimensi 1536)
3. `all-MiniLM-L6-v2` dari Sentence Transformers (dimensi 384)

### 2.4.3 Cosine Similarity

Untuk mengukur kemiripan antara dua vektor *embedding*, metrik yang
paling umum digunakan adalah *cosine similarity*, didefinisikan
sebagai:

$$
\text{cosine}(\mathbf{a}, \mathbf{b}) = \frac{\mathbf{a} \cdot \mathbf{b}}{\|\mathbf{a}\| \cdot \|\mathbf{b}\|} \quad \quad ......(1)
$$

Nilai *cosine similarity* berada pada rentang $[-1, 1]$, di mana
nilai mendekati 1 menunjukkan kemiripan tinggi, mendekati 0
menunjukkan tidak terkait, dan mendekati -1 menunjukkan berlawanan
(Singhal, 2001).

## 2.5 Basis Data Vektor (Vector Database)

Basis data vektor adalah sistem penyimpanan yang dirancang khusus
untuk menyimpan dan mencari data dalam bentuk vektor berdimensi
tinggi secara efisien (Pan et al., 2024). Berbeda dengan basis data
relasional yang melakukan pencarian berdasarkan kecocokan eksak,
basis data vektor melakukan pencarian berdasarkan kemiripan
semantik menggunakan algoritma *Approximate Nearest Neighbor* (ANN).

### 2.5.1 Algoritma Pencarian

Beberapa algoritma ANN yang umum digunakan:

1. **HNSW (Hierarchical Navigable Small World)** — algoritma
   berbasis graf yang membentuk struktur berlapis untuk pencarian
   cepat (Malkov & Yashunin, 2018).
2. **IVF (Inverted File Index)** — membagi ruang vektor ke dalam
   *cluster* dan hanya mencari di *cluster* terdekat (Jegou et al.,
   2011).
3. **PQ (Product Quantization)** — mengurangi memori dengan
   mengompresi vektor menjadi kode pendek (Johnson et al., 2021).

### 2.5.2 ChromaDB

Pada penelitian ini digunakan **ChromaDB**, sebuah basis data vektor
*open source* yang dapat dijalankan dalam mode *embedded* (berkas
lokal) maupun *server*. Karakteristik utama ChromaDB (Chroma, 2024):

1. **Persistence lokal** — data disimpan dalam berkas SQLite, tidak
   memerlukan server eksternal.
2. **API sederhana** — terintegrasi langsung dengan LangChain.
3. **Default HNSW** — menggunakan HNSW sebagai algoritma pencarian
   bawaan.
4. **Metadata filtering** — mendukung penyaringan berdasarkan
   metadata di samping pencarian vektor.

ChromaDB dipilih karena ringan, mudah disiapkan, dan cukup untuk
skala data dokumen akademik kampus tanpa perlu infrastruktur
*cloud*.

## 2.6 Retrieval-Augmented Generation (RAG)

### 2.6.1 Definisi

*Retrieval-Augmented Generation* (RAG) adalah arsitektur yang
diperkenalkan oleh Lewis et al. (2020) yang menggabungkan komponen
*retriever* berbasis pencarian dokumen dengan komponen *generator*
berbasis LLM. Tujuan utama RAG adalah meningkatkan akurasi dan
faktualitas jawaban LLM dengan memberikan konteks dari sumber yang
dapat diverifikasi.

### 2.6.2 Pipeline RAG

Sebuah sistem RAG umumnya terdiri dari dua tahap utama (Gao et al.,
2024):

**Tahap Indexing (offline):**

```
Dokumen → Loader → Splitter → Embedder → Vector Store
```

1. **Loader** — memuat dokumen sumber dari berbagai format (PDF,
   DOCX, TXT, Markdown).
2. **Splitter** — memecah dokumen menjadi *chunk* berukuran kecil
   agar muat dalam *context window* LLM.
3. **Embedder** — mengubah setiap *chunk* menjadi vektor
   menggunakan model *embedding*.
4. **Vector Store** — menyimpan vektor dan metadata ke basis data
   vektor.

**Tahap Query (online):**

```
Pertanyaan → Embedder → Vector Search → Retrieved Chunks
                                              ↓
                                    Prompt + Context
                                              ↓
                                            LLM
                                              ↓
                                          Jawaban
```

1. Pertanyaan pengguna diubah menjadi vektor *query*.
2. Sistem mencari *chunk* paling mirip di basis data vektor (*top-k
   retrieval*).
3. *Chunk* yang terambil disisipkan sebagai konteks ke dalam
   *prompt* LLM.
4. LLM menghasilkan jawaban berbasis konteks tersebut.

### 2.6.3 Keunggulan RAG

Dibandingkan pendekatan lain, RAG memiliki beberapa keunggulan
(Asai et al., 2024):

1. **Mengurangi halusinasi** — jawaban *grounded* pada dokumen
   sumber, bukan pengetahuan internal LLM.
2. **Pengetahuan dapat diperbarui** — cukup mengganti atau
   menambahkan dokumen tanpa melatih ulang model.
3. **Lebih ekonomis dibanding *fine-tuning*** — tidak memerlukan
   sumber daya komputasi besar untuk pelatihan.
4. **Auditable** — sumber jawaban dapat ditampilkan ke pengguna,
   meningkatkan transparansi.

### 2.6.4 Tantangan RAG

RAG juga memiliki sejumlah tantangan (Barnett et al., 2024):

1. **Kualitas *retrieval*** — jika *chunk* yang diambil tidak
   relevan, jawaban LLM juga tidak akan akurat.
2. **Pengaturan *chunking*** — ukuran *chunk* yang terlalu kecil
   memutus konteks, sementara terlalu besar membuang token.
3. **Konsumsi token tinggi** — konteks tambahan menambah biaya API
   per kueri.

## 2.7 Strategi Chunking

*Chunking* adalah proses memecah dokumen panjang menjadi
potongan-potongan kecil yang dapat diproses oleh model *embedding*
dan disisipkan ke dalam *context window* LLM.

### 2.7.1 Strategi yang Umum

1. **Fixed-size chunking** — memotong setiap N karakter atau token.
   Sederhana namun bisa memutus kalimat.
2. **Recursive character splitting** — memotong berdasarkan
   hierarki separator (paragraf → kalimat → kata) sehingga batas
   potongan lebih natural (LangChain, 2024).
3. **Semantic chunking** — memotong berdasarkan kemiripan semantik
   antar kalimat menggunakan *embedding* (Kamradt, 2024).

### 2.7.2 Parameter Penting

Dua parameter krusial dalam *chunking* adalah:

1. **Chunk size** — panjang setiap *chunk* (dalam karakter atau
   token).
2. **Chunk overlap** — jumlah karakter yang tumpang tindih antar
   *chunk* berurutan, untuk menjaga kontinuitas konteks.

Penelitian ini menggunakan **RecursiveCharacterTextSplitter** dari
LangChain dengan konfigurasi awal *chunk size* 800 karakter dan
*overlap* 120 karakter. Pengaruh konfigurasi ini terhadap kinerja
sistem akan dianalisis pada Bab IV.

## 2.8 Prompt Engineering

*Prompt engineering* adalah praktik merancang instruksi (*prompt*)
yang diberikan kepada LLM agar menghasilkan keluaran sesuai harapan
(Liu et al., 2023). Pada sistem RAG, *prompt* berperan penting
dalam mengarahkan LLM untuk:

1. Menggunakan hanya konteks yang diberikan, bukan pengetahuan
   internalnya.
2. Mengakui ketidaktahuan (*"saya tidak tahu"*) jika konteks tidak
   relevan.
3. Mengikuti format jawaban tertentu (misalnya menyertakan sumber).

### 2.8.1 Komponen Prompt

*Prompt* pada sistem *chatbot* umumnya terdiri dari:

1. **System prompt** — instruksi global tentang peran dan aturan
   model.
2. **Context** — potongan dokumen hasil *retrieval*.
3. **Chat history** — riwayat percakapan sebelumnya (opsional).
4. **User question** — pertanyaan pengguna saat ini.

Pada penelitian ini, *system prompt* dirancang dalam Bahasa
Indonesia dengan instruksi khusus untuk menjawab berbasis konteks
dan mengakui ketidaktahuan apabila konteks tidak memadai.

## 2.9 RAGAS (Retrieval-Augmented Generation Assessment)

**RAGAS** adalah kerangka evaluasi otomatis untuk sistem RAG yang
diperkenalkan oleh Es et al. (2024). RAGAS menggunakan pendekatan
*LLM-as-a-judge*, yaitu menggunakan LLM lain sebagai penilai untuk
mengukur kualitas jawaban tanpa memerlukan anotasi manusia secara
manual.

### 2.9.1 Empat Metrik Utama

Empat metrik utama yang disediakan RAGAS ditampilkan pada Tabel 2.3.

**Tabel 2.3**

*Metrik Evaluasi RAGAS*

| Metrik | Apa yang Diukur | Komponen yang Dievaluasi |
|--------|----------------|-------------------------|
| **Faithfulness** | Apakah jawaban *grounded* di konteks (anti-halusinasi) | Generator |
| **Answer Relevancy** | Apakah jawaban relevan dengan pertanyaan | Generator |
| **Context Precision** | Apakah konteks relevan diurutkan paling atas | Retriever |
| **Context Recall** | Apakah informasi *ground truth* tercover oleh konteks | Retriever |

Setiap metrik bernilai pada rentang $[0, 1]$, di mana 1 menunjukkan
kinerja sempurna.

### 2.9.2 Cara Kerja Singkat

1. **Faithfulness** — RAGAS memecah jawaban menjadi klaim-klaim
   atomik, lalu memeriksa apakah setiap klaim dapat disimpulkan dari
   konteks. Faithfulness $=$ jumlah klaim yang didukung $/$ total
   klaim (Es et al., 2024).
2. **Answer Relevancy** — RAGAS membangkitkan beberapa pertanyaan
   dari jawaban, lalu mengukur *cosine similarity* antara
   pertanyaan asli dan pertanyaan yang dibangkitkan (Es et al.,
   2024).
3. **Context Precision** — mengukur apakah *chunk* yang relevan
   muncul pada peringkat teratas dari hasil *retrieval*,
   menggunakan *Mean Average Precision* termodifikasi (Es et al.,
   2024).
4. **Context Recall** — memecah *ground truth* menjadi kalimat,
   lalu memeriksa apakah setiap kalimat dapat diatribusikan ke
   konteks (Es et al., 2024).

### 2.9.3 Mengapa RAGAS

RAGAS dipilih dibandingkan metrik konvensional seperti BLEU atau
ROUGE karena:

1. RAGAS dirancang spesifik untuk RAG, bukan terjemahan mesin atau
   ringkasan.
2. RAGAS dapat memisahkan kontribusi *retriever* dan *generator*.
3. RAGAS tidak memerlukan referensi jawaban tunggal; sistem RAG
   dapat menghasilkan jawaban berbeda yang sama validnya.

## 2.10 *Tools* dan *Framework*

### 2.10.1 Python

Bahasa pemrograman Python dipilih sebagai bahasa utama karena
ekosistemnya yang kaya untuk *machine learning* dan NLP, serta
ketersediaan pustaka seperti LangChain, ChromaDB, dan RAGAS.

### 2.10.2 LangChain

**LangChain** adalah *framework* Python untuk membangun aplikasi
berbasis LLM. LangChain menyediakan abstraksi tingkat tinggi untuk
komponen umum seperti *document loader*, *text splitter*,
*embeddings*, *vector store*, dan *chains* (LangChain, 2024). Pada
penelitian ini LangChain digunakan untuk:

1. Memuat dokumen dari berbagai format.
2. Memecah dokumen dengan `RecursiveCharacterTextSplitter`.
3. Mengabstraksi pemanggilan LLM multi-penyedia.
4. Mengintegrasikan ChromaDB sebagai *vector store*.

### 2.10.3 FastAPI

**FastAPI** adalah *framework web* Python berbasis ASGI yang dipilih
karena ringan, performa tinggi, mendukung dokumentasi otomatis
OpenAPI, serta validasi data berbasis Pydantic (Ramirez, 2024).
FastAPI digunakan sebagai *backend* yang menyajikan *endpoint*
*chat* dan informasi sistem ke antarmuka pengguna.

### 2.10.4 Tailwind CSS

**Tailwind CSS** adalah *framework* CSS *utility-first* yang
memungkinkan pembuatan antarmuka modern dengan menyusun *class
utility* langsung di HTML (Tailwind Labs, 2024). Tailwind dipilih
karena cepat disiapkan dan menghasilkan UI yang konsisten tanpa
menulis CSS kustom dari awal.

---

## Daftar Pustaka (Format APA — Susunan Alfabetis)

> **Catatan**: daftar di bawah adalah **saran sumber kunci**.
> Verifikasi setiap referensi sebelum dimasukkan ke daftar pustaka
> skripsi. Pengurutan alfabetis berdasarkan nama belakang penulis
> pertama, sesuai aturan APA.

Asai, A., Wu, Z., Wang, Y., Sil, A., & Hajishirzi, H. (2024).
   Self-RAG: Learning to retrieve, generate, and critique through
   self-reflection. *Proceedings of the International Conference on
   Learning Representations (ICLR)*.

Barnett, S., Kurniawan, S., Thudumu, S., Brannelly, Z., & Abdelrazek,
   M. (2024). Seven failure points when engineering a retrieval
   augmented generation system. *arXiv preprint arXiv:2401.05856*.

Brown, T., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal,
   P., et al. (2020). Language models are few-shot learners.
   *Advances in Neural Information Processing Systems (NeurIPS)*,
   33, 1877–1901.

Chen, D., & Yih, W. (2020). Open-domain question answering. In
   *Proceedings of the 58th Annual Meeting of the Association for
   Computational Linguistics: Tutorial Abstracts* (pp. 34–37).

Christian, W., Adamlu, D., Yu, A., & Suhartono, D. (2025). *Bridging
   language gaps with adaptive RAG: Improving Indonesian language
   question answering*. arXiv preprint arXiv:2510.21068.

Chroma. (2024). *Chroma documentation*. Diakses pada Mei 2026 dari
   https://docs.trychroma.com

Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2024). RAGAS:
   Automated evaluation of retrieval augmented generation.
   *Proceedings of the 18th Conference of the European Chapter of
   the Association for Computational Linguistics (EACL)*, 150–158.

Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., Bi, Y., et al. (2024).
   *Retrieval-augmented generation for large language models: A
   survey*. arXiv preprint arXiv:2312.10997.

Gatt, A., & Krahmer, E. (2018). Survey of the state of the art in
   natural language generation: Core tasks, applications and
   evaluation. *Journal of Artificial Intelligence Research*, 61,
   65–170.

Harris, Z. S. (1954). Distributional structure. *Word*, 10(2–3),
   146–162.

Hartono, L. S., Setiawan, E. I., & Singh, V. (2025). Retrieval
   augmented generation-based chatbot for prospective and current
   university students. *International Journal of Engineering, Science
   and Information Technology, 5*(3).

Jegou, H., Douze, M., & Schmid, C. (2011). Product quantization for
   nearest neighbor search. *IEEE Transactions on Pattern Analysis
   and Machine Intelligence*, 33(1), 117–128.

Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., et al. (2023).
   Survey of hallucination in natural language generation. *ACM
   Computing Surveys*, 55(12), 1–38.

Johnson, J., Douze, M., & Jegou, H. (2021). Billion-scale similarity
   search with GPUs. *IEEE Transactions on Big Data*, 7(3),
   535–547.

Jurafsky, D., & Martin, J. H. (2024). *Speech and language
   processing* (3rd ed., draft). Stanford University.

Kamradt, G. (2024). *5 levels of text splitting for retrieval*.
   GitHub Repository.

Kandpal, N., Deng, H., Roberts, A., Wallace, E., & Raffel, C. (2023).
   Large language models struggle to learn long-tail knowledge.
   *Proceedings of the 40th International Conference on Machine
   Learning (ICML)*.

LangChain. (2024). *LangChain documentation*. Diakses pada Mei 2026
   dari https://python.langchain.com

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal,
   N., et al. (2020). Retrieval-augmented generation for
   knowledge-intensive NLP tasks. *Advances in Neural Information
   Processing Systems (NeurIPS)*, 33, 9459–9474.

Liu, P., Yuan, W., Fu, J., Jiang, Z., Hayashi, H., & Neubig, G.
   (2023). Pre-train, prompt, and predict: A systematic survey of
   prompting methods in natural language processing. *ACM Computing
   Surveys*, 55(9), 1–35.

Malkov, Y. A., & Yashunin, D. A. (2018). Efficient and robust
   approximate nearest neighbor search using hierarchical navigable
   small world graphs. *IEEE Transactions on Pattern Analysis and
   Machine Intelligence*, 42(4), 824–836.

Manning, C. D., Raghavan, P., & Schütze, H. (2008). *Introduction
   to information retrieval*. Cambridge University Press.

Mikolov, T., Sutskever, I., Chen, K., Corrado, G., & Dean, J.
   (2013). Distributed representations of words and phrases and
   their compositionality. *Advances in Neural Information
   Processing Systems (NeurIPS)*, 26.

Ouyang, L., Wu, J., Jiang, X., Almeida, D., Wainwright, C. L.,
   Mishkin, P., et al. (2022). Training language models to follow
   instructions with human feedback. *Advances in Neural
   Information Processing Systems (NeurIPS)*, 35, 27730–27744.

Pan, J. J., Wang, J., & Li, G. (2024). *Survey of vector database
   management systems*. arXiv preprint arXiv:2310.14021.

Pennington, J., Socher, R., & Manning, C. D. (2014). GloVe: Global
   vectors for word representation. *Proceedings of the 2014
   Conference on Empirical Methods in Natural Language Processing
   (EMNLP)*, 1532–1543.

Ramirez, S. (2024). *FastAPI documentation*. Diakses pada Mei 2026
   dari https://fastapi.tiangolo.com

Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence
   embeddings using Siamese BERT-networks. *Proceedings of the 2019
   Conference on Empirical Methods in Natural Language Processing
   (EMNLP)*, 3982–3992.

Saman, dkk. (2025). A RAG-based academic information chatbot using
   lightweight LLaMA and Indo-Sentence-BERT. *Indonesian Journal of
   Artificial Intelligence and Data Mining (IJAIDM), 8*(3), 687–696.
   *(Catatan: nama lengkap penulis perlu diverifikasi pada PDF
   jurnal sebelum dimasukkan ke daftar pustaka final.)*

Singhal, A. (2001). Modern information retrieval: A brief overview.
   *IEEE Data Engineering Bulletin*, 24(4), 35–43.

Sugiarto, R. W., Sokibi, P., & Rizkiyah, P. (2024). Chatbot layanan
   akademik calon mahasiswa UCIC menggunakan metode
   retrieval-augmented generation. *Jurnal Riset Rumpun Ilmu Teknik
   (JURRITEK), 4*(3). https://doi.org/10.55606/jurritek.v4i3.6664

Swacha, J., & Gracel, M. (2025). Retrieval-augmented generation
   (RAG) chatbots for education: A survey of applications. *Applied
   Sciences, 15*(8), 4234. https://doi.org/10.3390/app15084234

Tailwind Labs. (2024). *Tailwind CSS documentation*. Diakses pada
   Mei 2026 dari https://tailwindcss.com

Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L.,
   Gomez, A. N., et al. (2017). Attention is all you need.
   *Advances in Neural Information Processing Systems (NeurIPS)*,
   30.

Zhao, W. X., Zhou, K., Li, J., Tang, T., Wang, X., Hou, Y., et al.
   (2023). *A survey of large language models*. arXiv preprint
   arXiv:2303.18223.
