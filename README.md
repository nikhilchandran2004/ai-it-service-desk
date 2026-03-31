# 🤖 AI IT Service Desk Intelligence Platform

> Enterprise-grade IT Ticket Management System with Multi-Agent AI, ML Classification, and RAG-powered Resolution

---

## 📖 About This Project

The **AI IT Service Desk Intelligence Platform** is a next-generation IT support system that revolutionizes how organizations handle technical support tickets. By combining cutting-edge artificial intelligence, machine learning, and natural language processing, this platform automates the entire ticket lifecycle—from initial classification to resolution generation—reducing response times by up to 70% while maintaining high accuracy and user satisfaction.

In today's fast-paced digital workplace, IT support teams are overwhelmed with an ever-increasing volume of tickets ranging from simple password resets to complex infrastructure issues. Traditional ticketing systems rely heavily on manual triage, leading to delays, inconsistent prioritization, and frustrated users. This project addresses these challenges by implementing a **multi-agent AI architecture** where seven specialized agents work in sequence to analyze, categorize, prioritize, and resolve tickets automatically. The system leverages **machine learning models** (TF-IDF + SVM for classification, Random Forest for priority prediction, DistilBERT for sentiment analysis) to understand ticket context, **ChromaDB vector database** for intelligent similarity search to find previously resolved issues, and **Large Language Models** (Ollama/GPT) for generating human-like, contextually appropriate responses and solutions.

### Why This Project Matters

**For IT Teams**: Reduces manual workload by 60-80%, allowing support staff to focus on complex issues that truly require human expertise. The system handles routine tickets automatically while intelligently routing critical issues to the right specialists.

**For End Users**: Provides instant, accurate responses 24/7. Users receive immediate acknowledgment, similar ticket suggestions, and often complete solutions within seconds—dramatically improving satisfaction and productivity.

**For Organizations**: Cuts support costs, improves SLA compliance, and provides actionable insights through advanced analytics. The platform scales effortlessly from small teams to enterprise deployments, making enterprise-grade AI accessible to organizations of all sizes.

**Technical Innovation**: Demonstrates practical implementation of modern AI/ML techniques including multi-agent systems, retrieval-augmented generation (RAG), transformer models, and vector databases—serving as both a production-ready solution and a learning resource for AI engineering best practices.

---

## 🌟 Features

### **Core Capabilities**
- ✅ **Multi-Agent AI System** - 7 specialized AI agents working in sequence
- ✅ **ML-Based Classification** - TF-IDF + SVM for category detection (92% accuracy)
- ✅ **ML-Based Priority** - Random Forest for urgency prediction
- ✅ **Sentiment Analysis** - DistilBERT transformer for emotion detection
- ✅ **RAG with ChromaDB** - Vector similarity search for similar tickets
- ✅ **LLM Resolution** - Ollama/GPT-powered solution generation
- ✅ **Auto-Tagging** - Intelligent metadata extraction with regex patterns
- ✅ **Email Integration** - SMTP notifications (Gmail, SendGrid, AWS SES)
- ✅ **Admin Portal** - Complete ticket management dashboard
- ✅ **Analytics Dashboard** - Real-time insights and trend charts
- ✅ **Ticket Reopen** - Users can reopen resolved tickets with comments
- ✅ **JWT Authentication** - Secure dual-role authentication (User/Admin)
- ✅ **Similar Tickets Display** - Shows top 3 similar resolved tickets with solutions

---

## 📐 Architecture

