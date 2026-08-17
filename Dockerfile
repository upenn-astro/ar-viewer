# Use official Python slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies (Pillow required for target image aspect-ratio detection)
RUN pip install --no-cache-dir fastapi uvicorn jinja2 Pillow

# Copy project files
COPY index.html .
COPY app.py .
COPY request_logging_db.py .
COPY request_log_report.py .
COPY static/ ./static/

# Set default content pack environment variable and expose port
ENV AR_PATH=/content
EXPOSE 8000

# Run FastAPI app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]