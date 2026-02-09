# 🏥 Telemedicine Appointment Scheduler

A full-stack **telemedicine platform** for online doctor consultations, appointment booking, and real-time video calls.

## 🎯 Key Features

✅ **Doctor Search** - Find doctors by specialty & location  
✅ **Real-time Availability Calendar** - Doctors manage available time slots  
✅ **Smart Booking** - Patients book appointments (prevents double-booking)  
✅ **WebSocket Notifications** - Real-time updates when slots change  
✅ **Video Consultations** - Integrated Twilio video calls  
✅ **Role-Based Access** - Separate features for patients & doctors  
✅ **Automated Reminders** - Email notifications before appointments  

## 🛠️ Tech Stack

**Frontend:** React 18, TypeScript, Vite, TailwindCSS, React Router, Zustand  
**Backend:** FastAPI, Python, PostgreSQL, SQLAlchemy, WebSockets, JWT  
**Video:** Twilio SDK (configurable)  
**Deployment:** Docker & Docker Compose  

## 🚀 Quick Start (Docker - Easiest)

### 1. Prepare Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 2. Start Everything

```bash
docker-compose up --build
```

### 3. Access Application

- **Frontend**: http://localhost:5173
- **Backend API Docs**: http://localhost:8000/docs
- **API**: http://localhost:8000

## 📖 Full Documentation

For complete setup instructions, local development, and testing guide:

👉 **[See SETUP_AND_RUN.md](SETUP_AND_RUN.md)**

This includes:
- Prerequisites & installation
- Docker & local setup steps
- Environment configuration
- Feature testing guide
- Video call testing (with one laptop!)
- Troubleshooting

## 📁 Project Structure

```
telemed/
├── frontend/              # React + TypeScript UI
│   ├── src/pages/        # Login, Dashboard, Appointments, VideoCall, etc.
│   ├── src/components/   # Reusable UI components
│   ├── src/api/          # API client & endpoints
│   └── package.json
├── backend/              # FastAPI backend server
│   ├── src/app/api/      # API routes (auth, doctors, appointments, etc.)
│   ├── src/app/models/   # Database models (User, Doctor, Appointment, etc.)
│   ├── src/app/schemas/  # Request/response schemas
│   ├── alembic/          # Database migrations
│   └── pyproject.toml
├── docker-compose.yml    # Container definitions
├── .env.example          # Example environment variables
└── SETUP_AND_RUN.md      # Detailed setup guide
```

## 🎓 How to Demo This Project

**For Interviews:**

1. Clone this repository
2. Follow [SETUP_AND_RUN.md](SETUP_AND_RUN.md) to set up locally
3. Run `docker-compose up --build` or local setup
4. Test all features as described in the documentation
5. You can test video calls on **one laptop** using 2 browser windows!

## 💡 What Makes This Project Good for Interviews

- **Full-stack implementation** - Frontend & backend working together
- **Real-world features** - Authentication, real-time updates, video calls
- **Clean architecture** - Organized code with clear separation of concerns
- **Database design** - Proper schema with migrations & relationships
- **Error handling** - Proper validation and error responses
- **Production-ready** - Docker, environment config, logging

## 🤝 Contributing

This is a portfolio project. Feel free to fork and modify for your own use.

## 📝 License

MIT License - see LICENSE file for details

## 📁 Project Structure

```
telemed/
├── backend/
│   ├── src/app/
│   │   ├── api/           # API routers
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── doctors.py
│   │   │   ├── availability.py
│   │   │   ├── appointments.py
│   │   │   ├── notifications.py
│   │   │   └── video.py
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   ├── deps/          # Dependencies (auth, db)
│   │   ├── ws/            # WebSocket manager
│   │   └── core/          # Settings, logging
│   ├── alembic/           # Database migrations
│   ├── tests/             # pytest tests
│   ├── scripts/           # Utility scripts
│   ├── pyproject.toml
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── store/         # State management
│   │   ├── api/           # API client
│   │   └── hooks/         # Custom hooks
│   ├── e2e/               # E2E tests
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
├── Makefile
└── README.md
```

## 🔐 Role Matrix

