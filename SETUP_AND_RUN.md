# 🚀 Complete Setup & Running Guide for Telemedicine Platform

This guide covers everything you need to run the telemedicine project locally and demo it to interviewers.

---

## 📋 Table of Contents
1. [What is This Project?](#-what-is-this-project)
2. [Tech Stack](#-tech-stack)
3. [Prerequisites](#-prerequisites)
4. [Quick Setup (Docker - Recommended)](#-quick-setup-docker--recommended)
5. [Local Setup (Without Docker)](#-local-setup-without-docker)
6. [Environment Configuration](#-environment-configuration)
7. [Testing Features](#-testing-features)
8. [Video Call Testing Guide](#-video-call-testing-guide)
9. [Troubleshooting](#-troubleshooting)

---

## 🏥 What is This Project?

A full-stack **telemedicine appointment scheduling platform** with:
- **Doctor Search & Filtering** - Search doctors by specialty & location
- **Real-time Availability Calendar** - Doctors create & manage available time slots
- **Smart Appointment Booking** - Patients book from available slots (prevents double-booking)
- **Real-time Notifications** - WebSocket updates when slots are booked/cancelled
- **Video Consultations** - Integrated Twilio video calls for appointments
- **Role-Based Access** - Patient & Doctor role-based features
- **Email Reminders** - Automated reminders before appointments

---

## 🛠️ Tech Stack

**Frontend:**
- React 18 + TypeScript
- Vite (fast build tool)
- TailwindCSS (styling)
- React Router (navigation)
- Zustand (state management)
- React Big Calendar (doctor scheduling)

**Backend:**
- FastAPI (Python async web framework)
- PostgreSQL (database)
- SQLAlchemy (ORM)
- WebSockets (real-time updates)
- JWT (authentication)
- Twilio (video conferencing)

---

## ✅ Prerequisites

### Option A: Docker (Easiest - Recommended)
- **Docker Desktop** installed (includes Docker & Docker Compose)
- Download: https://www.docker.com/products/docker-desktop

### Option B: Local Development
- **Python 3.11+** - Download: https://www.python.org/downloads/
- **Node.js 18+** - Download: https://nodejs.org/
- **PostgreSQL 14+** - Download: https://www.postgresql.org/download/
- **Git** - Download: https://git-scm.com/

---

## 🐳 Quick Setup (Docker - Recommended)

This is the **easiest way** to run everything locally.

### Step 1: Prepare Environment File

```bash
# Navigate to project root
cd your-project-path

# Create .env file
copy .env.example .env
# OR on Mac/Linux:
# cp .env.example .env
```

**Edit `.env` and set these minimal values:**

```env
# Database (Docker will create this automatically)
DATABASE_URL=postgresql://telemed:telemed_password@db:5432/telemed_db

# JWT Secret (generate a random string)
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production

# Video Provider (for demo, use 'twilio')
VIDEO_PROVIDER=twilio

# Frontend URL
FRONTEND_URL=http://localhost:5173
ALLOWED_ORIGINS=http://localhost:5173

# Optional: Email reminders (leave empty for demo)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=

# Optional: Twilio Video (for video call testing)
TWILIO_ACCOUNT_SID=
TWILIO_API_KEY=
TWILIO_API_SECRET=
```

### Step 2: Start Everything

```bash
# From project root directory
docker-compose up --build

# This will:
# ✅ Create PostgreSQL database
# ✅ Build backend (FastAPI)
# ✅ Build frontend (React)
# ✅ Start everything on localhost
```

**Expected output:**
```
telemed_api     | INFO:     Application startup complete
telemed_frontend | VITE v5.0.0  ready in 234 ms
```

### Step 3: Access the Application

Open your browser:
- **Frontend**: http://localhost:5173
- **Backend API Docs**: http://localhost:8000/docs
- **Database**: Runs inside Docker automatically

### Step 4: Stop Everything

```bash
# Stop containers
docker-compose down

# Also remove database (to reset everything)
docker-compose down -v
```

---

## 💻 Local Setup (Without Docker)

Use this if you want to run on your machine directly.

### Backend Setup

#### 1. Create Python Virtual Environment

```bash
cd backend

# Create venv
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

#### 2. Install Python Dependencies

```bash
# From backend directory
pip install -e ".[dev]"

# This installs: FastAPI, SQLAlchemy, psycopg2, etc.
```

#### 3. Configure Database

```bash
# Create PostgreSQL database first:
# Open PostgreSQL and run:
CREATE DATABASE telemed_db;
CREATE USER telemed WITH PASSWORD 'telemed_password';
ALTER ROLE telemed SET client_encoding TO 'utf8';
ALTER ROLE telemed SET default_transaction_isolation TO 'read committed';
ALTER ROLE telemed SET default_transaction_deferrable TO on;
ALTER ROLE telemed SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE telemed_db TO telemed;
```

#### 4. Create Backend .env

```bash
# From backend directory
# Create .env file with:
DATABASE_URL=postgresql://telemed:telemed_password@localhost:5432/telemed_db
JWT_SECRET=your-super-secret-jwt-key-change-this
DEBUG=true
```

#### 5. Run Database Migrations

```bash
# From backend directory
alembic upgrade head
```

#### 6. Seed Demo Data (Optional)

```bash
# From backend directory
python -m scripts.seed_data
```

#### 7. Start Backend Server

```bash
# From backend directory
uvicorn app.main:app --reload

# You should see:
# INFO:     Uvicorn running on http://127.0.0.1:8000
```

**Backend is now running at:** http://localhost:8000

---

### Frontend Setup

#### 1. Install Node Dependencies

```bash
cd frontend

npm install
```

#### 2. Configure Frontend

```bash
# Create .env file in frontend directory
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

#### 3. Start Frontend

```bash
# From frontend directory
npm run dev

# You should see:
#   VITE v5.0.0  ready in XXX ms
#   Local: http://localhost:5173
```

**Frontend is now running at:** http://localhost:5173

---

## ⚙️ Environment Configuration

### Essential Variables (Already in .env.example)

| Variable | Purpose | Example |
|----------|---------|---------|
| `DATABASE_URL` | PostgreSQL connection | `postgresql://telemed:pass@localhost:5432/telemed_db` |
| `JWT_SECRET` | Token encryption key | Any random string, change in production |
| `VIDEO_PROVIDER` | Video platform | `twilio` or `agora` |
| `FRONTEND_URL` | Frontend address | `http://localhost:5173` |
| `ALLOWED_ORIGINS` | CORS allowed origins | `http://localhost:5173` |

### Optional Variables (For Extra Features)

| Variable | Purpose | Notes |
|----------|---------|-------|
| `TWILIO_ACCOUNT_SID` | Twilio account ID | Get from https://www.twilio.com/console |
| `TWILIO_API_KEY` | Twilio API key | Required for video calls |
| `TWILIO_API_SECRET` | Twilio secret | Keep confidential |
| `SMTP_USER` | Email account | For appointment reminders |
| `SMTP_PASSWORD` | Email password | Gmail app password |

---

## 🧪 Testing Features

### Test 1: User Registration & Login

1. Go to http://localhost:5173
2. **Register as Patient**
   - Email: `patient@example.com`
   - Password: `password123`
   - Role: Patient
3. **Login** and you should see the dashboard

---

### Test 2: Doctor Search (Patient Feature)

1. **Login as Patient**
2. Click **"Find a Doctor"**
3. Search by:
   - Specialty (Cardiology, Dentistry, etc.)
   - City (Mumbai, Delhi, etc.)
4. Click on a doctor to view profile

---

### Test 3: Doctor Availability (Doctor Feature)

1. **Open a new incognito/private browser window** (simulate another user)
2. **Register as Doctor**
   - Email: `doctor@example.com`
   - Password: `password123`
   - Role: Doctor
   - Specialty: Cardiology
   - License: DOC123456
3. **Go to "My Calendar"**
4. Click on a time slot → **Create Availability**
5. Choose:
   - Start time: Tomorrow at 10:00 AM
   - End time: Tomorrow at 10:30 AM
   - Recurrence: Once (or Weekly if you want)
6. **Click "Create"**

---

### Test 4: Book an Appointment (Patient + Real-time Updates)

1. **Switch back to Patient window** (first browser)
2. **Refresh "Find a Doctor"** or search again
3. Click the doctor → **View calendar**
4. You should see the **blue time slot** (the one the doctor just created!)
5. Click the slot → **Book Appointment**
6. **Switch back to Doctor window** → You should get a real-time notification! ✨

---

### Test 5: Video Call (See below for complete guide)

---

## 📹 Video Call Testing Guide

### 🎥 How Many Devices/Browsers Do I Need?

**Great news:** You can test on **ONE laptop** using two browser windows!

- **Window 1:** Patient
- **Window 2:** Doctor
- **Both can join the video call from the same computer**

### Step-by-Step Video Call Test

#### Setup (Do Once)

1. **Get Twilio Free Trial** (no credit card required)
   - Go to: https://www.twilio.com/try-twilio
   - Sign up with email
   - Go to Console → Auth Tokens & API Keys
   - Copy your:
     - `Account SID`
     - Create API Key (copy `API Key` and `API Secret`)

2. **Add Credentials to .env**

```env
VIDEO_PROVIDER=twilio
TWILIO_ACCOUNT_SID=your-account-sid-here
TWILIO_API_KEY=your-api-key-here
TWILIO_API_SECRET=your-api-secret-here
```

3. **Restart Backend**
   - Stop backend (Ctrl+C)
   - Run: `uvicorn app.main:app --reload`

#### Test Video Call

1. **Book an Appointment** (follow Test 4 above)
2. **Doctor's Window:**
   - Navigate to **My Appointments**
   - Find the appointment
   - Click **"Start Video Call"**
   - You should see:
     - Local video (your camera)
     - "Waiting for patient..." message

3. **Patient's Window:**
   - Navigate to **My Appointments**
   - Find the same appointment
   - Click **"Join Video Call"**
   - You should see:
     - Your local video
     - **Doctor's video stream appearing** ✨

4. **Test Controls:**
   - 🎤 Click microphone icon to toggle audio
   - 📹 Click camera icon to toggle video
   - 📊 Click screen share (if supported)
   - ❌ Click leave to end call

---

### Troubleshooting Video Calls

**Problem:** "Failed to get video token"

**Solution:**
- Verify Twilio credentials in .env
- Check backend console for errors
- Make sure backend was restarted after changing .env

---

**Problem:** "Video connects but no video stream"

**Solution:**
- Check browser camera permissions
- Go to: http://localhost:8000/docs
- Test `/video/token` endpoint manually
- Check browser console (F12) for errors

---

**Problem:** "Can only see my own video, not remote"

**Solution:**
- Wait 5-10 seconds for connection
- Check if both users have camera/microphone allowed
- Try closing & reopening the call

---

## 📊 Project Structure

```
telemed/
├── frontend/                    # React + TypeScript
│   ├── src/
│   │   ├── pages/              # Page components (Login, Dashboard, etc.)
│   │   ├── components/         # Reusable components
│   │   ├── api/                # API calls to backend
│   │   ├── hooks/              # Custom React hooks
│   │   └── store/              # Zustand state management
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
│
├── backend/                     # FastAPI + Python
│   ├── src/app/
│   │   ├── api/                # API routes (appointments, doctors, etc.)
│   │   ├── models/             # Database models
│   │   ├── schemas/            # Request/response schemas
│   │   ├── services/           # Business logic
│   │   ├── core/               # Configuration, database, auth
│   │   └── main.py             # FastAPI app
│   ├── alembic/                # Database migrations
│   ├── scripts/                # Utility scripts (seed_data, etc.)
│   ├── pyproject.toml
│   └── Dockerfile
│
├── docker-compose.yml          # Docker container definitions
├── .env.example                # Example environment variables
└── README.md                   # Main documentation

```

---

## 🔧 Useful Commands

### Docker Commands

```bash
# Start everything
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f api       # Backend logs
docker-compose logs -f frontend  # Frontend logs

# Stop everything
docker-compose down

# Stop and remove volumes (database)
docker-compose down -v

# Rebuild images
docker-compose build

# Reset database only
docker-compose exec db psql -U telemed -d telemed_db -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
```

### Backend Commands (Local)

```bash
# Run migrations
alembic upgrade head

# Seed demo data
python -m scripts.seed_data

# Clear database
python scripts/clear_database.py

# Start server
uvicorn app.main:app --reload

# Run tests
pytest tests/ -v
```

### Frontend Commands (Local)

```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Run E2E tests
npm run test:e2e
```

---

## ❓ FAQ

**Q: Do I need Twilio for basic testing?**
A: No, video calls will use mock tokens. The API will work but video won't connect without real credentials.

**Q: Can I use MySQL instead of PostgreSQL?**
A: Yes, change `DATABASE_URL` in .env to a MySQL connection string.

**Q: How do I reset the database?**
A: Run `docker-compose down -v` to remove everything including data.

**Q: What if port 5173 (frontend) or 8000 (backend) is already in use?**
A: Edit `docker-compose.yml` and change the port mappings, or kill the process using the port.

**Q: How do I see backend API documentation?**
A: Visit http://localhost:8000/docs (interactive Swagger UI)

---

## 📞 Getting Help

- **Frontend not loading?** Check console (F12) for errors
- **Backend connection errors?** Ensure `ALLOWED_ORIGINS` includes your frontend URL
- **Database errors?** Check PostgreSQL is running and credentials are correct
- **WebSocket connection issues?** Make sure backend is running with `/ws` endpoint

---

## 🎯 Next Steps

1. ✅ Run the project locally
2. ✅ Test all features
3. ✅ Push to GitHub
4. ✅ Add GitHub link to your resume

**Good luck with your interviews! 🚀**
