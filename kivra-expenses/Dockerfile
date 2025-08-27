FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies for matplotlib
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libfreetype6-dev \
    libpng-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the script and data
COPY expense_analyzer.py .
COPY data/ ./data/

# Create output directory for plots
RUN mkdir -p /app/output

# Set environment variable for matplotlib backend (non-interactive)
ENV MPLBACKEND=Agg

# Run the script
CMD ["python", "expense_analyzer.py"]
