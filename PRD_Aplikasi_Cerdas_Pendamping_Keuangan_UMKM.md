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
| **Multi-Tenant System** | Satu platform untuk banyak merchant dengan isolasi data penuh. |
| **Role-Based Access Control** | 3 roles (Super Admin, Admin Merchant, Accountant) dengan granular permissions. |
| **Category Management** | Sistem kategori fleksibel: 9 kategori default + unlimited custom per merchant. |
| **Excel Import/Export** | Bulk import transaksi via Excel dengan 15+ validation rules. |
| **Financial Reports** | Laporan bulanan, tahunan, dan analisis per kategori dengan export PDF/Excel. |
| **2FA Email OTP** | Two-factor authentication untuk password change dengan 6-digit OTP. |
| **User Activation** | Workflow approval untuk user yang join merchant dengan email notifications. |
| **Date Range Filter** | Filter transaksi dengan 8 *quick presets* (Hari Ini, Minggu Ini, Bulan Ini, dll). |

### 2.2 Batasan Sistem
- Aplikasi berbasis web, dengan *responsive design* untuk *mobile browser*.
- Chatbot hanya menjawab pertanyaan terkait data keuangan pengguna (**35+ patterns**).
- Sistem tidak mendukung transaksi keuangan langsung (seperti transfer dana).
- Bahasa Indonesia *only* dengan *full Indonesian support*.

---

## 3. **Arsitektur Sistem**

### 3.1 Arsitektur Umum
Aplikasi dibangun dengan arsitektur **modular berbasis service** agar mudah dikembangkan dan dipelihara.

```
+----------------------------+
|          Frontend          |
| (React.js + Tailwind CSS)  |
| - Components               |
| - Pages                    |
| - Context API              |
+-------------+--------------+
              |
              v
+----------------------------+
|          Backend           |
| Flask REST API             |
| - Auth Service             |
| - Finance Service          |
| - Chatbot Service          |
| - Report Service           |
| - Category Service         |
| - Merchant Service         |
| - Import Service           |
| - OTP Service              |
| - Audit Service            |
+-------------+--------------+
              |
              v
+----------------------------+
|        Database Layer      |
| MongoDB (7 Collections)    |
| - merchants                |
| - users                    |
| - transactions             |
| - categories               |
| - chat_history             |
| - otp                      |
+-------------+--------------+
              |
              v
+----------------------------+
|  External Integration      |
| - Gemini (LLM API)         |
| - Solr (Knowledge Retrieval)|
| - Gmail SMTP (Email)       |
+----------------------------+
```

### 3.2 Alur Chatbot 
1. User mengirim pertanyaan ke chatbot.  
2. Sistem melakukan **intent recognition** menggunakan **Gemini**.  
3. **Context Awareness**: Sistem mengingat 5 pesan terakhir untuk conversation flow yang natural.
4. **Pattern Detection**: Sistem mendeteksi 35+ pola pertanyaan:
   - Single period queries ("pendapatan bulan ini", "bulan oktober")
   - Comparison queries ("bulan ini vs bulan lalu", "oktober vs agustus")
   - Date range queries ("dari september sampai oktober")
   - Context-aware responses ("boleh", "ya", "oke")
