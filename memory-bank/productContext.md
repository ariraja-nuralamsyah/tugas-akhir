# Product Context

## Why This Project Exists

### The Problem
Many UMKM (Micro, Small, and Medium Enterprise) owners in Indonesia struggle with financial management due to:
- **Limited Financial Literacy**: Lack of knowledge about proper bookkeeping and financial analysis
- **Time Constraints**: Too busy running their business to analyze financial reports
- **Complex Tools**: Existing financial tools are often too complicated or expensive
- **No Guidance**: No accessible way to get financial advice tailored to their business

### The Solution
An intelligent financial companion that:
- Simplifies financial recording and tracking
- Provides automated insights from financial data
- Offers conversational AI assistance for financial questions
- Delivers personalized financial advice based on actual business data

## How It Should Work

### User Experience Flow

#### 1. Authentication
- Simple email/password login
- Secure session management with JWT
- User data isolation and privacy

#### 2. Dashboard Experience
- **At a Glance**: Users see their financial health immediately
- **Visual Insights**: Charts and graphs show income vs expenses
- **Key Metrics**: Total income, total expenses, current balance
- **Time-Based Views**: Monthly, quarterly summaries

#### 3. Transaction Management
- **Easy Input**: Simple form to record income or expenses
- **Categorization**: Predefined categories (e.g., Sales, Supplies, Marketing)
- **Details**: Date, amount, category, description
- **Quick Access**: View transaction history

#### 4. Intelligent Chatbot
- **Natural Conversation**: Users ask questions in Indonesian
- **Context-Aware**: Understands user's financial context
- **Data-Driven Answers**: Responses based on actual user data
- **Helpful Advice**: Provides actionable financial recommendations
- **Boundary Awareness**: Politely declines non-financial questions

## Core User Journeys

### Journey 1: New User Setup
1. User registers with email and password
2. User logs in and sees empty dashboard
3. User adds first transaction (income or expense)
4. Dashboard updates with initial data
5. User can start asking chatbot questions

### Journey 2: Daily Financial Recording
1. User logs in
2. User navigates to input form
3. User records today's transactions
4. User checks dashboard for updated summary
5. User logs out

