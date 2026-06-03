# BAB I PENDAHULUAN

> **⚠️ CATATAN PENTING — HARAP DIBACA SEBELUM PAKAI**
>
> - Dokumen ini adalah **draft awal** yang dibuat dengan bantuan AI dan **disesuaikan dengan template ITATS**. **WAJIB kamu baca, pahami, dan revisi** sebelum diserahkan ke pembimbing.
> - Sitasi menggunakan format **APA** sesuai contoh di buku panduan ITATS.
> - Semua sumber sitasi adalah **saran**; kamu wajib verifikasi setiap referensi sebelum dimasukkan ke daftar pustaka.
> - **Kamu bertanggung jawab penuh** atas isi tulisan ini saat sidang.

---

## 1.1 Latar Belakang

Perkembangan teknologi informasi di era digital telah mengubah cara
perguruan tinggi dalam menyediakan layanan informasi kepada calon
mahasiswa. Setiap tahun, **Institut Teknologi Adhi Tama Surabaya
(ITATS)** menerima ribuan pertanyaan berulang dari calon mahasiswa
baru, khususnya yang ditujukan kepada Bagian Promosi dan Penerimaan
Mahasiswa Baru (PPMB). Pertanyaan-pertanyaan tersebut umumnya
berkaitan dengan **Prosedur Operasi Standar (POS)** yang berlaku di
ITATS, antara lain pendaftaran mahasiswa baru jenjang Sarjana dan
Pascasarjana jalur reguler, prosedur Rekognisi Pembelajaran Lampau
(RPL) Tipe A1 dan A2, penggantian Nomor Pokok Mahasiswa (NPM) dan
pindah jalur pendaftaran, hingga prosedur pindah tahun ajaran
akademik. Pertanyaan tersebut umumnya dijawab oleh staf PPMB melalui
*front line*, surat elektronik, atau tatap muka langsung, yang
terbatas pada jam kerja dan rentan terhadap keterlambatan respons.

Kemajuan pesat di bidang *Natural Language Processing* (NLP), khususnya
kehadiran *Large Language Model* (LLM) seperti GPT, Gemini, Llama, dan
Claude, membuka peluang otomatisasi layanan informasi melalui sistem
*chatbot* yang mampu memahami dan menjawab pertanyaan dalam bahasa alami
(Brown et al., 2020). Namun, pemanfaatan LLM secara langsung (*zero-shot*)
untuk menjawab pertanyaan spesifik mengenai kebijakan akademik menimbulkan
dua permasalahan utama:

1. **Halusinasi (*hallucination*)**, yaitu kecenderungan LLM menghasilkan
   jawaban yang terdengar meyakinkan namun tidak akurat atau bahkan
   fiktif (Ji et al., 2023). Hal ini fatal apabila digunakan pada domain
   akademik yang mensyaratkan ketelitian.
2. **Keterbatasan pengetahuan (*knowledge cutoff*)**, yaitu LLM hanya
   mengetahui data yang digunakan saat pelatihan dan tidak memiliki akses
   pada dokumen privat seperti pedoman akademik internal kampus
   (Kandpal et al., 2023).

Untuk mengatasi dua permasalahan tersebut, Lewis et al. (2020)
memperkenalkan arsitektur *Retrieval-Augmented Generation* (RAG), yang
menggabungkan kemampuan *retrieval* berbasis *vector similarity search*
dengan generasi teks oleh LLM. Dalam arsitektur RAG, dokumen sumber
terlebih dahulu diubah menjadi representasi vektor (*embedding*) dan
disimpan di dalam basis data vektor. Ketika pengguna mengajukan
pertanyaan, sistem mencari potongan dokumen (*chunk*) yang paling
relevan, lalu menyisipkannya ke dalam *prompt* LLM sebagai konteks.
Dengan cara ini, jawaban yang dihasilkan berbasis pada dokumen sumber
(*grounded*), sehingga potensi halusinasi berkurang secara signifikan
(Gao et al., 2024).

