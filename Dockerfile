
FROM node:22-slim AS frontend-build

WORKDIR /frontend

COPY frontend/package.json frontend/package-lock.json ./

RUN npm ci

COPY frontend/ ./

RUN npm run build


FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements-serve.txt .

RUN pip install --no-cache-dir -r requirements-serve.txt

COPY src/__init__.py src/features.py src/predictor.py src/

COPY app/ app/

COPY models/ models/

COPY --from=frontend-build /frontend/dist /app/frontend/dist

RUN useradd -m -u 1000 user && \
    mkdir -p logs data && \
    chown -R user /app

USER user

EXPOSE 7860

HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:${PORT:-7860}/health', timeout=3)"

CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
