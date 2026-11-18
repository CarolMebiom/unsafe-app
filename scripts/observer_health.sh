#!/bin/sh
set -eu

while true; do
    echo "Checking health..."
  curl -s http://127.0.0.1:8000/api/health
  echo
  sleep 1
done