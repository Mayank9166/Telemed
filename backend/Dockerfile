FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy only dependency files first (for better caching)
COPY pyproject.toml ./

# Create minimal src structure for editable install
RUN mkdir -p src/app && touch src/app/__init__.py

# Install Python dependencies (cached unless pyproject.toml changes)
RUN pip install --default-timeout=100 --retries 5 --no-cache-dir -e ".[dev]"

# Now copy all application code
COPY src ./src

# Expose port
EXPOSE 8000

# Health check using curl
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
