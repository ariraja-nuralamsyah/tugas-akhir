# System Patterns

## Architecture Overview

### High-Level Architecture
```
┌─────────────────────────────────────────┐
│           Frontend Layer                │
│     React.js + Tailwind CSS             │
│  - LoginPage                            │
│  - DashboardPage                        │
│  - InputFinancePage                     │
│  - ChatbotPage                          │
└──────────────┬──────────────────────────┘
               │ HTTP/REST API
               │ (JSON)
┌──────────────▼──────────────────────────┐
│           Backend Layer                 │
│          Flask REST API                 │
│  ┌─────────────────────────────────┐   │
│  │  Routes Layer                   │   │
│  │  - auth_routes.py               │   │
│  │  - finance_routes.py            │   │
│  │  - chatbot_routes.py            │   │
│  └──────────┬──────────────────────┘   │
│             │                           │
│  ┌──────────▼──────────────────────┐   │
│  │  Services Layer                 │   │
│  │  - auth_service.py              │   │
│  │  - finance_service.py           │   │
│  │  - chatbot_service.py           │   │
│  └──────────┬──────────────────────┘   │
│             │                           │
│  ┌──────────▼──────────────────────┐   │
│  │  Utils Layer                    │   │
│  │  - solr_client.py               │   │
│  │  - gemini_client.py             │   │
│  │  - rules.py                     │   │
│  └─────────────────────────────────┘   │
└──────────────┬──────────────────────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼───┐  ┌──▼────┐  ┌──▼─────┐
│MongoDB│  │Gemini │  │ Solr   │
│       │  │  API  │  │        │
└───────┘  └───────┘  └────────┘
```

## Architectural Patterns

### 1. Layered Architecture
**Pattern**: Separation of concerns through distinct layers
**Implementation**:
- **Presentation Layer**: React components
- **API Layer**: Flask routes
- **Business Logic Layer**: Service modules
- **Data Access Layer**: MongoDB models
- **Integration Layer**: External API clients

**Benefits**:
- Clear separation of responsibilities
- Easy to test individual layers
- Maintainable and scalable
- Can replace layers independently

### 2. Service-Oriented Design
**Pattern**: Modular services for different domains
**Services**:
- **AuthService**: User authentication and authorization
- **FinanceService**: Transaction management and calculations
- **ChatbotService**: Conversational AI orchestration

**Benefits**:
- Single responsibility per service
- Easy to extend functionality
- Reusable across different routes
- Simplified testing

### 3. Repository Pattern (Implicit)
**Pattern**: Data access abstraction
**Implementation**:
- Models define data structure
- Services handle data operations
- Routes don't directly access database

**Benefits**:
- Database operations centralized
- Easy to switch databases if needed
- Consistent data access patterns

## Component Relationships

### Frontend Component Structure
```
App
├── AuthContext (State Management)
├── Router
│   ├── LoginPage
│   ├── DashboardPage
│   │   ├── SummaryCards
│   │   ├── FinancialChart
│   │   └── RecentTransactions
│   ├── InputFinancePage
│   │   └── TransactionForm
│   └── ChatbotPage
│       ├── ChatWindow
│       ├── MessageList
│       └── InputBox
└── PrivateRoute (Auth Guard)
```

### Backend Module Structure
```
backend/
├── app.py (Application Entry Point)
├── config.py (Configuration Management)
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
└── utils/
    ├── solr_client.py
    ├── gemini_client.py
    └── rules.py
```

## Critical Implementation Paths

### Path 1: User Authentication Flow
```
1. User submits login form (Frontend)
   ↓
2. POST /api/auth/login (auth_routes.py)
   ↓
3. auth_service.authenticate(email, password)
   - Verify user exists in MongoDB
   - Compare password hash with bcrypt
   ↓
4. Generate JWT token
   ↓
5. Return token to frontend
   ↓
6. Frontend stores token in localStorage
   ↓
7. Include token in Authorization header for subsequent requests
```

### Path 2: Transaction Recording Flow
```
1. User fills transaction form (Frontend)
   ↓
2. POST /api/finance/transactions (finance_routes.py)
   - JWT middleware validates token
   ↓
3. finance_service.create_transaction(user_id, data)
   - Validate transaction data
   - Insert into MongoDB transactions collection
   ↓
4. Return success response
   ↓
5. Frontend updates UI
   - Refresh dashboard
   - Show success message
```