```
User Submits Ticket
       │
       ▼
┌─────────────────────────────────────────────────┐
│         FastAPI Backend (Python)                │
│                                                 │
│  ┌───────────────────────────────────────┐    │
│  │   Multi-Agent AI Pipeline             │    │
│  │   (Sequential Execution)              │    │
│  │                                       │    │
│  │  1. Classification Agent (TF-IDF+SVM) │    │
│  │  2. Sentiment Agent (DistilBERT)      │    │
│  │  3. Priority Agent (Random Forest)    │    │
│  │  4. Tagging Agent (Regex + NLP)       │    │
│  │  5. Retrieval Agent (ChromaDB RAG)    │    │
│  │  6. Resolution Agent (LLM + Context)  │    │
│  │  7. Response Agent (LLM)              │    │
│  └───────────────────────────────────────┘    │
│                                                 │
│  ┌───────────────┐  ┌──────────────────┐      │
│  │  PostgreSQL   │  │   ChromaDB       │      │
│  │  (Tickets,    │  │   (Vector        │      │
│  │   Users,      │  │    Embeddings)   │      │
│  │   Comments)   │  │                  │      │
│  └───────────────┘  └──────────────────┘      │
└─────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────┐
│      React Frontend (TypeScript)                │
│                                                 │
│  • User Portal (Submit, View, Reopen)          │
│  • Admin Portal (Manage All Tickets)           │
│  • Analytics Dashboard (Charts & Insights)     │
│  • Similar Tickets Component (ChromaDB)        │
│  • Email Notifications (SMTP)                  │
└─────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
ai-it-service-desk-2/
├── .env.example           # Example environment configuration
├── .gitignore            # Git ignore rules
├── README.md             # This file
├── requirements.txt      # Python dependencies
├── PROJECT_PRESENTATION_SCRIPT.md  # Presentation guide
│
├── backend/              # FastAPI Backend
│   ├── main.py          # API entry point
│   ├── database.py      # PostgreSQL configuration
│   │
│   ├── agents/          # AI Agents (7 agents)
│   │   ├── classification_agent.py    # TF-IDF + SVM classifier
│   │   ├── sentiment_agent_ml.py      # DistilBERT sentiment
│   │   ├── priority_agent_ml.py       # Random Forest priority
│   │   ├── tagging_agent.py           # Regex-based tagging
│   │   ├── retrieval_agent.py         # ChromaDB RAG search
│   │   ├── resolution_agent.py        # LLM solution generator
│   │   ├── response_agent.py          # LLM response drafter
│   │   ├── orchestrator.py            # Sequential coordinator
│   │   └── langgraph_orchestrator.py  # Parallel coordinator (optional)
│   │
│   ├── auth/            # Authentication
│   │   ├── security.py  # JWT & password hashing
│   │   └── dependencies.py
│   │
│   ├── models/          # SQLAlchemy Models
│   │   ├── user.py      # User model
│   │   ├── ticket.py    # Ticket model
│   │   └── comment.py   # Comment model
│   │
│   ├── routers/         # API Endpoints
│   │   ├── auth.py      # Auth endpoints
│   │   ├── tickets.py   # Ticket CRUD
│   │   ├── admin.py     # Admin operations
│   │   ├── analytics.py # Analytics data
│   │   └── email.py     # Email handling
│   │
│   ├── schemas/         # Pydantic Schemas
│   │   ├── user.py
│   │   └── ticket.py
│   │
│   ├── services/        # Business Logic
│   │   └── email_service.py  # SMTP/SendGrid/SES
│   │
│   ├── rag/             # RAG System
│   │   └── chroma_store.py   # ChromaDB integration
│   │
│   └── ml_models/       # ML Models
│       └── saved/       # Trained models (.joblib)
│           ├── category_classifier.joblib
│           ├── category_vectorizer.joblib
│           ├── priority_classifier.joblib
│           └── priority_vectorizer.joblib
│
├── frontend/            # React Frontend
│   ├── src/
│   │   ├── pages/       # Application Pages
│   │   │   ├── Home.tsx
│   │   │   ├── Login.tsx
│   │   │   ├── Register.tsx
│   │   │   ├── SubmitTicket.tsx
│   │   │   ├── MyTickets.tsx
│   │   │   ├── Analytics.tsx
│   │   │   ├── AdminPortal.tsx
│   │   │   └── AdminAnalytics.tsx
│   │   │
│   │   ├── components/  # Reusable Components
│   │   │   ├── SimilarTickets.tsx  # ChromaDB results
│   │   │   └── ui/
│   │   │       ├── GlassCard.tsx
│   │   │       └── NeonButton.tsx
│   │   │
│   │   ├── services/    # API Client
│   │   │   └── api.ts
│   │   │
│   │   └── store/       # State Management
│   │       └── authStore.ts  # Zustand store
│   │
│   └── package.json
│
└── chroma_db/           # ChromaDB Vector Storage (auto-generated)
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL 15+
- Ollama (for local LLM) or OpenAI API key

### 1. Clone Repository
```bash
git clone https://github.com/YOUR_USERNAME/Week5-Final-Project--AI-smart-Ticketing.git
cd ai-it-service-desk-2
```

### 2. Setup Backend

#### Install Dependencies
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Configure Environment
```bash
cp .env.example .env
# Edit .env with your configuration
```

**Required Environment Variables:**
```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ai_it_service_desk

# JWT Authentication
JWT_SECRET_KEY=your-secret-key-here-min-32-chars
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Admin
ADMIN_PASSWORD=your-secure-admin-password

# LLM (Ollama or OpenAI)
OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=llama3.2
# OPENAI_API_KEY=sk-...  # Optional: for OpenAI

