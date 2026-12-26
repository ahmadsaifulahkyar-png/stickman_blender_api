FROM python:3.11-slim

RUN apt-get update && apt-get install -y blender libegl1 libgl1 libxkbcommon0 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .
RUN pip install --no-cache-dir flask gunicorn

CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-10000} app:app"]