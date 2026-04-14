FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application and frontend
COPY backend /app/backend
COPY frontend /app/frontend

# Set Python path
ENV PYTHONPATH=/app

# Railway provides the PORT environment variable. We do NOT set it here.

# Use shell form for CMD to allow variable expansion for the port
CMD uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT}
