FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Europe/Minsk
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY redgroom_bot ./redgroom_bot
COPY config.json ./
RUN python -m redgroom_bot.main --check
ENV DB_PATH=/app/state/redgroom.db HTTP_HOST=0.0.0.0 HTTP_PORT=8826
RUN useradd -m bot && mkdir -p /app/state && chown bot /app/state
USER bot
EXPOSE 8826
CMD ["python", "-m", "redgroom_bot.main"]
