# Stage 1: Install dependencies
FROM python:3.12-slim AS builder

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 2: Runtime
FROM python:3.12-slim

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy application code and config
COPY src/ ./src/
COPY config/ ./config/

EXPOSE 8080

# In container deployment, bind to all interfaces
ENV DEVUI_HOST=0.0.0.0
ENV DEVUI_PORT=8080

ENTRYPOINT ["python", "src/main.py"]
