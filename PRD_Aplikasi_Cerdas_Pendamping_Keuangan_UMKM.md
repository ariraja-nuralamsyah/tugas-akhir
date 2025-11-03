# 🧭 **Product Requirement Document (PRD)**
## **Rancang Bangun Aplikasi Cerdas Pendamping Keuangan UMKM dengan Large Language Model (LLM) dan Rule-Based Knowledge Retrieval**

---

## 1. **Ringkasan Proyek**

### 1.1 Latar Belakang
Banyak pelaku UMKM mengalami kesulitan dalam mengelola keuangan secara efektif karena keterbatasan pengetahuan finansial dan waktu untuk menganalisis laporan keuangan. Aplikasi ini dirancang sebagai **asisten cerdas pendamping keuangan** yang memanfaatkan **Large Language Model (LLM)** dan **Rule-Based Knowledge Retrieval**, untuk membantu UMKM mengelola pemasukan, pengeluaran, dan memahami kondisi finansialnya dengan mudah.

### 1.2 Tujuan
Membangun aplikasi web cerdas yang mampu:
- Membantu UMKM mencatat dan memantau keuangan.
- Memberikan saran finansial berdasarkan data keuangan pengguna.
- Menghadirkan chatbot yang dapat menjawab pertanyaan terkait keuangan pengguna dengan konteks yang relevan dan aman.

---

## 2. **Ruang Lingkup Proyek**

### 2.1 Fitur Utama
| Fitur | Deskripsi |
|-------|------------|
| **Login** | Autentikasi pengguna dengan email dan password. |
| **Dashboard** | Menampilkan ringkasan data pemasukan, pengeluaran, dan grafik keuangan. |
| **Input Keuangan** | Form untuk mencatat pemasukan dan pengeluaran (kategori, tanggal, jumlah, deskripsi). |
| **Chatbot Cerdas** | Chat interaktif yang memanfaatkan LLM (Gemini) dan Solr untuk menjawab pertanyaan terkait keuangan pengguna. |

### 2.2 Batasan Sistem
- Aplikasi berbasis web (bukan mobile).  
- Chatbot hanya menjawab pertanyaan terkait data keuangan pengguna.  
- Sistem tidak mendukung transaksi keuangan langsung (seperti transfer dana).  

---

## 3. **Arsitektur Sistem**

### 3.1 Arsitektur Umum
Aplikasi dibangun dengan arsitektur **modular berbasis service** agar mudah dikembangkan dan dipelihara.

```
+----------------------------+
|          Frontend          |
| (React.js + Tailwind CSS)  |
+-------------+--------------+
              |
              v
+----------------------------+
|          Backend           |
| Flask REST API             |
| - Auth Service             |
| - Finance Service          |
| - Chatbot Service          |
+-------------+--------------+
              |
              v
+----------------------------+
|        Database Layer      |
| MongoDB                    |
+-------------+--------------+
              |
              v
+----------------------------+
|  External Integration      |
| - Gemini (LLM API)         |
| - Solr (Knowledge Retrieval)|
+----------------------------+
```

### 3.2 Alur Chatbot
1. User mengirim pertanyaan ke chatbot.  
2. Sistem melakukan **intent recognition** menggunakan **Gemini**.  
3. Jika konteks pertanyaan terkait data keuangan:  
   - Backend mengambil data relevan dari **MongoDB** dan **Solr**.  
   - Sistem membentuk jawaban berdasarkan kombinasi data dan aturan (Rule-Based Reasoning).  
4. Jika konteks pertanyaan di luar domain:  
   - Chatbot menjawab:  
     > “Maaf, saya tidak mengerti permintaan Anda. Bisakah Anda mencoba dengan kata lain atau beri tahu saya jika Anda membutuhkan bantuan lebih lanjut?”

---

## 4. **Spesifikasi Teknis**

### 4.1 Frontend
- **Framework:** React.js  
- **UI Library:** Tailwind CSS  
- **State Management:** Context API / Redux Toolkit (opsional)  
- **Komponen Utama:**  
  - LoginPage  
  - DashboardPage  
  - InputFinancePage  
  - ChatbotPage  

### 4.2 Backend
- **Framework:** Flask (Python)  
- **Struktur Direktori Disarankan:**
  ```
  /backend
  ├── app.py
  ├── routes/
  │   ├── auth_routes.py
  │   ├── finance_routes.py
  │   └── chatbot_routes.py
  ├── services/
  │   ├── auth_service.py
  │   ├── finance_service.py
  │   └── chatbot_service.py
  ├── models/
  │   └── finance_model.py
  ├── utils/
  │   ├── solr_client.py
  │   ├── gemini_client.py
  │   └── rules.py
  └── config.py
  ```

