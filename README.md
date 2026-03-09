# TaskMaster - Premium Todo Application

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Next.js](https://img.shields.io/badge/Next.js-14-black?logo=next.js)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.108-green?logo=fastapi)](https://fastapi.tiangolo.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-blue?logo=typescript)](https://www.typescriptlang.org/)

A sophisticated and elegant full-stack todo application built with modern technologies and world-class UI/UX design.

## ✨ Features

- **🎨 Premium UI/UX**: World-class design with sophisticated dark theme as primary theme
- **🔐 Full Authentication**: Secure JWT-based authentication system
- **📝 Real-time Task Management**: Create, update, and manage tasks efficiently
- **📱 Responsive Design**: Works seamlessly across all devices
- **🛡️ Enterprise Security**: Bank-level encryption and privacy protection
- **🤖 AI Chatbot Integration**: MCP-powered intelligent task assistance
- **📊 Dashboard Analytics**: Visual insights into your productivity

## 🛠️ Tech Stack

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | 14 | React framework with App Router |
| **TypeScript** | 5 | Type-safe JavaScript |
| **Tailwind CSS** | 3.4 | Utility-first CSS framework |
| **Radix UI** | Latest | Accessible UI components |
| **Lucide React** | Latest | Beautiful icon library |

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| **FastAPI** | 0.108.0 | High-performance Python web framework |
| **SQLModel** | 0.0.16 | SQL databases with Python types |
| **PostgreSQL** | Latest | Neon Serverless PostgreSQL |
| **Better Auth** | Latest | Secure authentication system |
| **Python-Jose** | Latest | JWT token handling |
| **PassLib** | 1.7.4 | Password hashing |

## 📁 Project Structure

```
Todo_FullStack_App_With_Chatbot/
├── backend/                    # FastAPI backend
│   ├── app/                    # Main application
│   │   ├── main.py            # Application entry point
│   │   ├── config.py          # Configuration settings
│   │   ├── health.py          # Health check endpoints
│   │   └── middleware.py      # Custom middleware
│   ├── auth/                   # Authentication module
│   │   ├── auth_handler.py    # JWT authentication
│   │   └── config.py          # Auth configuration
│   ├── database/              # Database configuration
│   │   ├── config.py          # DB settings
│   │   └── engine.py          # DB engine setup
│   ├── models/                # Data models
│   │   ├── user.py            # User model
│   │   └── todo.py            # Todo model
│   ├── routers/               # API routes
│   │   ├── auth.py           # Auth endpoints
│   │   ├── todo.py           # Todo endpoints
│   │   ├── chat.py           # Chat endpoints
│   │   └── dashboard.py      # Dashboard endpoints
│   ├── services/              # Business logic
│   ├── security/              # Security middleware
│   ├── tests/                 # Test suite
│   ├── .env.example          # Environment template
│   └── requirements.txt       # Python dependencies
├── frontend/                  # Next.js frontend
│   ├── app/                   # Application routes
│   │   ├── page.tsx          # Landing page
│   │   ├── layout.tsx        # Root layout
│   │   ├── signin/           # Sign in page
│   │   ├── signup/           # Sign up page
│   │   ├── dashboard/        # Dashboard page
│   │   ├── tasks/            # Tasks page
│   │   ├── projects/         # Projects page
│   │   ├── analytics/        # Analytics page
│   │   └── settings/         # Settings page
│   ├── components/            # Reusable components
│   │   └── ui/               # UI components (Radix)
│   ├── lib/                   # Utilities
│   │   ├── api/              # API client
│   │   └── utils.ts          # Helper functions
│   ├── styles/                # Global styles
│   ├── .env.example          # Environment template
│   └── package.json          # Node.js dependencies
├── specs/                     # Project specifications
├── .specify/                  # Project constitution
├── docs/                      # Documentation
├── LICENSE                    # MIT License
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites

Before you begin, ensure you have the following installed:
- **Node.js** 18+ ([Download](https://nodejs.org/))
- **Python** 3.9+ ([Download](https://www.python.org/))
- **Git** ([Download](https://git-scm.com/))
- **Neon Database** account (free tier available at [neon.tech](https://neon.tech))

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/TaskMaster.git
cd TaskMaster
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux

# Edit .env and add your configuration:
# - NEON_DATABASE_URL: Your Neon PostgreSQL connection string
# - SECRET_KEY: Your secret key for JWT
# - OPENAI_API_KEY: Your OpenAI API key (for chatbot)

# Initialize the database
python init_db.py

# Start the backend server
python run_server.py
# Or: python -m uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Copy environment template
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux

# Start the development server
npm run dev
```

The application will be available at:
- **Frontend**: http://localhost:3004
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔐 Authentication Flow

1. **Registration**: Users register with email and password
2. **Login**: Credentials verified, JWT token issued
3. **Protected Routes**: JWT token required for API access
4. **Authorization**: User data filtered by user ID

## 🎯 API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login and get JWT token |
| GET | `/api/auth/me` | Get current user info |
| POST | `/api/auth/logout` | Logout current user |

### Todos

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/todos/` | Get all user todos |
| POST | `/api/todos/` | Create new todo |
| GET | `/api/todos/{id}` | Get specific todo |
| PUT | `/api/todos/{id}` | Update todo |
| DELETE | `/api/todos/{id}` | Delete todo |

### Dashboard

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard/stats` | Get dashboard statistics |
| GET | `/api/dashboard/analytics` | Get analytics data |

### Chat (AI Assistant)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Send message to AI chatbot |
| GET | `/api/chat/history` | Get chat history |

## 🎨 Design Philosophy

The UI follows a premium, professional aesthetic with:
- ✨ Sophisticated dark theme as primary theme
- 🎨 Carefully crafted color palette with AAA contrast ratios
- 📝 Professional typography and subtle motion system
- 📱 Responsive layout system adapting from mobile to desktop
- 🏗️ Consistent app shell with clear information hierarchy

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_api_endpoints.py -v
```

### Frontend Tests

```bash
cd frontend

# Run linting
npm run lint

# Run TypeScript check
npm run type-check

# Build for production
npm run build
```

## 📦 Deployment

### Backend Deployment

The backend can be deployed to any platform that supports Python/FastAPI:
- **Railway**: Easy deployment with PostgreSQL
- **Render**: Free tier available
- **AWS/GCP/Azure**: Full cloud deployment

### Frontend Deployment

Deploy the Next.js frontend to:
- **Vercel**: Recommended for Next.js
- **Netlify**: Easy deployment
- **AWS Amplify**: Full AWS integration

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow the existing code style
- Write tests for new features
- Update documentation as needed
- Keep commits atomic and descriptive

## 📄 License

This project is licensed under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- [Next.js](https://nextjs.org/) - React Framework
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python Web Framework
- [Radix UI](https://www.radix-ui.com/) - Accessible Components
- [Tailwind CSS](https://tailwindcss.com/) - Utility-First CSS
- [Neon](https://neon.tech/) - Serverless PostgreSQL

## 📞 Support

For support, email support@taskmaster.com or open an issue in the repository.

---

<div align="center">

**Built with ❤️ using Next.js and FastAPI**

[Report Bug](https://github.com/yourusername/TaskMaster/issues) · [Request Feature](https://github.com/yourusername/TaskMaster/issues)

</div>
