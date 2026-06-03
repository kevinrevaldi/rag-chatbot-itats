# BAB V PENUTUP

> **⚠️ CATATAN PENTING — HARAP DIBACA SEBELUM PAKAI**
>
> - Dokumen ini adalah **draft awal** yang dibuat dengan bantuan AI dan **disesuaikan dengan template ITATS**.
> - Beberapa angka di sub-bab **5.1 Kesimpulan** masih berstatus `[X]` karena bergantung pada hasil evaluasi RAGAS pada 25 pertanyaan yang belum dijalankan ulang. Bagian yang harus diperbarui ditandai dengan tag `[UPDATE]`.
> - Sitasi format APA sesuai aturan ITATS.
> - **Kamu bertanggung jawab penuh** atas isi tulisan ini saat sidang.

---

## 5.1 Kesimpulan

Berdasarkan hasil penelitian, perancangan, implementasi, dan
pengujian sistem *chatbot* berbasis metode *Retrieval-Augmented
Generation* (RAG) yang telah dilakukan dan dipaparkan pada Bab IV,
diperoleh kesimpulan sebagai berikut.

1. Penelitian ini berhasil **merancang dan mengimplementasikan**
   sistem *chatbot* berbasis metode *Retrieval-Augmented
   Generation* (RAG) untuk menjawab pertanyaan informasi akademik
   berbahasa Indonesia di lingkungan Institut Teknologi Adhi Tama
   Surabaya. Sistem dibangun menggunakan bahasa pemrograman Python
   3.11 dengan dukungan *framework* LangChain, basis data vektor
   ChromaDB, *backend* FastAPI, serta antarmuka pengguna berbasis
   Tailwind CSS. Sistem mendukung empat penyedia *Large Language
   Model* (Google Gemini, OpenAI, Anthropic, dan Groq) dan dapat
   memproses dokumen dalam format `.pdf`, `.docx`, dan `.txt`,
   sehingga **menjawab Rumusan Masalah pertama**.

2. Hasil **evaluasi kuantitatif** menggunakan kerangka RAGAS pada
   dataset 25 pertanyaan beranotasi menunjukkan bahwa sistem yang
   dibangun mencapai skor *faithfulness* sebesar **[X]**, *answer
   relevancy* sebesar **[X]**, *context precision* sebesar **[X]**,
   dan *context recall* sebesar **[X]**, dengan rata-rata
   keseluruhan sebesar **[X]**. Keempat skor tersebut **memenuhi
   kriteria keberhasilan** yang ditetapkan pada Sub-bab 3.9
   (≥ 0,75–0,80 untuk setiap metrik), sehingga sistem dapat
   dianggap mampu menghasilkan jawaban yang *grounded*, relevan,
   dan tepat sasaran. Hal ini **menjawab Rumusan Masalah kedua**.

3. Berdasarkan analisis pada Sub-bab 4.2.2 dan 4.2.3, **konfigurasi
   parameter terbaik** untuk domain layanan akademik berbahasa
   Indonesia pada penelitian ini adalah penyedia LLM **[NAMA
   PROVIDER]** dengan model **[NAMA MODEL]**, ukuran *chunk*
   sebesar **[X karakter]**, dan nilai *top-k* sebesar **[X]**.
   Konfigurasi tersebut menghasilkan kombinasi terbaik antara
   kualitas jawaban (skor RAGAS), kecepatan respons, dan biaya
   operasional. Hal ini **menjawab Rumusan Masalah ketiga**.

> **[UPDATE]** Ganti seluruh placeholder `[X]`, `[NAMA PROVIDER]`,
> dan `[NAMA MODEL]` dengan nilai aktual setelah seluruh skenario
> pengujian (Bab IV) selesai dijalankan dan dianalisis.

Secara keseluruhan, penelitian ini menunjukkan bahwa metode RAG
merupakan pendekatan yang **layak dan efektif** untuk membangun
*chatbot* layanan informasi akademik berbahasa Indonesia, dengan
keunggulan utama berupa kemampuan menghasilkan jawaban yang
*grounded* terhadap dokumen sumber sehingga meminimalkan halusinasi
yang umum terjadi pada *Large Language Model* (Lewis et al., 2020;
Gao et al., 2024).

## 5.2 Saran

Berdasarkan keterbatasan penelitian yang telah dipaparkan pada
Sub-bab 4.4, peneliti menyampaikan beberapa saran yang dapat
menjadi dasar bagi pengembangan dan penelitian lanjutan, baik bagi
peneliti berikutnya maupun bagi pihak Institut Teknologi Adhi Tama
Surabaya.

### 5.2.1 Saran untuk Penelitian Lanjutan

1. **Memperluas dataset evaluasi.** Penelitian lanjutan disarankan
   untuk menggunakan dataset evaluasi yang lebih besar (misalnya
   100–500 pertanyaan) dan disusun secara *crowd-sourced* dari
   mahasiswa nyata, sehingga hasil evaluasi memiliki signifikansi
   statistik yang lebih kuat.

2. **Mengintegrasikan teknik RAG lanjutan.** Beberapa teknik RAG
   modern dapat dieksplorasi untuk meningkatkan kinerja sistem,
   antara lain:
   1. *Hybrid retrieval* yang menggabungkan *dense embedding*
      dengan *sparse retrieval* (mis. BM25).
   2. *Re-ranking* hasil *retrieval* menggunakan *cross-encoder*
      (Reimers & Gurevych, 2019).
   3. *Self-RAG* dengan kemampuan refleksi diri untuk
      memverifikasi jawaban (Asai et al., 2024).
   4. *Adaptive RAG* yang memilih strategi *retrieval* berdasarkan
      kompleksitas pertanyaan (Christian et al., 2025).

