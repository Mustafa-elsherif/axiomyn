FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 AXIOMYN_DB=/app/data/axiomyn.db OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 app && mkdir /app/data && chown app:app /app/data
COPY axiomyn ./axiomyn
RUN python -m axiomyn.fetch_weights
ENV AXIOMYN_DINO_PATH=/app/axiomyn/weights/dinov2-small-q8.onnx
USER app
EXPOSE 8000
CMD ["sh","-c","exec uvicorn axiomyn.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