Meskipun sejumlah penelitian telah mengimplementasikan RAG untuk
berbagai domain, masih terdapat kesenjangan (*research gap*) pada
konteks layanan akademik perguruan tinggi Indonesia, antara lain:

1. Minimnya studi yang mengevaluasi kualitas RAG pada korpus berbahasa
   Indonesia secara kuantitatif dengan metrik standar seperti
   *faithfulness* dan *answer relevancy*.
2. Kurangnya perbandingan kinerja antar *Large Language Model* pada
   tugas menjawab pertanyaan akademik berbahasa Indonesia.
3. Belum adanya sistem terintegrasi yang sekaligus menyediakan
   *backend* API dan antarmuka pengguna modern untuk adopsi di
   lingkungan kampus.

Berdasarkan latar belakang tersebut, penelitian ini dilakukan untuk
mengimplementasikan *chatbot* berbasis metode *Retrieval-Augmented
Generation* pada domain akademik, disertai evaluasi kuantitatif
menggunakan kerangka **RAGAS** (*Retrieval-Augmented Generation
Assessment*) (Es et al., 2024). Hasil penelitian diharapkan dapat
menjadi prototipe yang bermanfaat bagi ITATS, khususnya Program Studi
Sistem Informasi, dalam menyediakan layanan informasi akademik yang
tersedia 24 jam, konsisten, dan berbasis sumber dokumen resmi.

## 1.2 Rumusan Masalah

Berdasarkan latar belakang di atas, rumusan masalah pada penelitian ini
adalah sebagai berikut:

1. Bagaimana merancang dan mengimplementasikan *chatbot* berbasis
   metode *Retrieval-Augmented Generation* (RAG) untuk menjawab
   pertanyaan seputar informasi akademik berbahasa Indonesia?
2. Bagaimana kualitas jawaban yang dihasilkan *chatbot* apabila diukur
   menggunakan metrik *faithfulness*, *answer relevancy*, *context
   precision*, dan *context recall* dari kerangka RAGAS?
3. Bagaimana pengaruh konfigurasi parameter (ukuran *chunk*, nilai
   *top-k retrieval*, dan pilihan model LLM) terhadap kinerja
   *chatbot* yang dibangun?

## 1.3 Tujuan Penelitian

Berdasarkan rumusan masalah di atas, tujuan penelitian ini adalah:

1. Mengimplementasikan *chatbot* berbasis metode *Retrieval-Augmented
   Generation* untuk menjawab pertanyaan informasi akademik berbahasa
   Indonesia secara *grounded* terhadap dokumen sumber.
2. Mengevaluasi kualitas sistem RAG yang dibangun secara kuantitatif
   menggunakan kerangka RAGAS dengan empat metrik: *faithfulness*,
   *answer relevancy*, *context precision*, dan *context recall*.
3. Menganalisis pengaruh konfigurasi parameter (ukuran *chunk*, nilai
   *top-k retrieval*, dan pilihan model LLM) terhadap kinerja sistem,
   sehingga diperoleh rekomendasi konfigurasi terbaik pada domain
   akademik berbahasa Indonesia.

## 1.4 Manfaat Penelitian

Manfaat yang diharapkan dari penelitian ini meliputi manfaat teoretis
dan manfaat praktis sebagai berikut.

**Manfaat Teoretis:**

1. Memberikan kontribusi pada studi penerapan *Retrieval-Augmented
   Generation* untuk Bahasa Indonesia, yang masih relatif sedikit
   dibanding studi berbahasa Inggris.
2. Menyediakan data perbandingan kinerja empiris antar *Large Language
   Model* pada tugas tanya jawab akademik berbahasa Indonesia, yang
   dapat menjadi referensi penelitian lanjutan.
3. Memperkenalkan penerapan kerangka evaluasi RAGAS pada konteks
   layanan akademik perguruan tinggi Indonesia.

**Manfaat Praktis:**

