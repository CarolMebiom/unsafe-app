#!/bin/sh
set -eu

label="${1:-scan}"
image="${2:-}"
mkdir -p reports

if ! command -v trivy >/dev/null 2>&1; then
  echo "Trivy is required: https://trivy.dev/latest/getting-started/installation/" >&2
  exit 127
fi

trivy fs --scanners vuln,secret,misconfig --format json \
  --output "reports/${label}-filesystem.json" .

if [ -n "$image" ]; then
  trivy image --scanners vuln,secret,misconfig --format json \
    --output "reports/${label}-image.json" "$image"
fi

echo "Reports written under reports/ for label: $label"