### Journey 3: Getting Financial Insights
1. User opens chatbot
2. User asks: "Berapa total pengeluaran bulan ini?" (What's my total expense this month?)
3. Chatbot retrieves data from MongoDB
4. Chatbot responds with accurate summary
5. User asks follow-up: "Apa saran untuk menghemat?" (Any advice to save money?)
6. Chatbot analyzes spending patterns
7. Chatbot provides personalized recommendations

### Journey 4: Understanding Financial Health
1. User views dashboard
2. User sees concerning expense trend
3. User asks chatbot: "Mengapa pengeluaran saya naik?" (Why are my expenses increasing?)
4. Chatbot analyzes transaction history
5. Chatbot identifies categories with increased spending
6. Chatbot suggests specific actions to control expenses

## Key Features Explained

### Dashboard
**Purpose**: Provide immediate financial overview
**Components**:
- Summary cards (total income, expenses, balance)
- Line/bar charts showing trends
- Recent transactions list
- Quick action buttons

### Transaction Input
**Purpose**: Make recording finances effortless
**Components**:
- Type selector (Income/Expense)
- Amount input (Rupiah)
- Category dropdown
- Date picker
- Description field
- Submit button

### Intelligent Chatbot
**Purpose**: Provide conversational financial assistance
**Capabilities**:
- Answer questions about user's financial data
- Provide financial summaries on demand
- Offer personalized financial advice
- Explain financial trends
- Suggest cost-saving opportunities

**Intelligence Layers**:
1. **Intent Recognition**: Gemini LLM understands what user wants
2. **Data Retrieval**: MongoDB provides user's actual financial data
3. **Knowledge Search**: Solr finds relevant financial knowledge
4. **Rule-Based Logic**: Python rules ensure appropriate responses
5. **Response Generation**: Combines all sources for contextual answer

## Design Principles

### Simplicity First
- Clean, uncluttered interface
- Minimal clicks to accomplish tasks
- Clear visual hierarchy
- Intuitive navigation

### Data Privacy
- User data is isolated and secure
- No sharing of financial information
- Encrypted passwords
- Secure API endpoints

### Contextual Intelligence
- Chatbot stays within financial domain
- Responses based on user's actual data
- Personalized advice, not generic tips
- Graceful handling of out-of-scope questions

### Responsive Feedback
- Fast response times (< 3 seconds)
- Loading indicators for async operations
- Clear error messages
- Success confirmations

## Success Metrics

### User Engagement
- Daily active users
- Average transactions recorded per user
- Chatbot interaction frequency
- Session duration

### System Performance
- Chatbot response time < 3 seconds
- API response time < 1 second
- Zero data breaches
- 99% uptime

### User Satisfaction
- Ease of recording transactions
- Usefulness of chatbot responses
- Clarity of dashboard insights
- Overall satisfaction with financial management

---

## Implementation Status (Updated: January 3, 2025)

### ✅ IMPLEMENTED FEATURES (Backend Complete)

#### Authentication System ✅
- ✅ User registration with email/password
- ✅ Secure login with JWT tokens (24h expiration)
- ✅ Password hashing with bcrypt (12 rounds)
- ✅ User profile management
- ✅ Password change functionality
- ✅ User data isolation
- ✅ Email validation
- ✅ Password strength validation

#### Transaction Management ✅
- ✅ Record income transactions
- ✅ Record expense transactions
- ✅ Fixed categories (Income: 3, Expense: 6)
- ✅ Complete CRUD operations
- ✅ Advanced filtering (type, category, date range)
- ✅ Transaction validation
- ✅ Date/time tracking
- ✅ Optional descriptions

#### Financial Dashboard Data ✅
- ✅ Total income calculation
- ✅ Total expense calculation
- ✅ Current balance
- ✅ Income by category breakdown
- ✅ Expense by category breakdown
- ✅ Transaction count
- ✅ Period-based summaries (daily/weekly/monthly/yearly)
- ✅ Trends analysis over multiple periods
- ✅ Overall statistics (averages, largest, most frequent)

#### Intelligent Chatbot ✅
- ✅ Natural language understanding (Gemini AI)
- ✅ Context-aware responses
- ✅ Financial data integration
- ✅ Knowledge base search (Solr)
- ✅ Chat history management
- ✅ Suggested questions based on user data
- ✅ Bahasa Indonesia support
- ✅ Personalized financial advice
- ✅ Error handling & fallbacks

#### Technical Infrastructure ✅
- ✅ RESTful API (21 endpoints)
- ✅ MongoDB database with indexes
- ✅ JWT authentication
- ✅ CORS configuration
- ✅ Error handling in Bahasa Indonesia
- ✅ API documentation
- ✅ Dummy data generator for testing

### 🔜 TO BE IMPLEMENTED (Frontend)

#### User Interface
- [ ] Login page
- [ ] Registration page
- [ ] Dashboard page with charts
- [ ] Transaction input form
- [ ] Transaction list with filters
- [ ] Chatbot interface
- [ ] Navigation menu
- [ ] Responsive design

#### Visual Components
- [ ] Summary cards (income, expense, balance)
- [ ] Financial charts (trends visualization)
- [ ] Transaction list component
- [ ] Chat window
- [ ] Message components
- [ ] Loading indicators
- [ ] Error messages
- [ ] Success notifications

#### User Experience
- [ ] Form validation (client-side)
- [ ] Loading states
- [ ] Error handling
- [ ] Success feedback
- [ ] Responsive design
- [ ] Accessibility features
- [ ] Performance optimization

### Backend API Endpoints (All Working)

**Authentication (6 endpoints)**:
- POST /api/auth/register
- POST /api/auth/login
- POST /api/auth/logout
- GET /api/auth/profile
- PUT /api/auth/profile
- PUT /api/auth/password

**Finance Management (10 endpoints)**:
- POST /api/finance/transactions
- GET /api/finance/transactions
- GET /api/finance/transactions/:id
- PUT /api/finance/transactions/:id
- DELETE /api/finance/transactions/:id
- GET /api/finance/summary
- GET /api/finance/summary/:period
- GET /api/finance/trends
- GET /api/finance/statistics
- GET /api/finance/categories

**Chatbot (5 endpoints)**:
- POST /api/chatbot/message
- GET /api/chatbot/history
- DELETE /api/chatbot/history
- GET /api/chatbot/suggestions
- GET /api/chatbot/health

**Total**: 21 API endpoints - All tested and working ✅
