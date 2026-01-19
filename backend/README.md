# Telemedicine Appointment Scheduler - Backend

FastAPI-based async backend with PostgreSQL, WebSockets, and video integration.

## Quick Start

### Local Development (without Docker)

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -e ".[dev]"
```

3. Set up environment variables:
```bash
cp ../.env.example ../.env
# Edit .env with your configuration
```

4. Run database migrations:
```bash
alembic upgrade head
```

5. Seed demo data (optional):
```bash
python scripts/seed_data.py
```

6. Start server:
```bash
uvicorn app.main:app --reload
```

API will be available at http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### With Podman

```bash
cd ..
podman-compose up --build
```

## Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one version
alembic downgrade -1
```

## Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py
```

## Code Quality

```bash
# Format code
black app/ tests/
isort app/ tests/

# Lint
ruff app/ tests/
```

## API Endpoints

See full API documentation at `/docs` when server is running.

### Key endpoints:
- `POST /auth/register` - Register user
- `POST /auth/login` - Login
- `GET /users/me` - Current user
- `GET /doctors` - Search doctors
- `POST /appointments` - Book appointment
- `POST /video/token` - Get video token
- `WS /ws/doctor/{id}` - Doctor WebSocket
- `WS /ws/patient/{id}` - Patient WebSocket
