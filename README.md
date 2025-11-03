# UMKM Financial Companion

Aplikasi Cerdas Pendamping Keuangan UMKM dengan Large Language Model (LLM) dan Rule-Based Knowledge Retrieval.

## 📋 Deskripsi

Aplikasi web yang membantu pelaku UMKM mengelola keuangan dengan fitur:
- 📊 Dashboard keuangan interaktif
- 💰 Pencatatan pemasukan dan pengeluaran
- 🤖 Chatbot cerdas dengan AI (Gemini)
- 📈 Analisis dan saran keuangan otomatis

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 3.0
- **Database**: MongoDB
- **Search Engine**: Apache Solr
- **AI/LLM**: Google Gemini API
- **Authentication**: JWT

### Frontend
- **Framework**: React 18 + Vite
- **Styling**: Tailwind CSS
- **Charts**: Chart.js
- **HTTP Client**: Axios

## 📦 Prerequisites

Pastikan sudah terinstall:
- ✅ Python 3.10+
- ✅ Node.js 18+
- ✅ MongoDB
- ✅ Apache Solr 9.0+
- ✅ Git

## 🚀 Setup & Installation

### 1. Clone Repository

```bash
git clone <repository-url>
cd "Tugas Akhir"
```

### 2. Backend Setup

```bash
# Masuk ke folder backend
cd backend

# Buat virtual environment
python -m venv venv

# Aktifkan virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# File .env sudah dibuat, pastikan isinya benar
# Edit jika perlu: backend/.env
```

### 3. Frontend Setup

```bash
# Masuk ke folder frontend (dari root)
cd frontend

# Install dependencies (sudah dilakukan saat create vite)
npm install

# Install additional dependencies
npm install react-router-dom axios tailwindcss postcss autoprefixer
npm install chart.js react-chartjs-2 date-fns

# Setup Tailwind CSS
npx tailwindcss init -p
```

### 4. Database Setup

#### MongoDB
```bash
# Pastikan MongoDB service running
# Windows: Check di Services
# Linux: sudo systemctl status mongod

# Atau gunakan MongoDB Atlas (cloud)
# Update MONGODB_URI di backend/.env
```

#### Apache Solr
```bash
# Start Solr
cd <solr-installation-folder>
bin\solr.cmd start

# Verify Solr running
# Browser: http://localhost:8984/solr

# Core sudah dibuat: financial_knowledge
```

## ▶️ Running the Application

### Start Backend

```bash
cd backend
venv\Scripts\activate  # Aktifkan virtual environment
python app.py
```

Backend akan berjalan di: **http://localhost:5000**

### Start Frontend

```bash
cd frontend
npm run dev
```

Frontend akan berjalan di: **http://localhost:5173**

## 🧪 Testing Connections

Setelah backend running, test endpoints berikut:

1. **Health Check**
   ```
   GET http://localhost:5000/api/health
   ```

2. **MongoDB Connection**
   ```
   GET http://localhost:5000/api/test/mongodb
   ```

3. **Solr Connection**
   ```
   GET http://localhost:5000/api/test/solr
   ```

4. **Gemini API**
   ```
   GET http://localhost:5000/api/test/gemini
   ```

## 📁 Project Structure

```
Tugas Akhir/
├── backend/
│   ├── app.py              # Main application
│   ├── config.py           # Configuration
│   ├── requirements.txt    # Python dependencies
│   ├── .env               # Environment variables
│   ├── routes/            # API endpoints
│   ├── services/          # Business logic
│   ├── models/            # Data models
│   └── utils/             # Helper functions
│       ├── db.py          # MongoDB client
│       ├── solr_client.py # Solr client
│       └── gemini_client.py # Gemini API client
│
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   └── utils/         # Helper functions
│   ├── package.json
│   └── .env              # Environment variables
│
├── memory-bank/           # Project documentation
│   ├── projectbrief.md
│   ├── productContext.md
│   ├── systemPatterns.md
│   ├── techContext.md
│   ├── activeContext.md
│   └── progress.md
│
└── README.md
```

## 🔑 Environment Variables

### Backend (.env)
```env
GEMINI_API_KEY=your-api-key-here
MONGODB_URI=mongodb://localhost:27017/
SOLR_URL=http://localhost:8984/solr
SOLR_CORE=financial_knowledge
```

### Frontend (.env)
```env
VITE_API_BASE_URL=http://localhost:5000/api
```

## 📚 API Documentation

### Authentication
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Finance
- `GET /api/finance/transactions` - Get all transactions
- `POST /api/finance/transactions` - Create transaction
- `GET /api/finance/summary` - Get financial summary

### Chatbot
- `POST /api/chatbot/query` - Send message to chatbot

## 🐛 Troubleshooting

### Backend tidak bisa start
- Pastikan virtual environment aktif
- Pastikan semua dependencies terinstall
- Check .env file sudah benar

### MongoDB connection failed
- Pastikan MongoDB service running
- Check MONGODB_URI di .env

### Solr connection failed
- Pastikan Solr running di port 8984
- Pastikan core 'financial_knowledge' sudah dibuat

### Gemini API error
- Pastikan API key valid
- Check quota/limit API

## 👨‍💻 Development

### Backend Development
```bash
cd backend
venv\Scripts\activate
python app.py
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Install New Dependencies

Backend:
```bash
pip install <package-name>
pip freeze > requirements.txt
```

Frontend:
```bash
npm install <package-name>
```

## 📝 Next Steps

1. ✅ Setup project structure
2. ⏳ Implement authentication system
3. ⏳ Build finance management features
4. ⏳ Develop chatbot functionality
5. ⏳ Create frontend UI
6. ⏳ Integration testing
7. ⏳ Deployment

## 📄 License

This project is for academic purposes (Tugas Akhir).

## 👤 Author

[Your Name]
[Your University]
[Year]

---

**Note**: Untuk dokumentasi lengkap, lihat folder `memory-bank/`
