# Use official Python slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install Node.js and system dependencies required for canvas compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs \
    npm \
    build-essential \
    libcairo2-dev \
    libpango1.0-dev \
    libjpeg-dev \
    libgif-dev \
    librsvg2-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir fastapi uvicorn jinja2 pillow

# Copy package configuration and install npm dependencies for MindAR compiler
COPY package*.json ./
RUN npm install --omit=dev

# Copy project files
COPY index.html .
COPY app.py .
COPY build_targets.js .
COPY mindar_src/ ./mindar_src/
COPY request_logging_db.py .
COPY request_log_report.py .
COPY static/ ./static/

ENV AR_PATH=/content
EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]