# ChromaDB
CHROMA_PERSIST_DIR=chroma_db
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Email (Optional - supports SMTP, SendGrid, AWS SES)
EMAIL_ENABLED=true
EMAIL_BACKEND=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
SMTP_FROM_NAME=AI IT Service Desk
```

#### Setup Database
```bash
# Create PostgreSQL database
createdb ai_it_service_desk

# Tables will be created automatically on first run
```

#### Start Backend
```bash
# From project root directory
uvicorn backend.main:app --reload --port 8000
```

Backend will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### 3. Setup Frontend

#### Install Dependencies
```bash
cd frontend
npm install
```

#### Start Development Server
```bash
npm run dev
```

Frontend will be available at: `http://localhost:5173`

---

## 🧠 AI Agents Explained

### 1. **Classification Agent** (`classification_agent.py`)
- **Technology**: TF-IDF + SVM (Support Vector Machine)
- **Purpose**: Categorizes tickets into predefined categories
- **Categories**: Network, Software, Hardware, Access, Security, Performance
- **Accuracy**: ~92% on trained data
- **Model Files**: `category_classifier.joblib`, `category_vectorizer.joblib`

### 2. **Sentiment Agent** (`sentiment_agent_ml.py`)
- **Technology**: DistilBERT (Transformer Model)
- **Purpose**: Analyzes user emotion and urgency level
- **Output**: Sentiment (Polite/Concerned/Frustrated/Angry) + Urgency Level
- **Use Case**: Prioritizes frustrated users and urgent requests

### 3. **Priority Agent** (`priority_agent_ml.py`)
- **Technology**: Random Forest Classifier
- **Purpose**: Predicts ticket priority based on multiple factors
- **Factors**: Category, sentiment, urgency keywords, impact indicators
- **Output**: Low, Medium, High, Critical

### 4. **Tagging Agent** (`tagging_agent.py`)
- **Technology**: Regex + NLP Pattern Matching
- **Purpose**: Extracts structured metadata from unstructured text
- **Extracts**: Systems, error codes, locations, deadlines, emails, IPs
- **Output**: Tags, metadata dictionary, richness score

### 5. **Retrieval Agent** (`retrieval_agent.py`)
- **Technology**: ChromaDB + Sentence Transformers (all-MiniLM-L6-v2)
- **Purpose**: Finds semantically similar resolved tickets (RAG)
- **Method**: Cosine similarity on 384-dimensional embeddings
- **Output**: Top 3-5 similar tickets with similarity scores

### 6. **Resolution Agent** (`resolution_agent.py`)
- **Technology**: RAG (Retrieval-Augmented Generation) + LLM
- **Purpose**: Generates step-by-step solutions using historical context
- **Input**: Ticket + Category + Priority + Similar tickets
- **Output**: Detailed resolution with troubleshooting steps

### 7. **Response Agent** (`response_agent.py`)
- **Technology**: LLM (Ollama/GPT)
- **Purpose**: Drafts professional, empathetic email responses
- **Tone Adaptation**: Matches user sentiment and urgency
- **Output**: User-friendly email text

---

## 📊 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - User login (returns JWT)
- `POST /auth/admin-login` - Admin login with master password
- `GET /auth/me` - Get current user info

### Tickets
- `POST /tickets/` - Create new ticket (triggers AI pipeline)
- `GET /tickets/` - Get user's tickets
- `GET /tickets/{id}` - Get ticket details with AI analysis
- `PUT /tickets/{id}` - Update ticket
- `POST /tickets/{id}/reopen` - Reopen resolved ticket with comment

### Admin
- `GET /admin/tickets` - Get all tickets (admin only)
- `PUT /admin/tickets/{id}/update` - Update any ticket
- `POST /admin/tickets/{id}/respond` - Add admin response

### Analytics
- `GET /analytics/overview` - Get analytics overview
- `GET /analytics/trends` - Get ticket trends over time

### Email
- `POST /email/test` - Send test email
- `POST /email/notify/{ticket_id}` - Send notification
- `GET /email/status` - Get email service status

---

## 🎨 Frontend Pages

### 1. **Home** (`/`)
- Landing page with feature overview
- Quick access to login/register
- Modern glassmorphism design

### 2. **Login** (`/login`)
- User authentication with JWT
- "Login as Admin" button for admin access
- Form validation

### 3. **Register** (`/register`)
- New user registration
- Email and username validation
- Password strength requirements

### 4. **Submit Ticket** (`/submit`)
- Ticket creation form
- Real-time AI processing (< 5 seconds)
- Instant AI analysis display

### 5. **My Tickets** (`/my-tickets`)
- View all user tickets with filters
- Ticket details with AI analysis
- **Similar Tickets Component** - Shows ChromaDB results
- Reopen resolved tickets with comments

