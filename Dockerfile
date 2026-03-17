# Professional Dockerfile for Signify AI
FROM python:3.11-slim-bookworm

# Install system dependencies (ffmpeg is critical for audio processing)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Create necessary directories
RUN mkdir -p temp_audio user_history db

# Set environment variables (Placeholders - should be provided via .env or Cloud provider)
ENV ENCRYPTION_KEY=""
ENV TELEGRAM_BOT_TOKEN=""
ENV GROQ_API_KEY=""

# Start the bot
CMD ["python", "bot.py"]
