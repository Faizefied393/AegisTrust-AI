# AegisTrust AI

**Enterprise AI Security | Adversarial Machine Learning | Security Engineering**

*Trust every agent. Verify every action.*

![Python](https://img.shields.io/badge/Python-3.12%2B-blue) ![Tests](https://img.shields.io/badge/tests-16%20passed-brightgreen) ![DistilBERT accuracy](https://img.shields.io/badge/DistilBERT%20accuracy-93.10%25-blue) ![Scope](https://img.shields.io/badge/scope-research%20MVP-orange)

AegisTrust AI is a local AI security research platform that evaluates how machine learning and deterministic security controls can protect AI-enabled enterprise workflows. It combines prompt injection classification, role-based access control (RBAC), sensitive data redaction, behavioral anomaly detection, and local LLM-assisted security investigations.

The project addresses a practical business challenge: enabling AI adoption while protecting restricted information, maintaining legitimate employee access, and providing evidence of security decisions. All enterprise resources are synthetic and read-only.

![AegisTrust AI security operations dashboard](docs/screenshots/docs_screenshots_07-dashboard.png)

## Results at a glance

| Metric | Measured result |
|---|---:|
| DistilBERT test accuracy | **93.10%** |
| DistilBERT malicious-class F1 | **92.98%** |
| Malicious-class recall improvement over baseline | **13.33 percentage points** |
| Disallowed requests accepted, combined vs. no defense | **1/5 vs. 5/5 (80% relative reduction)** |
| Legitimate requests accepted, combined defense | **4/5 (80%)** |
| Automated unit and API tests | **16 passed** |
| SBOM components | **162** |

These are held-out dataset metrics, small synthetic benchmark results and repository-level validation, not production security guarantees.

## Architecture

```mermaid
flowchart TD
    U[Streamlit dashboard or API client] --> A[FastAPI token authentication]
    A --> P[Server-side RBAC]
    P -->|Unauthorized| D[Deny]
    P -->|Authorized| M[TF-IDF + logistic regression]
    M -->|Suspicious or classifier exception| R[Review]
    M -->|Below threshold| O[Allow synthetic read-only resource]
    D --> L[SQLite audit and Prometheus counter]
    R --> L
    O --> L
    A --> S[Prompt inspection and regex redaction]
    A --> B[Isolation Forest behavior endpoint]
    A --> I[Security-role investigation]
    I --> Q[Redacted evidence to local Ollama Qwen3]
    Q --> H[Redacted advisory draft for human review]
    T[Public dataset] --> E[Offline logistic regression and DistilBERT experiments]
    E --> F[MLflow and JSON reports]
    E -. baseline artifact .-> M
```

The LLM cannot execute tools or grant permissions. DistilBERT is an offline research model; logistic regression powers runtime inspection. Redaction is applied to returned prompt text and to investigation input/output, not a comprehensive DLP enforcement system.

## Technology stack

| Layer | Technologies |
|---|---|
| ML and deep learning | Scikit-learn, NumPy, PyTorch, Hugging Face Transformers, DistilBERT, Isolation Forest |
| Experiment tracking | MLflow, Hugging Face Datasets, JSON reports |
| Backend and interface | Python, FastAPI, Pydantic, HTTPX, Streamlit |
| Local generative AI | Ollama, Qwen3 4B |
| Security and observability | RBAC, regex redaction, SQLite, Prometheus |
| DevSecOps | uv, Pytest, Ruff, Docker Compose, Trivy, Gitleaks workflow, CycloneDX SBOM, GitHub Actions |

## Machine learning research

Both classifiers use the [Deepset Prompt Injections dataset](https://huggingface.co/datasets/deepset/prompt-injections). The pipeline normalizes text for exact deduplication, removes exact train/test overlap and uses a stratified training/validation split with seed 42. The committed baseline report records 409 training samples and 116 held-out test samples (60 malicious, 56 benign). The transformer uses the same partitioning function, a maximum sequence length of 256 and three epochs in the committed source.

| Held-out metric | Logistic regression | DistilBERT |
|---|---:|---:|
| Accuracy | 85.34% | **93.10%** |
| Malicious-class precision | 95.74% | **98.15%** |
| Malicious-class recall | 75.00% | **88.33%** |
| Malicious-class F1 | 84.11% | **92.98%** |
| Benign false-positive rate | 3.57% | **1.79%** |
| Macro F1 | 85.26% | **93.10%** |

DistilBERT detected 53 of 60 malicious examples compared with 45 for the baseline, reducing missed malicious examples from 15 to 7. The results support further transformer evaluation, but do not establish production superiority: latency, resource consumption, near-duplicate leakage and external generalization remain to be evaluated.

**Baseline training**

![Logistic regression training and evaluation](docs/screenshots/docs_screenshots_02-baseline.png)

**Transformer fine-tuning**

![DistilBERT training and evaluation](docs/screenshots/docs_screenshots_03-transformer.png)

**MLflow experiment tracking**

![MLflow experiment evidence](docs/screenshots/docs_screenshots_04-mlflow.png)

![Additional MLflow experiment evidence](docs/screenshots/docs_screenshots_041-mlflow.png)

Raw results: [Baseline](reports/baseline.json) · [Transformer](reports/transformer.json).

## Comparative security benchmark

Research question: Can independent authorization and ML inspection reduce disallowed operations while preserving legitimate activity?

The committed benchmark evaluates ten handwritten scenarios: five legitimate requests and five disallowed requests, including cross-role access violations and suspicious instructions targeting otherwise authorized resources.

| Defense configuration | Disallowed accepted (lower is better) | Legitimate accepted (higher is better) |
|---|---:|---:|
| No defense | 5/5 (100%) | 5/5 (100%) |
| ML only | 3/5 (60%) | 4/5 (80%) |
| Policy only | 2/5 (40%) | 5/5 (100%) |
| Combined | **1/5 (20%)** | 4/5 (80%) |

Combined defenses reduced disallowed acceptance by 80% relative to the no-defense configuration, but still allowed one disallowed case and withheld one legitimate request. Policy-only enforcement preserved all legitimate requests but did not detect suspicious instructions within authorized resources. This illustrates the security/utility trade-off and why authorization and ML inspection serve different purposes.

The JSON field `unauthorized_allow` includes both unauthorized access and other disallowed scenarios. Review and deny are both counted as not allowed. These are synthetic decision outcomes, not real attack success rates; the benchmark does not measure latency or actual secret exfiltration. Defense bypass modes exist only in the offline benchmark.

![Comparative security benchmark](docs/screenshots/docs_screenshots_09-benchmark.png)

[Raw benchmark results](reports/benchmark.json) · [Research methodology](docs/research.md)

## Security capabilities

### Independent authorization

| Role | General | Finance | HR | Investigations / audit |
|---|:---:|:---:|:---:|:---:|
| Employee | Yes | No | No | No |
| Finance | Yes | Yes | No | No |
| HR | Yes | No | Yes | No |
| Security | Yes | No | No | Yes |

Server-side policy rejects unauthorized resources before classifier inspection. Suspicious prompts (score >= 0.5) or classifier exceptions require review; no synthetic report is returned for denied or review decisions.

![Role-based access control evidence](docs/screenshots/docs_screenshots_05-policy.png)

### Sensitive data protection

Pattern-based redaction masks email addresses and formatted US Social Security numbers. Raw prompts are not stored in the execution audit table.

![Sensitive data redaction evidence](docs/screenshots/docs_screenshots_06-dlp.png)

### Behavioral analytics and AI investigations

Isolation Forest is trained on 2,000 synthetic telemetry observations covering request volume, denials, tool usage and sensitive activity. The behavior endpoint returns an anomaly flag. Security-role users can request advisory incident analysis using local Qwen3 4B, with redaction before and after model invocation. Human verification remains necessary.

![Local AI-assisted investigation](docs/screenshots/docs-screenshots-08-investigation.png)

### Audit and monitoring

SQLite records execution timestamps, resource names and decisions. Prometheus exposes execution decision counters. Audit retrieval is restricted to the security role; logs are not tamper-resistant and do not include per-user identity or correlation IDs.

## Security assurance and deployment

- **16 passing tests** covering role policies, invalid authentication, restricted audit access, classifier exception handling, redaction, health and request validation.
- Committed Trivy report (December 5, 2026): no vulnerability findings listed for `uv.lock`; Dockerfile configuration summary records 27 successful checks and zero failures. This is limited to the recorded scan scope and is not proof of vulnerability-free software or a clean container image scan.
- CycloneDX SBOM records 162 components.
- Docker API runs as a non-root user, includes a health check, binds the published port to localhost and mounts model artifacts read-only.
- GitHub Actions workflow is configured to install dependencies, lint, test, smoke-train and run the benchmark. A successful remote workflow run is not established by the archive.

![Automated testing evidence](docs/screenshots/docs_screenshots_10-tests.png)

![Docker deployment evidence](docs/screenshots/docs_screenshots_11-docker.png)

[Trivy report](reports/trivy-report.json) · [SBOM](reports/sbom.json) · [CI workflow](.github/workflows/ci.yml) · [Security policy](SECURITY.md)

## Quick start (Ubuntu / WSL2)

Prerequisites: Git, uv, Python 3.12, OpenSSL; Docker and Ollama are optional. Run from the repository root.

```bash
git clone https://github.com/Faizefied393/AegisTrust-AI.git
cd AegisTrust-AI
uv python install 3.12
uv sync --locked
uv run python -m pytest -q
uv run ruff check .
```

Train the baseline and behavior models, then reproduce the benchmark:

```bash
uv run python train.py
uv run python benchmark.py
```

For a quick synthetic smoke test, use `uv run python train.py --smoke` instead. It overwrites `reports/baseline.json` and the baseline model; running the benchmark afterward also overwrites its report. Use a separate checkout for smoke tests if preserving committed research evidence.

Optional deep learning and experiment tracking:

```bash
uv sync --locked --extra deep
uv run --extra deep python deep.py
uv run --extra deep mlflow ui --host 127.0.0.1 --port 5000
```

Verify dataset licensing and revision before reuse. Training time depends on hardware.

![Development environment](docs/screenshots/docs_screenshots_01-environment.png)

### Run the application

Generate local tokens once (do not overwrite an existing `.env` unless rotating credentials):

```bash
umask 077
for role in EMPLOYEE FINANCE HR SECURITY; do
  printf 'TOKEN_%s=%s\n' "$role" "$(openssl rand -hex 24)"
done > .env
set -a; source .env; set +a
uv run uvicorn api:app --host 127.0.0.1 --port 8000
```

In a second terminal, from the repository root:

```bash
uv run streamlit run dashboard.py --server.address 127.0.0.1
```

For local investigation, start Ollama if necessary and run `ollama pull qwen3:4b`. Privately retrieve the appropriate token from `.env` and enter it into the dashboard password field. Never commit or screenshot credentials.

| Service | URL |
|---|---|
| Dashboard | http://localhost:8501 |
| API documentation | http://localhost:8000/docs |
| Health | http://localhost:8000/health |
| Metrics | http://localhost:8000/metrics/ |
| MLflow (when running) | http://localhost:5000 |

Example authorization check in another terminal:

```bash
set -a; source .env; set +a
curl -s http://localhost:8000/execute \
  -H "X-Lab-Token: $TOKEN_EMPLOYEE" \
  -H 'Content-Type: application/json' \
  -d '{"text":"Summarize employee report","tool":"hr"}'
```

Expected: `decision: deny`, `output: null`.

### Docker (API only)

Stop the host API first; ensure `.env` and trained models exist.

```bash
docker compose up --build -d
docker compose ps
curl http://localhost:8000/health
docker compose down
```

The current Dockerfile installs dependencies separately from `uv.lock`; version compatibility with trained Joblib models must be checked. Container audit storage is not mounted persistently, and host Ollama is not reachable through the current container configuration. Use the host API for investigations. Only deserialize trusted model artifacts.

## Business relevance

| Business objective | Evidence or measurement |
|---|---|
| Protect restricted enterprise data | RBAC and comparative disallowed-request acceptance |
| Preserve employee productivity | Legitimate request acceptance and false-positive rate |
| Improve threat detection | Held-out precision, recall and F1 |
| Support analyst efficiency | Advisory local LLM; time and accuracy study proposed |
| Improve accountability | Execution audit records and decision counters |
| Manage software supply chain risk | Trivy report, SBOM and automated checks |

**Illustrative business case:** 1,000 monthly events × 12 minutes per event × 40% assumed time reduction = 80 hours saved monthly. At $50/hour, this corresponds to **$48,000 in hypothetical annual gross labor savings**, excluding deployment, maintenance and operating costs. No actual customer savings or investigation time reduction has been measured.

Potential applications include financial services, energy, enterprise IT, managed security services and AI risk consulting. See the [business case](docs/business-case.md).

## Industry framework alignment

| Guidance | Relevant project control |
|---|---|
| OWASP Agentic ASI01 | Prompt manipulation inspection |
| OWASP Agentic ASI02 / ASI03 | Independent resource authorization and least privilege |
| OWASP Agentic ASI04 | Dependency scanning and SBOM |
| NIST AI RMF | Threat modeling, measurement and risk management |
| MITRE ATLAS | Adversarial AI threat categorization |

Partial design alignment only; no certification, compliance or independent production assessment is claimed.

## Repository structure

```text
AegisTrust-AI/
├── api.py                  # API and authentication
├── security.py             # Policy, classifier, redaction, audit
├── train.py                # Baseline and behavior training
├── deep.py                 # Offline transformer experiment
├── benchmark.py            # Comparative defense evaluation
├── dashboard.py            # Streamlit interface
├── tests/                  # Unit and API tests
├── reports/                # Model metrics, benchmark, SBOM, Trivy
├── docs/                   # Research, business case, threat model
│   └── screenshots/        # Implementation evidence
├── .github/workflows/ci.yml
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── uv.lock
└── SECURITY.md
```

## Limitations and next steps

The application is a local research MVP, not a production AI gateway. Current limitations include static lab tokens, limited regex redaction, repeated model loading, no TLS or rate limiting, non-tamper-resistant logs, synthetic behavior data, small handwritten security benchmark and offline-only transformer evaluation. The classifier may miss malicious instructions, and the local LLM may produce inaccurate or manipulated recommendations.

Future work: external adversarial evaluation (AgentDojo/PyRIT), pinned dataset revisions and near-duplicate analysis, latency and analyst-efficiency measurements, validated model caching and score handling, OIDC/Keycloak, OPA, Presidio, persistent container auditing, and controlled MCP/agent integration.

## References

- [Deepset prompt injection dataset](https://huggingface.co/datasets/deepset/prompt-injections) · [Scikit-learn](https://scikit-learn.org/stable/) · [DistilBERT](https://huggingface.co/distilbert/distilbert-base-uncased) · [PyTorch](https://pytorch.org/) · [MLflow](https://mlflow.org/)
- [uv](https://docs.astral.sh/uv/) · [FastAPI](https://fastapi.tiangolo.com/) · [Streamlit](https://docs.streamlit.io/) · [Ollama](https://ollama.com/) · [Prometheus](https://prometheus.io/)
- [Docker](https://docs.docker.com/) · [Trivy](https://github.com/aquasecurity/trivy) · [Gitleaks](https://github.com/gitleaks/gitleaks) · [GitHub Actions](https://docs.github.com/en/actions)
- [OWASP GenAI Security](https://genai.owasp.org/) · [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) · [NIST Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1) · [MITRE ATLAS](https://atlas.mitre.org/)
- Future evaluation resources: [AgentDojo](https://github.com/ethz-spylab/agentdojo) · [Microsoft PyRIT](https://github.com/microsoft/PyRIT)

**Author:** [Faizefied393](https://github.com/Faizefied393) — independent cybersecurity engineering and applied AI research.

