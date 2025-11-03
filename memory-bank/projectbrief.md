# Project Brief

## Project Name
Aplikasi Cerdas Pendamping Keuangan UMKM (Smart Financial Companion for SMEs)

## Core Purpose
Build an intelligent web application that helps UMKM (Micro, Small, and Medium Enterprises) manage their finances effectively by combining Large Language Model (LLM) capabilities with rule-based knowledge retrieval.

## Primary Goals
1. Help UMKM record and monitor financial transactions (income and expenses)
2. Provide financial insights and advice based on user's financial data
3. Deliver an intelligent chatbot that answers finance-related questions with relevant, contextual, and secure responses

## Key Problems Solved
- **Limited Financial Knowledge**: Many UMKM owners lack financial management expertise
- **Time Constraints**: Business owners don't have time to analyze financial reports
- **Lack of Accessible Tools**: Need simple, intelligent tools for financial management

## Target Users
UMKM (Micro, Small, and Medium Enterprise) owners in Indonesia who need help managing their business finances.

## Success Criteria
- Users can easily record income and expenses
- Dashboard provides clear financial overview
- Chatbot accurately answers finance-related questions using user's data
- System maintains data security and privacy
- Response time < 3 seconds for chatbot queries

## Project Scope

### In Scope
- Web-based application (not mobile)
- User authentication (email/password)
- Financial transaction management (income/expenses)
- Dashboard with financial summaries and charts
- Intelligent chatbot using Gemini LLM and Apache Solr
- Rule-based reasoning for contextual responses

### Out of Scope
- Mobile applications
- Direct financial transactions (e.g., money transfers)
- Questions outside financial domain
- Multi-language support (Indonesian only)
- Integration with banking APIs

## Timeline
**Total Estimated Duration**: 8 weeks (2 months)

1. Analysis & Design: 1 week
2. Backend Development (Flask + MongoDB): 2 weeks
3. Frontend Development (React): 2 weeks
4. LLM & Solr Integration: 2 weeks
5. Testing & Documentation: 1 week

## Technical Constraints
- Must use Flask for backend
- Must use React.js for frontend
- Must integrate Gemini API for LLM
- Must use Apache Solr for knowledge retrieval
- Must use MongoDB for database
- Must implement JWT authentication
- Password hashing with bcrypt
