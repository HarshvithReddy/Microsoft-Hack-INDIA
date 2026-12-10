FROM python:3.11-slim

WORKDIR /app

<<<<<<< HEAD
# System dependencies for PyMuPDF
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
=======
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install build dependencies for PyMuPDF and curl for health check
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    tesseract-ocr \
    docker.io \
>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

<<<<<<< HEAD
# Create data directories
RUN mkdir -p data/objects data/chroma

EXPOSE 8000

=======
# Create required runtime data storage directories
RUN mkdir -p data/objects data/chroma data/chat_uploads

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
