FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src src
COPY dashboard/index.html dashboard/index.html
COPY analytics.json results.json ./
COPY artifacts artifacts
RUN python -m src.restore
ENV OPENBLAS_NUM_THREADS=1
USER 65534
EXPOSE 8000
CMD ["sh","-c","exec uvicorn src.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
