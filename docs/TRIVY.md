# Trivy before/after workflow

Trivy covers dependency vulnerabilities, leaked-secret patterns, container image
packages, and Docker/configuration mistakes. It does **not** replace the
application tests for SQL injection, BOLA, resource exhaustion, or prompt
injection.

## Vulnerable baseline

```bash
docker build -t unsafe-llm-demo:vulnerable .
./scripts/trivy_scan.sh vulnerable unsafe-llm-demo:vulnerable
```

## Fixed solution

```bash
docker build -t unsafe-llm-demo:fixed .
./scripts/trivy_scan.sh fixed unsafe-llm-demo:fixed
```

JSON output is written to the ignored `reports/` directory. Compare counts with:

```bash
jq '[.Results[]?.Vulnerabilities[]? | select(.Severity == "HIGH" or .Severity == "CRITICAL")] | length' reports/*-image.json
```

Some package CVEs depend on the scan date and upstream distribution metadata, so
the workshop should compare actual reports rather than promise a fixed count.
Never silence findings without a documented expiry and owner.
