FROM python:3.9-slim as builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Final stage
FROM python:3.9-slim

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.9/site-packages /usr/local/lib/python3.9/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY . .

# Environment variable to be set by K8s or Docker Compose
ENV SERVICE_NAME=edge-service

# Expose port
EXPOSE 8000

# Default command (overridden by K8s)
CMD ["uvicorn", "edge_service:app", "--host", "0.0.0.0", "--port", "8000"]