### 4.3 Database
- **Database:** MongoDB  
- **Koleksi:**
  - `users`: data akun pengguna (email, password hash, nama).  
  - `transactions`: data pemasukan/pengeluaran (user_id, tipe, jumlah, kategori, tanggal, deskripsi).  
  - `knowledge_base`: data pengetahuan keuangan umum (untuk Solr indexing).  

### 4.4 Integrasi Eksternal
- **Gemini API**  
  - Untuk memahami intent dan konteks percakapan pengguna.  
- **Apache Solr**  
  - Untuk pencarian dokumen atau catatan keuangan yang relevan dengan query pengguna.

---

## 5. **Fungsi Chatbot**

### 5.1 Rule-Based Reasoning
Chatbot memiliki aturan tertentu untuk menjaga konteks percakapan:
```python
if "laporan" in user_message or "pemasukan" in user_message:
    return get_financial_summary(user_id)
elif "saran" in user_message:
    return generate_financial_advice(user_data)
else:
    return "Maaf, saya tidak mengerti permintaan Anda. Bisakah Anda mencoba dengan kata lain atau beri tahu saya jika Anda membutuhkan bantuan lebih lanjut?"
```

### 5.2 Knowledge Retrieval
- Sistem melakukan pencarian ke **Solr** dengan keyword dari pertanyaan user.  
- Hasil pencarian dikombinasikan dengan data aktual user untuk jawaban yang kontekstual.  

---

## 6. **Desain Antarmuka (High-Level)**

| Halaman | Komponen | Deskripsi |
|----------|-----------|-----------|
| **Login Page** | Form Login | Input email dan password, validasi user. |
| **Dashboard** | Grafik Keuangan, Ringkasan | Menampilkan total pemasukan, pengeluaran, dan saldo. |
| **Input Keuangan** | Form Input | Tambah pemasukan/pengeluaran dengan kategori. |
| **Chatbot** | Chat UI | Percakapan real-time dengan chatbot cerdas. |

---

## 7. **Skenario Penggunaan Chatbot**

### Contoh Interaksi:
**User:** “Tolong tampilkan pengeluaran bulan ini.”  
**Chatbot:** “Berikut total pengeluaran Anda bulan ini: Rp2.340.000 dari 12 transaksi.”  

**User:** “Apa saran Anda agar saya bisa menabung lebih banyak?”  
**Chatbot:** “Anda bisa mengurangi pengeluaran di kategori ‘Makanan’ sebesar 10%. Ini akan meningkatkan tabungan bulanan sekitar Rp200.000.”

**User:** “Kapan tanggal lahir saya?”  
**Chatbot:** “Maaf, saya tidak mengerti permintaan Anda. Bisakah Anda mencoba dengan kata lain atau beri tahu saya jika Anda membutuhkan bantuan lebih lanjut?”

---

## 8. **Non-Functional Requirements**

| Kategori | Deskripsi |
|-----------|-----------|
| **Keamanan** | Password disimpan dengan hash (bcrypt), API dilindungi JWT Token. |
| **Kinerja** | Respon chatbot < 3 detik untuk query lokal. |
| **Ketersediaan** | Sistem berjalan 24/7 selama server aktif. |
| **Kemudahan Penggunaan** | UI sederhana dan responsif. |
| **Skalabilitas** | Backend dapat ditingkatkan untuk menangani banyak pengguna secara paralel. |

---

## 9. **Timeline Pengembangan (Estimasi)**

| Tahap | Durasi | Output |
|--------|---------|---------|
| 1. Analisis dan Desain | 1 minggu | PRD, ERD, UI Mockup |
| 2. Pembuatan Backend Flask + DB | 2 minggu | API siap digunakan |
| 3. Pembuatan Frontend React | 2 minggu | UI & Integrasi API |
| 4. Integrasi Gemini & Solr | 2 minggu | Chatbot berfungsi penuh |
| 5. Pengujian & Dokumentasi | 1 minggu | Uji coba & laporan akhir |
| **Total Estimasi** | **8 minggu (2 bulan)** | Aplikasi siap digunakan |

---

## 10. **Dokumentasi Tambahan**

- **LLM Prompt Template (contoh untuk Gemini):**
  ```
  Anda adalah asisten keuangan untuk UMKM.
  Gunakan data pengguna dan hasil pencarian Solr untuk memberikan jawaban relevan.
  Jika pertanyaan tidak terkait keuangan pengguna, balas dengan pesan standar.
  ```

- **Solr Index Field:**
  ```
  id, title, content, tags, created_at
  ```
