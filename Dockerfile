FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir fastapi uvicorn scikit-learn numpy joblib httpx prometheus-client
COPY api.py security.py ./
RUN useradd -m lab && chown lab /app
USER lab
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/docs', timeout=3)" || exit 1
CMD ["uvicorn","api:app","--host","0.0.0.0","--port","8000"]