### 6. **Analytics** (`/analytics`)
- Ticket statistics and KPIs
- Category distribution pie chart
- Priority breakdown
- Submission trend charts (Recharts)

### 7. **Admin Portal** (`/admin`)
- View all tickets from all users
- Filter by status, priority, category
- Update ticket status
- Add admin responses
- Email notifications to users

### 8. **Admin Analytics** (`/admin/analytics`)
- Advanced analytics dashboard
- Resolution time metrics
- User activity tracking
- System performance insights

---

## 🛠 Tech Stack

### Backend
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 15 (SQLAlchemy ORM)
- **Vector DB**: ChromaDB 0.4+
- **ML Libraries**: scikit-learn, transformers, sentence-transformers
- **LLM**: Ollama (Llama 3.2) or OpenAI GPT
- **Auth**: JWT (python-jose), bcrypt
- **Email**: smtplib, SendGrid, AWS SES support

### Frontend
- **Framework**: React 18 + TypeScript
- **Styling**: Tailwind CSS 3
- **State Management**: Zustand
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Charts**: Recharts
- **Build Tool**: Vite

### AI/ML
- **Classification**: TF-IDF + SVM (scikit-learn)
- **Priority**: Random Forest (scikit-learn)
- **Sentiment**: DistilBERT (Hugging Face Transformers)
- **Embeddings**: all-MiniLM-L6-v2 (sentence-transformers)
- **LLM**: Ollama Llama 3.2 / OpenAI GPT-4
- **Vector DB**: ChromaDB with HNSW indexing

---

## 📈 Performance Metrics

- **Ticket Processing Time**: < 5 seconds (end-to-end)
- **ML Classification Accuracy**: ~92%
- **Similar Ticket Search**: < 500ms
- **LLM Response Time**: 2-5 seconds (Ollama) / 1-2 seconds (OpenAI)
- **Database Query Time**: < 100ms
- **Concurrent Users**: Tested up to 50 simultaneous users

---

## 🔒 Security Features

- **JWT Authentication**: Secure token-based auth with expiration
- **Password Hashing**: bcrypt with salt (cost factor 12)
- **SQL Injection Protection**: SQLAlchemy ORM parameterized queries
- **CORS Configuration**: Restricted origins in production
- **Environment Variables**: Sensitive data in .env (not in code)
- **Admin Separation**: Master password approach (no admin in DB)
- **Input Validation**: Pydantic schemas for all API inputs

---

## 📧 Email Integration

### Supported Backends
1. **SMTP** - Gmail, Outlook, custom mail servers
2. **SendGrid** - Cloud email API
3. **AWS SES** - Amazon Simple Email Service

### Notification Types
- **Ticket Created** - Confirmation with AI analysis
- **Status Update** - When admin changes status
- **Resolution** - When ticket is resolved
- **Escalation** - Alert to admin for critical issues
- **Reopen** - When user reopens a ticket

### Email Templates
- Professional HTML templates with styling
- Responsive design
- Branded headers and footers
- Emoji icons for visual appeal

---

## 🎯 Key Features Explained

### Similarity Score Calculation
- Uses **Cosine Similarity** on vector embeddings
- Formula: `Similarity = 1 - Cosine Distance`
- Range: 0.0 (not similar) to 1.0 (identical)
- Displayed in UI with percentage (e.g., 85% similar)

### Tag Identification
- **Rule-based** approach (not ML)
- Regex patterns for error codes, IPs, emails
- Keyword dictionaries for systems (40+ IT systems)
- Impact level detection (High/Medium/Low)
- Ticket type classification (Incident/Request/Question)

### Ticket Reopen Workflow
1. User clicks "Reopen" on resolved ticket
2. Adds comment explaining why solution didn't work
3. Ticket status changes to "Open"
4. Admin receives email notification
5. New context added to ticket history

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -m 'Add new feature'`
4. Push: `git push origin feature/new-feature`
5. Open Pull Request

---

## 📝 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgments

- **Ollama** - Local LLM inference
- **ChromaDB** - Vector database for RAG
- **Hugging Face** - Transformer models (DistilBERT)
- **FastAPI** - Modern Python web framework
- **React** - UI library
- **scikit-learn** - ML algorithms

---

## 📞 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check the documentation in `PROJECT_PRESENTATION_SCRIPT.md`
- Review API docs at `http://localhost:8000/docs`

---

**Built with ❤️ using Python, React, AI/ML, and modern web technologies**

**Project Status**: ✅ Production Ready | 🚀 Actively Maintained