1. **Bagi mahasiswa ITATS** — tersedianya layanan informasi akademik
   mandiri yang dapat diakses 24 jam, konsisten, dan selalu merujuk ke
   dokumen resmi kampus.
2. **Bagi staf akademik** — berkurangnya beban pertanyaan berulang
   sehingga staf dapat berfokus pada kasus yang kompleks.
3. **Bagi Program Studi Sistem Informasi ITATS** — tersedianya
   prototipe yang dapat diadopsi, diperluas, dan diintegrasikan dengan
   sistem informasi akademik (SIAKAD) kampus.
4. **Bagi peneliti lain** — tersedianya arsitektur modular yang dapat
   dijadikan dasar pengembangan *chatbot* di domain lain (misalnya
   perpustakaan, kepegawaian, atau pemerintahan).

## 1.5 Batasan Masalah

Agar penelitian ini fokus dan terarah, ruang lingkup dibatasi sebagai
berikut:

1. **Domain** — *chatbot* hanya menjawab pertanyaan yang berkaitan
   dengan dokumen Prosedur Operasi Standar (POS) Bagian Promosi dan
   Penerimaan Mahasiswa Baru (PPMB) ITATS, mencakup pendaftaran
   mahasiswa baru program Sarjana dan Pascasarjana jalur reguler,
   Rekognisi Pembelajaran Lampau (RPL) Tipe A1 dan A2, penggantian
   NPM dan pindah jalur pendaftaran, serta pindah tahun ajaran
   akademik.
2. **Bahasa** — pertanyaan dan jawaban menggunakan Bahasa Indonesia.
3. **Format sumber** — dokumen input yang didukung berupa berkas
   `.pdf`, `.docx`, dan `.txt`.
4. **Model bahasa (LLM)** — pengujian dilakukan terhadap model yang
   tersedia melalui API publik, yaitu Google Gemini, OpenAI GPT,
   Anthropic Claude, dan Llama (melalui Groq). Pelatihan ulang
   (*fine-tuning*) LLM tidak termasuk dalam lingkup penelitian.
5. **Model embedding** — menggunakan model *pre-trained* dari Google
   Gemini (`gemini-embedding-001`) atau OpenAI
   (`text-embedding-3-small`).
6. **Basis data vektor** — menggunakan ChromaDB dengan mode
   *persistent-local* (tanpa *deployment cloud*).
7. **Evaluasi** — menggunakan kerangka RAGAS dengan empat metrik
   utama: *faithfulness*, *answer relevancy*, *context precision*, dan
   *context recall*. Evaluasi dilakukan pada dataset Q&A beranotasi
   yang disusun oleh peneliti.
8. **Modalitas** — hanya *text-to-text*. Penelitian tidak mencakup
   input suara, gambar, ataupun jawaban multi-modal.
9. **Skala** — penelitian bersifat *prototype*; aspek skalabilitas
   (*load balancing*, *horizontal scaling*) tidak dibahas.

## 1.6 Metodologi

Penelitian ini menggunakan metode penelitian eksperimental dengan
pendekatan *Research and Development* (R&D). Pendekatan ini dipilih
karena tujuan utama penelitian adalah merancang, membangun, dan
menguji sebuah produk berupa sistem *chatbot* berbasis
*Retrieval-Augmented Generation* (RAG), sekaligus menganalisis
kinerjanya secara kuantitatif.

Tahapan penelitian secara umum meliputi:

1. **Studi literatur** — tinjauan teori dan penelitian terdahulu yang
   berkaitan dengan RAG, LLM, *embedding*, basis data vektor, dan
   kerangka evaluasi RAGAS.
2. **Pengumpulan data** — pengumpulan dokumen Prosedur Operasi
   Standar (POS) Bagian Promosi dan Penerimaan Mahasiswa Baru
   (PPMB) ITATS dan penyusunan dataset evaluasi berupa pasangan
   pertanyaan dan jawaban referensi.
3. **Perancangan sistem** — perancangan arsitektur *chatbot* yang
   terdiri atas lapisan presentasi, API, *RAG core*, dan data.
