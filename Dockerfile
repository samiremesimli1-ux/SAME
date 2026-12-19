FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend /app/backend
COPY frontend/dist /app/frontend/dist
COPY .env.example /app/.env.example
RUN useradd -m -u 10001 sunbul && mkdir /app/data && chown -R sunbul:sunbul /app/data /home/sunbul
USER sunbul
ENV SUNBUL_DATA=/app/data HOST=0.0.0.0 PORT=8000 ASR_DEVICE=cpu ASR_COMPUTE=int8 HF_HOME=/app/data/models
EXPOSE 8000
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","8000","--workers","1"]
