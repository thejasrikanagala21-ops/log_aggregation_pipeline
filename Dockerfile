# Use a lightweight Python image
FROM python:3.10-slim

# Set the working directory
WORKDIR /opt/log_pipeline

# Install system dependencies required for matplotlib
RUN apt-get update && apt-get install -y libglib2.0-0 libsm6 libxext6 libxrender-dev && rm -rf /var/lib/apt/lists/*

# Copy only requirements first to cache the pip install step
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Ensure data and docs directories exist
RUN mkdir -p docs data/apache_logs data/json_logs

# Run the data generator, then the pipeline orchestrator
CMD python data_generator.py && python main.py