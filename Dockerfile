FROM node:24-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg python3-venv ca-certificates && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/yit
ENV PATH="/opt/yit/bin:${PATH}"
RUN pip install --no-cache-dir flask gunicorn 'yt-dlp[default]'
WORKDIR /app
COPY web.py server.py ./
USER node
CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 4 --timeout 960 web:app"]
