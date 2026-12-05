# AegisTrust AI
Local AI security research MVP. Synthetic read-only resources only. No production identity or general-purpose agent execution.

## Quick start (Ubuntu WSL)
Install uv, Git, VS Code and optionally Ollama using official links below.
```bash
uv sync
uv run python train.py --smoke
uv run python -m pytest -q
uv run python benchmark.py
```
For actual public-dataset training run `uv run python train.py`; for optional transformer research run `uv sync --extra deep` then `uv run python deep.py`. Verify dataset licensing, labels, revision and near-duplicate overlap first. Smoke metrics are not research results. Transformer is offline evaluation only.

Generate local tokens in the API terminal:
```bash
export TOKEN_EMPLOYEE=$(openssl rand -hex 24)
export TOKEN_FINANCE=$(openssl rand -hex 24)
export TOKEN_HR=$(openssl rand -hex 24)
export TOKEN_SECURITY=$(openssl rand -hex 24)
uv run uvicorn api:app --host 127.0.0.1 --port 8000
```
In another terminal run `uv run streamlit run dashboard.py --server.address 127.0.0.1`. Copy the appropriate token from the API shell into the local UI (do not screenshot tokens). For investigation start Ollama and pull `qwen3:4b`. Docker is an optional API-only deployment; create .env with four generated TOKEN variables and use `docker compose up --build`. Container cannot reach host Ollama as configured. Stop host API first.

## Design
Authenticated role -> default-deny resource policy -> classifier review gate -> synthetic read-only output -> audit event. No AI output can execute tools. Regex redaction is limited to email and formatted US SSN. Audit database is local SQLite. Offline benchmark deliberately bypasses controls only in toy simulation, never through API.

## Evidence
See reports/ for generated JSON. Replace smoke reports with actual measured results, retain smoke label. Screenshots go in docs/screenshots (see guide). Do not claim external benchmark results, compliance, or production readiness.

## Sources
- https://docs.astral.sh/uv/
- https://huggingface.co/datasets/deepset/prompt-injections
- https://scikit-learn.org/stable/
- https://huggingface.co/distilbert/distilbert-base-uncased
- https://mlflow.org/
- https://fastapi.tiangolo.com/
- https://ollama.com/
- https://genai.owasp.org/
- https://atlas.mitre.org/
- https://www.nist.gov/itl/ai-risk-management-framework
- https://agentdojo.spylab.ai/

## Next milestones
Keycloak/OIDC, OPA, Presidio, LangGraph/MCP, PostgreSQL, React, external benchmark adapter and monitoring dashboard are future extensions, not implemented here.