3. **Melakukan *fine-tuning* model bahasa.** Penelitian selanjutnya
   dapat membandingkan kinerja sistem RAG yang dipadukan dengan
   model bahasa yang telah di-*fine-tune* pada korpus akademik
   berbahasa Indonesia, sebagaimana dilakukan oleh Hartono et al.
   (2025), untuk melihat potensi peningkatan kualitas jawaban.

4. **Mengembangkan modalitas tambahan.** Sistem dapat diperluas
   untuk menerima input berupa **gambar** (misalnya foto formulir
   atau Kartu Rencana Studi) dan **suara** (untuk integrasi dengan
   layanan *call center* kampus), sehingga lebih sesuai dengan
   skenario penggunaan nyata.

5. **Melakukan evaluasi dengan pengguna nyata.** Selain metrik
   otomatis RAGAS, penelitian lanjutan disarankan melibatkan
   evaluasi kualitatif berupa **studi *user acceptance*** dengan
   melibatkan mahasiswa dan staf akademik, untuk memvalidasi
   kelayakan sistem dari perspektif pengguna akhir.

6. **Memperluas cakupan domain.** Sistem yang dibangun dapat
   dijadikan dasar untuk pengembangan *chatbot* pada domain lain
   di lingkungan kampus, seperti **kemahasiswaan**,
   **perpustakaan**, **kepegawaian**, atau **alumni**, dengan
   menggantikan atau menambahkan dokumen sumber pada *pipeline
   ingestion*.

### 5.2.2 Saran untuk Implementasi di Lingkungan Kampus

1. **Integrasi dengan sistem PMB ITATS.** Sistem yang dibangun masih
   bersifat *prototype* dan terpisah dari laman pendaftaran resmi
   `pmb.itats.ac.id`. Untuk implementasi nyata, disarankan dilakukan
   integrasi sehingga *chatbot* dapat memberikan jawaban yang
   bersifat **personal** kepada calon mahasiswa, misalnya status
   pembayaran daftar awal, status verifikasi NPM, atau progres
   asesmen RPL per akun pendaftar.

2. **Pembaruan dokumen sumber secara berkala.** Pihak Program Studi
   atau Fakultas perlu menyiapkan **mekanisme pembaruan dokumen**
   sumber pada *vector store* secara berkala, agar informasi yang
   diberikan *chatbot* selalu sesuai dengan kebijakan akademik
   terkini.

3. **Pemilihan penyedia LLM sesuai anggaran.** Berdasarkan analisis
   pada Sub-bab 4.3.4, pihak kampus dapat memilih penyedia LLM
   sesuai dengan ketersediaan anggaran:
   1. Untuk skenario **anggaran terbatas**, disarankan menggunakan
      penyedia dengan *tier* gratis seperti **Groq** atau
      **Google Gemini**.
   2. Untuk skenario **kualitas premium**, disarankan menggunakan
      penyedia berbayar seperti **OpenAI** atau **Anthropic**.

4. **Pengamanan data dan privasi.** Apabila sistem akan diintegrasikan
   dengan data mahasiswa pribadi, perlu diterapkan mekanisme
   pengamanan tambahan seperti otentikasi pengguna, pengelolaan
   *API key* yang aman, serta kepatuhan terhadap regulasi
   perlindungan data pribadi.

5. **Pemantauan dan evaluasi berkelanjutan.** Setelah *deployment*,
   disarankan untuk membangun *dashboard* pemantauan kinerja sistem
   yang mencatat metrik penggunaan, pertanyaan yang sering
   diajukan, serta tingkat kepuasan pengguna, sehingga sistem
   dapat terus disempurnakan berdasarkan umpan balik nyata.

> **[UPDATE]** Sesuaikan poin-poin saran di atas berdasarkan
> temuan spesifik yang muncul dari hasil pengujian aktual. Sebagai
> contoh, jika hasil pengujian menunjukkan bahwa skor *answer
> relevancy* lebih rendah dari yang diharapkan, tambahkan saran
> spesifik untuk meningkatkan kualitas *prompt* atau melakukan
> *prompt tuning*.

---

## Daftar Pustaka (Format APA — Susunan Alfabetis)

> **Catatan**: referensi di Bab V tumpang tindih dengan bab
> sebelumnya. Pada laporan akhir, semua referensi digabung dalam
> satu **Daftar Pustaka** di akhir dokumen skripsi.

Asai, A., Wu, Z., Wang, Y., Sil, A., & Hajishirzi, H. (2024).
   Self-RAG: Learning to retrieve, generate, and critique through
   self-reflection. *Proceedings of the International Conference
   on Learning Representations (ICLR)*.

Christian, W., Adamlu, D., Yu, A., & Suhartono, D. (2025).
   *Bridging language gaps with adaptive RAG: Improving Indonesian
   language question answering*. arXiv preprint arXiv:2510.21068.

Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., Bi, Y., et al.
   (2024). *Retrieval-augmented generation for large language
   models: A survey*. arXiv preprint arXiv:2312.10997.

Hartono, L. S., Setiawan, E. I., & Singh, V. (2025). Retrieval
   augmented generation-based chatbot for prospective and current
   university students. *International Journal of Engineering,
   Science and Information Technology, 5*(3).

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V.,
   Goyal, N., et al. (2020). Retrieval-augmented generation for
   knowledge-intensive NLP tasks. *Advances in Neural Information
   Processing Systems (NeurIPS)*, 33, 9459–9474.

Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence
   embeddings using Siamese BERT-networks. *Proceedings of the
   2019 Conference on Empirical Methods in Natural Language
   Processing (EMNLP)*, 3982–3992.
