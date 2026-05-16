FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY parser/ ./parser/
COPY jira_client/ ./jira_client/
COPY confluence_client/ ./confluence_client/
COPY database/ ./database/
COPY cli/ ./cli/
COPY mcp-server/ ./mcp-server/
COPY web_ui/ ./web_ui/

# Create directory for requirements documents
RUN mkdir -p /app/requirements

# Set environment variables
ENV PYTHONUNBUFFERED=1
