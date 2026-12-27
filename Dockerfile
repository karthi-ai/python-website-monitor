
# Use an official lightweight Python image
FROM python:3.14-slim

# Set the working directory inside the container
WORKDIR /app

# Copy dependency file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY check.py .
COPY sites.txt .

# Start the monitoring application
CMD ["python", "check.py"]
