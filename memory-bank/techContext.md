# Technical Context

## Technology Stack

### Frontend
- **Framework**: React.js 18+
- **UI Library**: Tailwind CSS 3+
- **State Management**: Context API (or Redux Toolkit if needed)
- **HTTP Client**: Axios or Fetch API
- **Routing**: React Router v6
- **Charts**: Chart.js or Recharts
- **Build Tool**: Vite or Create React App

### Backend
- **Framework**: Flask 3.0+
- **Language**: Python 3.10+
- **Authentication**: Flask-JWT-Extended
- **Password Hashing**: bcrypt
- **CORS**: Flask-CORS
- **Environment Variables**: python-dotenv

### Database
- **Primary Database**: MongoDB 6.0+
- **ODM**: PyMongo
- **Collections**:
  - `users`: User accounts
  - `transactions`: Financial transactions
  - `knowledge_base`: Financial knowledge for Solr

### External Services
- **LLM**: Google Gemini API
  - Model: gemini-pro or gemini-1.5-flash
  - SDK: google-generativeai
- **Search Engine**: Apache Solr 9.0+
  - Full-text search
  - Knowledge retrieval

### Development Tools
- **Version Control**: Git
- **Package Managers**: 
  - Frontend: npm or yarn
  - Backend: pip
- **Code Editor**: VS Code (recommended)
- **API Testing**: Postman or Thunder Client

## Development Setup

### Prerequisites
```bash
# Required installations
- Node.js 18+ and npm
- Python 3.10+
- MongoDB 6.0+
- Apache Solr 9.0+
- Git
```

### Environment Variables

#### Backend (.env)
```env
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017/
MONGODB_DB_NAME=umkm_finance

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ACCESS_TOKEN_EXPIRES=86400  # 24 hours in seconds

# Gemini API Configuration
GEMINI_API_KEY=your-gemini-api-key

# Solr Configuration
SOLR_URL=http://localhost:8983/solr
SOLR_CORE=financial_knowledge

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

#### Frontend (.env)
```env
VITE_API_BASE_URL=http://localhost:5000/api
VITE_APP_NAME=UMKM Financial Companion
```

### Project Structure

#### Backend Structure
```
backend/
├── app.py                      # Application entry point
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── .gitignore
│
├── routes/                     # API endpoints
│   ├── __init__.py
│   ├── auth_routes.py         # /api/auth/*
│   ├── finance_routes.py      # /api/finance/*
│   └── chatbot_routes.py      # /api/chatbot/*
│
├── services/                   # Business logic
│   ├── __init__.py
│   ├── auth_service.py        # Authentication logic
│   ├── finance_service.py     # Financial calculations
│   └── chatbot_service.py     # Chatbot orchestration
│
├── models/                     # Data models
│   ├── __init__.py
│   ├── user_model.py          # User schema
│   └── transaction_model.py   # Transaction schema
│
├── utils/                      # Utilities
│   ├── __init__.py
│   ├── db.py                  # MongoDB connection
│   ├── jwt_utils.py           # JWT helpers
│   ├── solr_client.py         # Solr integration
│   ├── gemini_client.py       # Gemini API client
│   └── rules.py               # Rule-based logic
│
└── tests/                      # Unit tests
    ├── __init__.py
    ├── test_auth.py
    ├── test_finance.py
    └── test_chatbot.py
```

#### Frontend Structure
```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── main.jsx               # Entry point
│   ├── App.jsx                # Root component
│   │
│   ├── components/            # Reusable components
│   │   ├── common/
│   │   │   ├── Button.jsx
│   │   │   ├── Input.jsx
│   │   │   ├── Card.jsx
│   │   │   └── Loading.jsx
│   │   ├── dashboard/
│   │   │   ├── SummaryCard.jsx
│   │   │   ├── FinancialChart.jsx
│   │   │   └── TransactionList.jsx
│   │   └── chatbot/
│   │       ├── ChatWindow.jsx
│   │       ├── Message.jsx
│   │       └── InputBox.jsx
│   │
│   ├── pages/                 # Page components
│   │   ├── LoginPage.jsx
│   │   ├── RegisterPage.jsx
│   │   ├── DashboardPage.jsx
│   │   ├── InputFinancePage.jsx
│   │   └── ChatbotPage.jsx
│   │
│   ├── context/               # State management
│   │   └── AuthContext.jsx
│   │
│   ├── services/              # API calls
│   │   ├── api.js            # Axios instance
│   │   ├── authService.js
│   │   ├── financeService.js
│   │   └── chatbotService.js
│   │
│   ├── utils/                 # Helper functions
│   │   ├── formatters.js     # Date, currency formatters
│   │   └── validators.js     # Form validation
│   │
│   └── styles/                # Global styles
│       └── index.css
│
├── package.json
├── vite.config.js
├── tailwind.config.js
├── .env
└── .gitignore
```

## Dependencies

### Backend Dependencies (requirements.txt)
```txt
Flask==3.0.0
Flask-CORS==4.0.0
Flask-JWT-Extended==4.5.3
pymongo==4.6.0
bcrypt==4.1.1
python-dotenv==1.0.0
google-generativeai==0.3.1
pysolr==3.9.0
requests==2.31.0
```

### Frontend Dependencies (package.json)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.2",
    "chart.js": "^4.4.0",
    "react-chartjs-2": "^5.2.0",
    "date-fns": "^2.30.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "tailwindcss": "^3.3.5",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32",
    "vite": "^5.0.0"
  }
}
```

