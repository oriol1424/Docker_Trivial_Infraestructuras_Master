# 1. IMAGEN BASE
FROM python:3.11-alpine3.18
WORKDIR /app
RUN apk update && \
    apk add --no-cache \
        gcc \
        musl-dev \
        postgresql-dev \
        libpq \
        curl \
        ca-certificates \
    && rm -rf /var/cache/apk/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY quiz_logic /app/quiz_logic/
COPY app_main.py .
EXPOSE 8501
CMD ["streamlit", "run", "app_main.py", "--server.port=8501", "--server.address=0.0.0.0"]