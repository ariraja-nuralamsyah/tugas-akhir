# Active Context

## Current Status
**Project Phase**: Initial Setup - Memory Bank Initialization
**Last Updated**: January 3, 2025

## What We're Working On
Initializing the Memory Bank system for the UMKM Financial Companion application. This is the foundation that will guide all future development work.

## Recent Changes
1. Created comprehensive Memory Bank structure with core files:
   - `projectbrief.md`: Foundation document defining project scope and goals
   - `productContext.md`: User experience and product vision
   - `systemPatterns.md`: Architecture and technical patterns
   - `techContext.md`: Technology stack and development setup
   - `activeContext.md`: This file - tracking current work
   - `progress.md`: Next to be created - tracking what's done and what's left

## Next Immediate Steps
1. Complete Memory Bank initialization by creating `progress.md`
2. Review all Memory Bank files to ensure completeness
3. Begin project setup:
   - Set up backend directory structure
   - Set up frontend directory structure
   - Initialize Git repository
   - Create initial configuration files

## Current Focus Areas

### 1. Project Foundation
- Memory Bank is being established as the single source of truth
- All documentation is centralized and structured
- Clear separation between different aspects of the project

### 2. Understanding Requirements
From the PRD, we understand:
- Target users: UMKM owners in Indonesia
- Core features: Login, Dashboard, Transaction Input, Intelligent Chatbot
- Technology constraints: Flask, React, MongoDB, Gemini, Solr
- Timeline: 8 weeks total development time

### 3. Architecture Clarity
- Layered architecture with clear separation
- Service-oriented design for modularity
- Hybrid approach: Rule-based + LLM for chatbot intelligence
- RESTful API design between frontend and backend

## Active Decisions & Considerations

### Technology Choices
- **Vite vs CRA**: Leaning toward Vite for faster development experience
- **State Management**: Start with Context API, upgrade to Redux only if needed
- **Charts Library**: Chart.js preferred for simplicity and good documentation
- **MongoDB Driver**: PyMongo for direct control, no heavy ORM needed

### Development Approach
- **Backend First**: Build and test API endpoints before frontend
- **Incremental Development**: One feature at a time, fully tested
- **Security First**: Implement authentication and authorization from the start
- **Documentation**: Keep Memory Bank updated as we learn and build

### Key Patterns to Follow
1. **Always read Memory Bank files at start of each session**
2. **Update activeContext.md when making significant progress**
3. **Document learnings and insights as they emerge**
4. **Keep progress.md current with completed and pending tasks**

## Important Learnings & Insights

### Project Insights
- This is a thesis/final project (Tugas Akhir) - academic rigor expected
- Indonesian language support is critical for chatbot
- UMKM context means simple, practical, cost-effective solutions
- Data privacy is paramount - users' financial data must be protected

### Technical Insights
- Gemini API has good Indonesian language support
- Solr provides powerful search but needs proper indexing strategy
- Rule-based logic acts as guardrails for LLM responses
- JWT tokens provide stateless auth suitable for REST APIs

### Development Insights
- Memory Bank system ensures continuity across sessions
- Clear documentation prevents confusion and rework
- Modular architecture makes testing and maintenance easier
- Starting with solid foundation saves time later

## Context for Chatbot Development
The chatbot is the most complex feature, requiring:
1. **Intent Recognition**: Understanding what user wants (Gemini)
2. **Data Retrieval**: Getting relevant user financial data (MongoDB)
3. **Knowledge Search**: Finding general financial knowledge (Solr)
4. **Rule-Based Logic**: Ensuring appropriate responses (Python rules)
5. **Response Generation**: Combining all sources (Gemini + rules)

The chatbot must:
- Stay within financial domain
- Use user's actual data
- Provide actionable advice
- Respond in < 3 seconds
- Handle out-of-scope questions gracefully

## Files to Watch
As development progresses, these will be critical:
- `backend/utils/rules.py`: Rule-based logic for chatbot
- `backend/services/chatbot_service.py`: Chatbot orchestration
- `backend/utils/gemini_client.py`: LLM integration
- `frontend/pages/ChatbotPage.jsx`: Chat interface
- `backend/config.py`: Environment configuration

## Questions to Resolve
1. Should we implement user registration or start with pre-seeded users?
2. What categories should we predefine for transactions?
3. How much financial knowledge should we seed into Solr initially?
4. Should chat history be persisted in MongoDB or kept in memory?
5. What specific financial advice rules should we implement?

## Dependencies & Blockers
**Current Blockers**: None - Memory Bank initialization in progress

**Future Dependencies**:
- Gemini API key (need to obtain)
- MongoDB installation and setup
- Solr installation and configuration
- Decision on hosting/deployment strategy

## Communication Notes
- This is a solo development project (Tugas Akhir)
- Documentation must be thorough for academic review
- Code should be well-commented for thesis documentation
- Regular progress tracking is essential

## Memory Bank Usage Pattern
1. **Start of Session**: Read ALL Memory Bank files
2. **During Work**: Update activeContext.md with progress and insights
3. **After Significant Changes**: Update relevant Memory Bank files
4. **End of Session**: Ensure activeContext.md reflects current state
5. **When Requested**: Full Memory Bank review and update
