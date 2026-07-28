# Use official Python slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies
RUN pip install --no-cache-dir fastapi uvicorn jinja2

# Copy project files
COPY index.html .
COPY app.py .
COPY request_logging_db.py .
COPY request_log_report.py .
COPY static/ ./static/


# Expose the port the app runs on
EXPOSE 8000
ENV AR_PATH=/content


# Run the app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
