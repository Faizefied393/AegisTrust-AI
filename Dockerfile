FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir fastapi uvicorn scikit-learn numpy joblib httpx prometheus-client
COPY api.py security.py ./
RUN useradd -m lab && chown lab /app
USER lab
CMD ["uvicorn","api:app","--host","0.0.0.0","--port","8000"]
