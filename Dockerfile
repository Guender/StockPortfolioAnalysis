# Use an official Python image (use 3.11 for OpenBB compatibility)
FROM python:3.11-slim

# Set work directory
WORKDIR /app

# Install system dependencies (if needed)
RUN apt-get update && apt-get install -y build-essential

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Install OpenBB extensions (if needed)
# You may need to run OpenBB CLI commands in the container after build

# Copy the rest of your code
COPY . .

# Set environment variables (optional)
ENV PYTHONUNBUFFERED=1

# Default command: run your analysis script
CMD ["python", "-m", "analysis.run_agent"]