### Path 3: Chatbot Query Flow
```
1. User sends message (Frontend)
   ↓
2. POST /api/chatbot/query (chatbot_routes.py)
   - JWT middleware validates token
   ↓
3. chatbot_service.process_query(user_id, message)
   ↓
4. Intent Recognition (gemini_client.py)
   - Send message to Gemini API
   - Identify user intent and context
   ↓
5. Rule-Based Decision (rules.py)
   - Check if query is finance-related
   - Determine required data
   ↓
6. Data Retrieval (Parallel)
   ├─→ MongoDB: Get user's transactions
   └─→ Solr: Search knowledge base
   ↓
7. Response Generation (gemini_client.py)
   - Combine user data + knowledge
   - Generate contextual response
   ↓
8. Return response to frontend
   ↓
9. Display in chat interface
```

### Path 4: Dashboard Data Loading Flow
```
1. User navigates to dashboard (Frontend)
   ↓
2. GET /api/finance/summary (finance_routes.py)
   - JWT middleware validates token
   ↓
3. finance_service.get_summary(user_id, period)
   - Query MongoDB for transactions
   - Calculate totals (income, expenses, balance)
   - Group by categories
   - Generate time-series data
   ↓
4. Return aggregated data
   ↓
5. Frontend renders:
   - Summary cards
   - Charts (using Chart.js or Recharts)
   - Recent transactions list
```

## Key Technical Decisions

### 1. JWT for Authentication
**Decision**: Use JWT tokens instead of session-based auth
**Rationale**:
- Stateless authentication
- Scalable across multiple servers
- Easy to implement in React
- Standard for REST APIs

### 2. MongoDB for Data Storage
**Decision**: Use MongoDB instead of SQL database
**Rationale**:
- Flexible schema for transactions
- Easy to add new fields
- Good performance for read-heavy operations
- Native JSON support matches REST API

### 3. Gemini for LLM
**Decision**: Use Google's Gemini API
**Rationale**:
- Strong Indonesian language support
- Good context understanding
- Reasonable pricing
- Easy API integration

### 4. Apache Solr for Search
**Decision**: Use Solr for knowledge retrieval
**Rationale**:
- Fast full-text search
- Relevance ranking
- Faceted search capabilities
- Scalable for large knowledge bases

### 5. Rule-Based + LLM Hybrid
**Decision**: Combine rule-based logic with LLM
**Rationale**:
- Rules ensure predictable behavior
- LLM provides natural language understanding
- Rules act as guardrails
- Cost-effective (rules handle simple cases)

## Design Patterns in Use

### 1. Factory Pattern
**Usage**: Creating different types of responses
```python
# rules.py
def create_response(intent, data):
    if intent == "summary":
        return SummaryResponse(data)
    elif intent == "advice":
        return AdviceResponse(data)
    else:
        return DefaultResponse()
```

### 2. Strategy Pattern
**Usage**: Different chatbot response strategies
```python
# chatbot_service.py
class ResponseStrategy:
    def generate(self, context): pass

class DataDrivenStrategy(ResponseStrategy):
    def generate(self, context):
        # Use user data

class KnowledgeBasedStrategy(ResponseStrategy):
    def generate(self, context):
        # Use Solr knowledge
```

### 3. Middleware Pattern
**Usage**: JWT authentication
```python
# Flask middleware
@app.before_request
def verify_jwt():
    if request.endpoint not in ['login', 'register']:
        token = request.headers.get('Authorization')
        verify_token(token)
```

### 4. Singleton Pattern
**Usage**: Database and API client connections
```python
# solr_client.py
class SolrClient:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.connection = create_connection()
        return cls._instance
```

## Error Handling Strategy

### Frontend
- Try-catch blocks for API calls
- User-friendly error messages
- Fallback UI states
- Retry mechanisms for failed requests

### Backend
- Centralized error handler
- Structured error responses
- Logging for debugging
- Graceful degradation

### Chatbot Specific
- Fallback to default response if LLM fails
- Timeout handling (3 second limit)
- Out-of-scope detection
- Error recovery without exposing internals

## Security Patterns

### 1. Authentication
- Password hashing with bcrypt (salt rounds: 12)
- JWT with expiration (24 hours)
- Secure token storage (httpOnly cookies or localStorage)

### 2. Authorization
- User ID from JWT token
- Data isolation per user
- No cross-user data access

### 3. Input Validation
- Sanitize all user inputs
- Validate data types and ranges
- Prevent SQL/NoSQL injection
- XSS protection

### 4. API Security
- CORS configuration
- Rate limiting
- HTTPS only in production
- API key protection for external services
