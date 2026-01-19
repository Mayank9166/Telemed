# Telemedicine Appointment Scheduler - Setup Guide

## 🚀 Quick Start (5 minutes)

### Prerequisites
- Podman & podman-compose installed
- Git

> **Note**: Install podman-compose with: `pip install podman-compose`

### Steps

1. **Clone and navigate:**
```bash
cd telemed
```

2. **Create environment file:**
```bash
cp .env.example .env
```

3. **Edit `.env` file with your settings:**
   - Set a strong `JWT_SECRET`
   - Configure video provider (Twilio or Agora) credentials
   - Configure SMTP for email notifications (optional)

4. **Start everything:**
```bash
podman-compose up --build
```

5. **Run migrations and seed data:**
```bash
# In a new terminal
podman-compose exec api alembic upgrade head
podman-compose exec api python scripts/seed_data.py
```

6. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

7. **Login with demo accounts:**
   - Doctor: `doctor@telemed.com` / `doctor123`
   - Patient: `patient@telemed.com` / `patient123`

## 📦 What's Included

### Backend (`/backend`)
- ✅ FastAPI with async/await
- ✅ PostgreSQL with SQLAlchemy ORM
- ✅ Alembic migrations
- ✅ JWT authentication (access + refresh tokens)
- ✅ Role-based authorization
- ✅ WebSocket real-time updates
- ✅ Twilio/Agora video integration
- ✅ APScheduler for reminders
- ✅ Structured JSON logging
- ✅ pytest test suite
- ✅ OpenAPI/Swagger docs

### Frontend (`/frontend`)
- ✅ React 18 + TypeScript
- ✅ Vite build tool
- ✅ TailwindCSS styling
- ✅ React Router v6
- ✅ React Query for data fetching
- ✅ Zustand for state management
- ✅ Axios with JWT interceptors
- ✅ React Big Calendar (for doctor schedules)
- ✅ Playwright E2E tests
- ✅ Responsive design

### Infrastructure
- ✅ Podman Compose orchestration
- ✅ PostgreSQL database container
- ✅ Multi-stage Containerfiles (Dockerfiles)
- ✅ Nginx for production frontend
- ✅ Makefile for common tasks
- ✅ Environment-based configuration

## 🏗️ Architecture Overview

```
┌─────────────┐      HTTP/WS       ┌──────────────┐
│   React     │ ◄────────────────► │   FastAPI    │
│  Frontend   │                     │   Backend    │
└─────────────┘                     └──────┬───────┘
                                           │
                                           ▼
                                    ┌──────────────┐
                                    │  PostgreSQL  │
                                    │   Database   │
                                    └──────────────┘
```

### Key Components

**Authentication Flow:**
1. User registers/logs in
2. Backend issues JWT access + refresh tokens
3. Frontend stores tokens and attaches to requests
4. Auto-refresh on 401 responses

**Real-time Updates (WebSocket):**
- Doctor connects to `/ws/doctor/{id}`
- Patient connects to `/ws/patient/{id}`
- Server broadcasts:
  - Slot updates (availability changes)
  - Appointment bookings
  - Status changes

**Video Integration:**
- Twilio or Agora SDK
- Token generated server-side
- Frontend initializes video room
- P2P or SFU architecture

**Scheduled Tasks:**
- APScheduler runs background jobs
- 24-hour reminder check (hourly)
- 2-hour reminder check (every 30 min)
- Email/SMS via SMTP/Twilio

## 🗄️ Database Schema

### Core Tables
- **users** - All user accounts (email, role, password_hash)
- **doctors** - Doctor profiles (specialty, city, license)
- **patients** - Patient profiles (DOB, insurance, notes)
- **doctor_availability** - Time slots (start, end, blocked)
- **appointments** - Bookings (patient, doctor, time, status)
- **notifications** - Reminders (channel, status, message)

### Constraints
- Unique: `(doctor_id, start_time)` on appointments (prevents double booking)
- Indexes on: email, specialty, city, start_time, status
- Foreign keys with cascading deletes

## 🔐 Security Features

- ✅ Password hashing (bcrypt via passlib)
- ✅ JWT with expiration
- ✅ Role-based access control
- ✅ CORS configuration
- ✅ SQL injection protection (SQLAlchemy)
- ✅ Request logging with IDs
- ✅ Security headers (X-Frame-Options, etc.)

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest                          # Run all tests
pytest --cov=app               # With coverage
pytest tests/test_auth.py      # Specific file
```

### Frontend Tests
```bash
cd frontend
npm test                       # Unit tests
npm run test:e2e              # Playwright E2E
```

## 📚 API Documentation

Once running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Sample API Calls

**Register:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "password": "securepass123",
    "role": "patient"
  }'
```

**Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "patient@telemed.com",
    "password": "patient123"
  }'
```

**Search Doctors:**
```bash
curl http://localhost:8000/doctors?specialty=General&city=New%20York
```

## 🔧 Development Workflow

### Without Docker

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Database:**
```bash
podman run -d -p 5432:5432 \
  -e POSTGRES_USER=telemed \
  -e POSTGRES_PASSWORD=telemed_password \
  -e POSTGRES_DB=telemed_db \
  postgres:15-alpine
```

## 🚢 Production Deployment

### Environment Variables
Update `.env` for production:
- `DEBUG=false`
- `ENVIRONMENT=production`
- Strong `JWT_SECRET` (64+ random chars)
- Real database credentials
- Production video API keys
- Production SMTP server

### Database Backups
```bash
# Backup
podman-compose exec db pg_dump -U telemed telemed_db > backup.sql

# Restore
podman-compose exec -T db psql -U telemed telemed_db < backup.sql
```

### SSL/TLS
- Use Nginx/Traefik as reverse proxy
- Obtain certificates (Let's Encrypt)
- Enforce HTTPS redirect

### Scaling Considerations

**WebSocket Scaling:**
- Current: In-process manager (single instance)
- Production: Redis pub/sub for multi-instance
- Example: API instances subscribe to Redis channels, broadcast locally

**Database:**
- Read replicas for reporting
- Connection pooling (already configured)
- Regular vacuum and analyze

**Caching:**
- Redis for frequently accessed data
- Doctor profiles, availability lookups
- Session storage

## 🐛 Troubleshooting

**"Database connection refused":**
- Check `DATABASE_URL` in `.env`
- Ensure PostgreSQL container is running: `podman-compose ps`

**"Module not found" errors (backend):**
- Reinstall: `pip install -e ".[dev]"`
- Check you're in the virtual environment

**Frontend can't reach API:**
- Check `VITE_API_URL` in frontend `.env`
- Verify backend is running on port 8000
- Check CORS settings in backend

**WebSocket connection fails:**
- Use correct URL scheme (`ws://` not `http://`)
- Check firewall/proxy settings
- Verify WebSocket endpoint exists: `/ws/doctor/{id}`

**Video not working:**
- Verify `VIDEO_PROVIDER` is set correctly
- Check Twilio/Agora credentials
- Ensure tokens are being generated (check logs)

## 📞 Support & Contribution

For issues, feature requests, or contributions, please open a GitHub issue or pull request.

## 📄 License

MIT License - see LICENSE file for details.

---

**Built with ❤️ for telemedicine accessibility**