4. **Implementasi** — pengembangan kode sumber menggunakan bahasa
   Python dan *framework* LangChain serta *backend* FastAPI.
5. **Pengujian** — evaluasi kuantitatif menggunakan empat metrik
   RAGAS pada dataset yang telah disiapkan, dengan beberapa skenario
   variasi parameter.
6. **Analisis dan pelaporan** — interpretasi hasil pengujian untuk
   menjawab rumusan masalah dan menyusun kesimpulan.

Penjelasan lebih lengkap mengenai metodologi, arsitektur sistem,
*pipeline* perancangan, serta skenario pengujian akan dijelaskan pada
**Bab III**.

## 1.7 Sistematika Penulisan

Laporan penelitian ini disusun ke dalam lima bab dengan rincian
sebagai berikut.

**BAB I PENDAHULUAN** — pada bab ini akan membahas mengenai latar
belakang, rumusan masalah, tujuan, manfaat, batasan masalah,
metodologi, dan sistematika penulisan.

**BAB II LANDASAN TEORI** — pada bab ini membahas tentang dasar teori
mengenai topik penelitian yang diangkat, meliputi *Natural Language
Processing*, *Large Language Model*, *word embedding*, basis data
vektor, arsitektur *Retrieval-Augmented Generation*, kerangka
evaluasi RAGAS, serta penelitian terdahulu yang relevan.

**BAB III ANALISA DAN PERANCANGAN SISTEM / METODOLOGI PENELITIAN** —
bab ini berisi tentang perancangan dari sistem yang dibuat, meliputi
metode penelitian, alat dan bahan, tahapan penelitian, arsitektur
sistem, *pipeline ingestion* dan *query*, perancangan dataset
evaluasi, serta skenario pengujian.

**BAB IV HASIL DAN PEMBAHASAN** — bab ini membahas tentang penjelasan
terkait hasil implementasi sistem, tampilan antarmuka pengguna, hasil
pengukuran metrik RAGAS, serta pembahasan mengenai pengaruh
konfigurasi parameter terhadap kinerja sistem.

**BAB V PENUTUP** — berisi kesimpulan yang menjawab rumusan masalah
serta saran yang operasional berdasarkan temuan penelitian sebagai
tindak lanjut sumbangan penelitian bagi perkembangan teori maupun
praktek bidang yang diteliti.

---

## Daftar Referensi (Saran — Format APA)

> **Catatan**: daftar di bawah adalah **saran sumber kunci** yang sebaiknya
> dimasukkan. Verifikasi setiap referensi sebelum dimasukkan ke daftar
> pustaka skripsi. Format APA mengikuti contoh di buku panduan ITATS.

Brown, T., Mann, B., Ryder, N., et al. (2020). Language models are
   few-shot learners. *Advances in Neural Information Processing
   Systems (NeurIPS)*, 33, 1877–1901.

Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2024). RAGAS:
   Automated evaluation of retrieval augmented generation. *Proceedings
   of the 18th Conference of the European Chapter of the Association
   for Computational Linguistics (EACL)*, 150–158. **(WAJIB disitasi —
   paper asli RAGAS)**

Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., Bi, Y., et al. (2024).
   *Retrieval-augmented generation for large language models: A survey*.
   arXiv preprint arXiv:2312.10997.

Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., et al. (2023).
   Survey of hallucination in natural language generation. *ACM
   Computing Surveys*, 55(12), 1–38.

Kandpal, N., Deng, H., Roberts, A., Wallace, E., & Raffel, C. (2023).
   Large language models struggle to learn long-tail knowledge.
   *Proceedings of the 40th International Conference on Machine
   Learning (ICML)*.

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N.,
   et al. (2020). Retrieval-augmented generation for knowledge-intensive
   NLP tasks. *Advances in Neural Information Processing Systems
   (NeurIPS)*, 33, 9459–9474. **(WAJIB disitasi — paper asli RAG)**
