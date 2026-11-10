#!/usr/bin/env python3
"""Bounded, loopback-only load generator for the availability demonstration."""

import argparse
import statistics
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

import httpx


def request_once(url: str, rounds: int) -> tuple[int, float]:
    started = time.perf_counter()
    try:
        response = httpx.get(url, params={"deep": "true", "rounds": rounds}, timeout=30)
        return response.status_code, time.perf_counter() - started
    except httpx.HTTPError:
        return 0, time.perf_counter() - started


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8000/api/health")
    parser.add_argument("--requests", type=int, default=40, choices=range(1, 201))
    parser.add_argument("--concurrency", type=int, default=8, choices=range(1, 33))
    parser.add_argument("--rounds", type=int, default=1_000_000, choices=range(1, 5_000_001))
    args = parser.parse_args()
    if urlparse(args.url).hostname not in {"127.0.0.1", "::1", "localhost"}:
        parser.error("This training script only sends traffic to loopback hosts")

    results: list[tuple[int, float]] = []
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [pool.submit(request_once, args.url, args.rounds) for _ in range(args.requests)]
        for future in as_completed(futures):
            results.append(future.result())
    latencies = [latency for _, latency in results]
    failures = sum(status != 200 for status, _ in results)
    print(
        f"requests={len(results)} failures={failures} "
        f"median={statistics.median(latencies):.2f}s max={max(latencies):.2f}s"
    )


if __name__ == "__main__":
    main()