| Feature | Patient | Doctor | Admin |
|---------|---------|--------|-------|
| Register/Login | ✅ | ✅ | ✅ |
| Search Doctors | ✅ | ❌ | ✅ |
| Book Appointments | ✅ | ❌ | ✅ |
| Manage Availability | ❌ | ✅ | ✅ |
| View All Appointments | Own only | Own only | All |
| Cancel Appointments | Own only | Own only | All |
| Issue Video Tokens | Participant | Participant | ✅ |
| Send Notifications | ❌ | ❌ | ✅ |

## 🔌 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get tokens
- `POST /auth/refresh` - Refresh access token

### Users
- `GET /users/me` - Get current user profile

### Doctors
- `POST /doctors/profile` - Create/update doctor profile
- `GET /doctors` - Search doctors (query: specialty, city)
- `GET /doctors/{doctor_id}` - Get doctor details

### Availability
- `POST /doctors/{doctor_id}/availability` - Create availability slots
- `GET /doctors/{doctor_id}/availability` - Get doctor's availability
- `PATCH /availability/{id}` - Update/block slot

### Appointments
- `POST /appointments` - Book appointment
- `GET /appointments/{id}` - Get appointment details
- `GET /doctors/{doctor_id}/appointments` - Get doctor's appointments
- `GET /patients/{patient_id}/appointments` - Get patient's appointments
- `PATCH /appointments/{id}/status` - Update appointment status

### Notifications
- `POST /appointments/{id}/remind` - Send reminder
- `GET /notifications` - Get notifications

### Video
- `POST /video/token` - Get video room token

### WebSockets
- `WS /ws/doctor/{doctor_id}` - Doctor real-time updates
- `WS /ws/patient/{patient_id}` - Patient real-time updates

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
pytest --cov=app tests/
```

### Frontend Tests
```bash
cd frontend
npm test
npm run test:e2e
```

## 🐳 Podman Commands

```bash
# Start all services
podman-compose up --build

# Start in detached mode
podman-compose up -d

# Stop services
podman-compose down

# View logs
podman-compose logs -f api

# Rebuild specific service
podman-compose up --build api

# Run database migrations
podman-compose exec api alembic upgrade head

# Access PostgreSQL
podman-compose exec db psql -U telemed -d telemed_db
```

## 🔧 Development

### Backend Local Development
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Local Development
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## 📧 Email Notifications

Configure SMTP settings in `.env`:
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@telemed.com
```

## 📹 Video Provider Configuration

### Twilio
```env
VIDEO_PROVIDER=twilio
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_API_KEY=your_api_key
TWILIO_API_SECRET=your_api_secret
```

### Agora
```env
VIDEO_PROVIDER=agora
AGORA_APP_ID=your_app_id
AGORA_APP_CERTIFICATE=your_app_certificate
```

## 🔄 No-Show Mitigation Strategy

1. **Automated Reminders**: 
   - 24 hours before appointment
   - 2 hours before appointment

2. **Attendance Confirmation**:
   - Patients can confirm attendance up to 2 hours before
   - Countdown timer on appointment page

3. **Status Tracking**:
   - `booked` → `confirmed` → `completed`
   - Mark as `no_show` if patient doesn't join

4. **Future Enhancements**:
   - Penalty system for repeated no-shows
   - Waitlist for cancelled slots
   - SMS confirmations (Twilio integration)

## 🚀 Future Improvements

### Scalability
- **WebSocket Scaling**: Move to Redis pub/sub for multi-instance deployments
- **Database**: Read replicas for reporting queries
- **Caching**: Redis for frequently accessed data (doctor profiles, availability)
- **CDN**: Static asset delivery
- **Load Balancing**: Nginx or cloud load balancer

### Features
- **Multi-language Support**: i18n for global reach
- **Payment Integration**: Stripe/PayPal for paid consultations
- **Prescription Management**: Digital prescriptions post-consultation
- **Medical Records**: Secure patient health record storage
- **Analytics Dashboard**: Admin insights and reporting
- **Mobile Apps**: React Native for iOS/Android

### Infrastructure
- **CI/CD**: GitHub Actions for automated testing and deployment
- **Monitoring**: Prometheus + Grafana for metrics
- **Logging**: ELK stack (Elasticsearch, Logstash, Kibana)
- **Backup**: Automated database backups
- **Security**: Rate limiting, CORS configuration, security headers

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

For issues and questions, please open a GitHub issue.
