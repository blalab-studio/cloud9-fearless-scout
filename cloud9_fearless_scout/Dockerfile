FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

COPY requirements.txt /app/cloud9_fearless_scout/requirements.txt
RUN pip install --no-cache-dir -r /app/cloud9_fearless_scout/requirements.txt

COPY . /app/cloud9_fearless_scout

RUN useradd -m -u 10001 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["sh", "-c", "uvicorn cloud9_fearless_scout.server:app --host 0.0.0.0 --port ${PORT:-8000}"]