5. Jika konteks pertanyaan terkait data keuangan:  
   - Backend mengambil data relevan dari **MongoDB** (user's transactions).
   - Backend mencari knowledge dari **Solr** (financial knowledge base).
   - Sistem membentuk jawaban berdasarkan kombinasi data dan aturan (Rule-Based Reasoning).  
6. Jika konteks pertanyaan di luar domain:  
   - Chatbot menjawab:  
     > "Maaf, saya tidak mengerti permintaan Anda. Bisakah Anda mencoba dengan kata lain atau beri tahu saya jika Anda membutuhkan bantuan lebih lanjut?"

### 3.3 Design Patterns yang Diimplementasikan
- **Layered Architecture**: Routes → Services → Models
- **Service-Oriented Design**: Modular services untuk setiap domain
- **Repository Pattern**: Data access abstraction
- **Middleware Pattern**: JWT authentication
- **Singleton Pattern**: DB & API connections
- **Factory Pattern**: Response creation
- **Strategy Pattern**: Chatbot response strategies
- 
---


## 4. **Spesifikasi Teknis**

### 4.1 Frontend
- **Framework:** React.js 18+
- **Build Tool:** Vite
- **UI Library:** Tailwind CSS 3+
- **State Management:** Context API (AuthContext, ToastContext)
- **Routing:** React Router v6
- **HTTP Client:** Axios
- **Icons:** Lucide React
- **Testing:** Vitest + React Testing Library 

### 4.2 Backend
### 4.2 Backend
- **Framework:** Flask 3.0+ (Python 3.10+)
- **Authentication:** JWT (Flask-JWT-Extended) dengan 24h expiration
- **Password:** Bcrypt (12 rounds)
- **Email:** Flask-Mail (Gmail SMTP)
- **Excel:** openpyxl, pandas, numpy
- **Testing:** Pytest
- 
- **Struktur Direktori Disarankan:**
  ```
  /backend
  ├── app.py                          # Application entry point
  ├── config.py                       # Configuration management
  ├── requirements.txt                # Python dependencies
  ├── .env                            # Environment variables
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
  └── tests/
      ├── conftest.py                # Test fixtures
      ├── test_auth.py               
  
  ```

### 4.3 Database
- **Database:** MongoDB  
- **ODM:** PyMongo
- 
- **Koleksi:**
 1. **users**: Data akun pengguna
   ```javascript
   {
     _id: ObjectId,
     merchant_id: ObjectId,
     email: String (unique),
     password: String (hashed),
     name: String,
     role: String ("super_admin"/"admin_merchant"/"accountant_merchant"),
     is_active: Boolean,
     activation_status: String ("pending"/"approved"),
     requested_at: Date,
     activated_at: Date,
     activated_by: ObjectId,
     created_at: Date,
     updated_at: Date
   }
   ```

2. **transactions**: Data pemasukan/pengeluaran
   ```javascript
   {
     _id: ObjectId,
     merchant_id: ObjectId,
     user_id: ObjectId,
     type: String ("income"/"expense"),
     amount: Number,
     category: String,
     date: Date,
     description: String,
     created_by: ObjectId,
     created_by_name: String,
     created_at: Date,
     updated_by: ObjectId,
     updated_by_name: String,
     updated_at: Date
   }
   ```

3. **merchants**: Data merchant
   ```javascript
   {
     _id: ObjectId,
     name: String,
     email: String (unique),
     phone: String,
     address: String,
     merchant_code: String (unique, "MRC-XXXX"),
     code_generated_at: Date,
     status: String ("active"/"inactive"),
     created_at: Date,
     updated_at: Date
   }
   ```

4. **categories**: Kategori transaksi (default + custom)
   ```javascript
   {
     _id: ObjectId,
     merchant_id: ObjectId | null,
     name: String,
     type: String ("income"/"expense"),
     is_default: Boolean,
     is_active: Boolean,
     created_by: ObjectId,
     created_by_name: String,
     created_at: Date,
     updated_at: Date
   }
   ```

5. **chat_history**: Riwayat percakapan chatbot
   ```javascript
   {
     _id: ObjectId,
     merchant_id: ObjectId,
     user_id: ObjectId,
     role: String ("user"/"assistant"),
     message: String,
     timestamp: Date,
     context: Object
   }
   ```

6. **otp**: Kode OTP untuk 2FA
   ```javascript
   {
     _id: ObjectId,
     user_id: ObjectId,
     code: String (6-digit),
     purpose: String,
     attempts: Number,
     is_used: Boolean,
     expires_at: Date (TTL 5 min),
     created_at: Date
   }
   ```

7. **audit_logs**: Log audit trail
   ```javascript
   {
     _id: ObjectId,
     merchant_id: ObjectId,
     user_id: ObjectId,
     action: String,
     resource: String,
     resource_id: ObjectId,
     details: Object,
     timestamp: Date
   }
   ```

### 4.4 Integrasi Eksternal
- **Gemini API**  
  - Untuk memahami intent dan konteks percakapan pengguna.  
- **Apache Solr**  
  - Untuk pencarian dokumen atau catatan keuangan yang relevan dengan query pengguna.

---

## 5. **Fungsi Chatbot**

### 5.1 Rule-Based Reasoning (Enhanced Implementation)
Chatbot memiliki aturan tertentu untuk menjaga konteks percakapan dengan **35+ query patterns**:

```python
# Single Period Queries
if "pendapatan bulan ini" in user_message:
    return get_current_month_income(user_id)
elif "bulan oktober" in user_message:
    return get_specific_month_data(user_id, "oktober", current_year)
elif "tahun lalu" in user_message:
    return get_last_year_summary(user_id)

# Comparison Queries
elif "bulan ini vs bulan lalu" in user_message:
    return compare_monthly_data(user_id, current_month, last_month)
elif "oktober vs agustus" in user_message:
    return compare_specific_months(user_id, "oktober", "agustus")

# Date Range Queries
elif "dari september sampai oktober" in user_message:
    return get_date_range_data(user_id, "september", "oktober")

# Context-Aware Responses
elif user_message in ["boleh", "ya", "oke"] and has_previous_context:
    return continue_previous_conversation(user_id, context)

# Financial Advice
elif "saran" in user_message:
    return generate_financial_advice(user_data)

# Out of Scope
else:
    return "Maaf, saya tidak mengerti permintaan Anda. Bisakah Anda mencoba dengan kata lain atau beri tahu saya jika Anda membutuhkan bantuan lebih lanjut?"
```

### 5.2 Knowledge Retrieval
- Sistem melakukan pencarian ke **Solr** dengan keyword dari pertanyaan user
- Hasil pencarian dikombinasikan dengan data aktual user untuk jawaban yang kontekstual
- **Context Awareness**: Sistem mengingat 5 pesan terakhir untuk conversation flow yang natural

### 5.3 Query Patterns yang Didukung (35+ patterns)

**Single Period Queries (8)**:
1. "pendapatan bulan ini" → Current month income
2. "pengeluaran tahun ini" → Current year expense
3. "saldo minggu ini" → Current week balance
4. "transaksi hari ini" → Today's transactions
5. "bagaimana pendapatan bulan oktober?" → Oktober 2025 income
6. "pengeluaran bulan januari" → Januari expense
7. "bulan lalu" → Last month summary
8. "tahun lalu" → Last year summary

**Comparison Queries (8)**:
9. "bulan ini vs bulan lalu" → Monthly comparison
10. "tahun ini vs tahun lalu" → Yearly comparison
11. "minggu ini vs minggu lalu" → Weekly comparison
12. "hari ini vs kemarin" → Daily comparison
13. "oktober vs agustus" → Specific months comparison
14. "oktober 2024 vs agustus 2023" → Month+year pairs
15. "2024 vs 2023" → Year comparison
16. "Q1 vs Q2" → Quarter comparison

**Date Range Queries (3)**:
17. "dari september sampai oktober" → Sept-Oct range
18. "dari agustus sampai saat ini" → Aug to now
19. "dari awal tahun sampai sekarang" → Year-to-date

**Context-Aware Responses (4)**:
20. User: "Bagaimana cara menghemat?" → Bot: "Berikut 5 tips..."
21. User: "boleh" → Bot understands context
22. User: "ya" → Bot continues appropriately
23. User: "oke" → Bot responds contextually

**Error Handling (2)**:
24. "bulan anu" → Helpful error with valid month list
25. "dari xyz sampai abc" → Invalid month detection

---

## 6. **Desain Antarmuka (High-Level)**

| Halaman | Komponen | Deskripsi |
|----------|-----------|-----------|
| **Login Page** | Form Login | Input email dan password, validasi user. |
| **Register Page** | Multi-Step Wizard | 4-step registration: Basic Info → Choose Type → Merchant Info/Code → Success |
| **Dashboard** | Summary Cards, Recent Transactions | Menampilkan total pemasukan, pengeluaran, saldo, dan 10 transaksi terakhir. |
| **Transaction List** | Table, Filters, Actions | List transaksi dengan filter (type, category, date range) dan CRUD actions. |
| **Input Keuangan** | Form Input | Tambah/edit pemasukan/pengeluaran dengan kategori, audit trail. |
| **Category Management** | Category Cards | Manage default & custom categories dengan toggle active/inactive. |
| **Excel Import** | Upload, Validation, Summary | Drag & drop upload, validation, error reporting, import summary. |
| **Reports** | Tabs, Charts, Export | Monthly, Yearly, Category analysis dengan export PDF/Excel. |
| **Chatbot** | Chat UI, Suggestions | Percakapan real-time dengan chatbot cerdas, suggested questions, typing indicator. |
| **Profile** | View/Edit, Change Password | User profile dengan 2FA OTP untuk password change. |
| **Merchant Management** | Merchant Cards (Super Admin) | CRUD merchants, toggle status, view merchant code. |
| **Pending Users** | User List (Admin Merchant) | Approve/reject pending users dengan email notifications. |

---

## 7. **Skenario Penggunaan Chatbot**

### Contoh Interaksi yang Diimplementasikan:

**Scenario 1: Single Period Query**
- **User:** "Tolong tampilkan pengeluaran bulan ini."  
- **Chatbot:** "Berikut total pengeluaran Anda bulan ini: Rp2.340.000 dari 12 transaksi. Kategori terbesar: Bahan Baku (Rp1.200.000)."

**Scenario 2: Comparison Query**
- **User:** "Bandingkan pendapatan bulan ini dengan bulan lalu."
- **Chatbot:** "Perbandingan pendapatan:
  - Bulan ini: Rp5.500.000
  - Bulan lalu: Rp4.800.000
  - Perubahan: +Rp700.000 (+14.6%) 📈
  
  Pendapatan Anda meningkat! Kategori yang paling berkontribusi: Penjualan."

**Scenario 3: Date Range Query**
- **User:** "Berapa total pengeluaran dari September sampai Oktober?"
- **Chatbot:** "Total pengeluaran dari September sampai Oktober 2025: Rp4.680.000 dari 24 transaksi."

**Scenario 4: Context-Aware Conversation**
- **User:** "Apa saran Anda agar saya bisa menabung lebih banyak?"  
- **Chatbot:** "Berdasarkan data Anda, berikut 5 tips penghematan:
  1. Kurangi pengeluaran Makanan sebesar 10% (hemat ~Rp200.000/bulan)
  2. Evaluasi biaya Marketing yang naik 25% bulan ini
  3. Pertimbangkan supplier alternatif untuk Bahan Baku
  4. Tetapkan budget maksimal per kategori
  5. Review pengeluaran Utilitas yang bisa dioptimalkan
  
  Ingin saya jelaskan detail salah satu tips?"
- **User:** "boleh"
- **Chatbot:** "Baik, saya jelaskan tip #1 tentang pengeluaran Makanan:
  
  Saat ini Anda menghabiskan rata-rata Rp2.000.000/bulan untuk Makanan. Dengan mengurangi 10%, Anda bisa menghemat Rp200.000/bulan atau Rp2.400.000/tahun.
  
  Cara praktis:
  - Masak lebih sering di rumah
  - Beli bahan makanan dalam jumlah besar
  - Kurangi makan di luar 1-2x per minggu
  
  Apakah Anda ingin tips lainnya?"

**Scenario 5: Out of Scope**
- **User:** "Kapan tanggal lahir saya?"  
- **Chatbot:** "Maaf, saya tidak mengerti permintaan Anda. Bisakah Anda mencoba dengan kata lain atau beri tahu saya jika Anda membutuhkan bantuan lebih lanjut?"

**Scenario 6: Invalid Month**
- **User:** "Bagaimana pendapatan bulan anu?"
- **Chatbot:** "Maaf, nama bulan tidak valid. Silakan gunakan nama bulan yang benar:
  - Januari, Februari, Maret, April, Mei, Juni
  - Juli, Agustus, September, Oktober, November, Desember
  
  Contoh: 'Bagaimana pendapatan bulan Oktober?'"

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
| 5. Pengujian & Dokumentasi | 1 minggu | Uji coba & laporan akhir  |
| 6. Enhancement | 4 hari | RBAC, Categories, Excel, 2FA OTP |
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
