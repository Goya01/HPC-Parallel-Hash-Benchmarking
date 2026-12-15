
import hashlib
import statistics
import time
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEST_DATA = b"synthetic-benchmark-fixture"

samples = []

for _ in range(101):
    start = time.perf_counter_ns()
    digest = hashlib.sha256(TEST_DATA).digest()
    end = time.perf_counter_ns()

    samples.append((end - start) / 1e9)

median = statistics.median(samples)

output = ROOT / "results" / "digest_baseline.csv"

with open(output, "w", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "algorithm",
        "median_seconds",
        "samples"
    ])

    writer.writerow([
        "SHA256",
        median,
        len(samples)
    ])

print("Algorithm: SHA-256")
print(f"Median latency: {median:.9f} seconds")
print(f"Samples: {len(samples)}")
print(f"Digest: {digest.hex()}")
print(f"Results saved to: {output}")