## API Endpoints

### Authentication Endpoints
```
POST   /api/auth/register      # Register new user
POST   /api/auth/login         # Login user
POST   /api/auth/logout        # Logout user
GET    /api/auth/me            # Get current user info
```

### Finance Endpoints
```
GET    /api/finance/transactions           # Get all transactions
POST   /api/finance/transactions           # Create transaction
GET    /api/finance/transactions/:id       # Get single transaction
PUT    /api/finance/transactions/:id       # Update transaction
DELETE /api/finance/transactions/:id       # Delete transaction
GET    /api/finance/summary                # Get financial summary
GET    /api/finance/summary/:period        # Get summary by period (month/year)
```

### Chatbot Endpoints
```
POST   /api/chatbot/query      # Send message to chatbot
GET    /api/chatbot/history    # Get chat history
```

## Database Schema

### Users Collection
```javascript
{
  _id: ObjectId,
  email: String (unique, required),
  password: String (hashed, required),
  name: String (required),
  created_at: Date,
  updated_at: Date
}
```

### Transactions Collection
```javascript
{
  _id: ObjectId,
  user_id: ObjectId (ref: users, required),
  type: String (enum: ['income', 'expense'], required),
  amount: Number (required, positive),
  category: String (required),
  date: Date (required),
  description: String (optional),
  created_at: Date,
  updated_at: Date
}
```

### Knowledge Base Collection (for Solr)
```javascript
{
  _id: ObjectId,
  title: String,
  content: String,
  tags: Array<String>,
  category: String,
  created_at: Date
}
```

## Solr Configuration

### Core Schema
```xml
<field name="id" type="string" indexed="true" stored="true" required="true"/>
<field name="title" type="text_general" indexed="true" stored="true"/>
<field name="content" type="text_general" indexed="true" stored="true"/>
<field name="tags" type="string" indexed="true" stored="true" multiValued="true"/>
<field name="category" type="string" indexed="true" stored="true"/>
<field name="created_at" type="pdate" indexed="true" stored="true"/>
```

## Gemini Integration

### Prompt Template
```python
SYSTEM_PROMPT = """
Anda adalah asisten keuangan cerdas untuk UMKM di Indonesia.
Tugas Anda:
1. Membantu pengguna memahami kondisi keuangan mereka
2. Memberikan saran finansial berdasarkan data transaksi mereka
3. Menjawab pertanyaan terkait keuangan dengan jelas dan akurat

Aturan:
- Gunakan bahasa Indonesia yang sopan dan mudah dipahami
- Hanya jawab pertanyaan terkait keuangan pengguna
- Jika pertanyaan di luar domain, katakan: "Maaf, saya tidak mengerti permintaan Anda. Bisakah Anda mencoba dengan kata lain atau beri tahu saya jika Anda membutuhkan bantuan lebih lanjut?"
- Berikan jawaban berdasarkan data aktual pengguna
- Sertakan angka dan contoh konkret dalam jawaban Anda
"""

USER_CONTEXT = """
Data Keuangan Pengguna:
- Total Pemasukan: Rp {total_income}
- Total Pengeluaran: Rp {total_expense}
- Saldo: Rp {balance}
- Kategori Pengeluaran Terbesar: {top_category}

Pertanyaan Pengguna: {user_query}
"""
```

## Technical Constraints

### Performance Requirements
- API response time: < 1 second (excluding LLM calls)
- Chatbot response time: < 3 seconds
- Dashboard load time: < 2 seconds
- Support 100+ concurrent users

### Security Requirements
- HTTPS in production
- Password minimum 8 characters
- JWT token expiration: 24 hours
- Rate limiting: 100 requests/minute per user
- Input sanitization on all endpoints
- CORS restricted to frontend domain

### Browser Support
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Development Workflow

### Local Development
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py

# Frontend
cd frontend
npm install
npm run dev

# MongoDB
mongod --dbpath /path/to/data

# Solr
bin/solr start
bin/solr create -c financial_knowledge
```

### Testing
```bash
# Backend tests
pytest tests/

# Frontend tests
npm test
```

### Deployment Considerations
- Use environment-specific .env files
- Set up MongoDB Atlas for production
- Deploy Solr on dedicated server
- Use Gunicorn for Flask in production
- Build React app for production: `npm run build`
- Set up reverse proxy (Nginx)
- Configure SSL certificates
- Set up monitoring and logging
