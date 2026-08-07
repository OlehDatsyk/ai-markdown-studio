# =========================================================
# AI Markdown Studio - Dockerfile
# Multi-stage-free, slim image suitable for Render, Railway,
# Fly.io, or any container platform.
# =========================================================
FROM python:3.13-slim

# Prevent Python from writing .pyc files and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# System dependencies required by xhtml2pdf (PDF export) and Pillow-free image handling
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Ensure runtime directories exist inside the image
RUN mkdir -p data exports

EXPOSE 3003

# Render/Railway inject $PORT at runtime; default to 3003 for local `docker run`
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-3003}"]
