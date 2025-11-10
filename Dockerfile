FROM python:3.11-slim

LABEL maintainer="Computer Vision Detection"
LABEL description="Person and Text Detection Pipeline using YOLOv5 and EasyOCR"

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    wget \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy application files
COPY . .

# Create output directories
RUN mkdir -p output/output_images && \
    mkdir -p output/json_results && \
    mkdir -p output/test_reports

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV DEVICE=cpu

# Run detection pipeline by default
CMD ["python", "run_detection.py"]

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import yolov5; import easyocr; print('OK')" || exit 1
