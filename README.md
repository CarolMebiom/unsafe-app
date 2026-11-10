# Unsafe LLM Demo

> **Training only. This application is deliberately vulnerable. Run it only on
> localhost with fake data and disposable API credentials. Never expose it to a
> network or reuse any real password.**

A small FastAPI/Jinja chat application for demonstrating how security controls
move left. All people, PII, financial data, and company information are fictional.

The workshop maps:

- confidentiality to SQL injection that discloses fake PII;
- integrity to an unauthenticated credit/debt update;
- availability to an expensive, unthrottled health check;
- agent security to prompt injection against an overprivileged LLM tool.

## Run locally with uv

```bash
cp .env.example .env
# Add a disposable OPENAI_API_KEY and/or MISTRAL_API_KEY if using a real model.
uv sync --dev
uv run python -m backend.seed --reset
uv run uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. The seeded login is
`alice@example.invalid` / `alice-password`. API docs are at
<http://127.0.0.1:8000/docs>.

## Run in Docker

```bash
docker build -t unsafe-llm-demo:workshop .
docker run --rm --name unsafe-llm-demo \
  --env-file .env -p 127.0.0.1:8000:8000 \
  -v "$PWD/data:/app/data" unsafe-llm-demo:workshop
```

The host binding is intentionally loopback-only. Reset demo state with:

```bash
uv run python -m backend.seed --reset
```

## Test and scan

```bash
uv run pytest
uv run ruff check .
./scripts/trivy_scan.sh vulnerable unsafe-llm-demo:workshop
```

See [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md) for the live stations,
[docs/REMEDIATION.md](docs/REMEDIATION.md) for fixes, and
[docs/TRIVY.md](docs/TRIVY.md) for the scan workflow.

`workshop-vulnerable` preserves exploit characterization tests that succeed.
`workshop-fixed` contains remediations while preserving normal functionality.
