
import hashlib
import time
import csv
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOT.joinpath("results").mkdir(exist_ok=True)

TEST_DATA = b"synthetic-benchmark-fixture"
SALT = b"public-benchmark-salt"

def measure(operation):
    operation()
    times = []

    for _ in range(5):
        start = time.perf_counter()
        operation()
        times.append(time.perf_counter() - start)

    return statistics.median(times)

rows = []

for iterations in (10000, 50000, 100000, 300000, 600000):
    elapsed = measure(
        lambda: hashlib.pbkdf2_hmac(
            "sha256", TEST_DATA, SALT, iterations, dklen=32
        )
    )

    rows.append([
        "PBKDF2", iterations, 0, elapsed
    ])

for n in (1024, 4096, 16384, 32768):
    elapsed = measure(
        lambda: hashlib.scrypt(
            TEST_DATA, salt=SALT,
            n=n, r=8, p=1,
            dklen=32, maxmem=128 * 1024 * 1024
        )
    )

    memory_mib = 128 * n * 8 / (1024 ** 2)

    rows.append([
        "scrypt", n, memory_mib, elapsed
    ])

with open(ROOT / "results/kdf_results.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "algorithm", "cost_parameter",
        "estimated_memory_mib", "median_seconds"
    ])
    writer.writerows(rows)

for algorithm, cost, memory, elapsed in rows:
    print(
        f"{algorithm:8s} | Cost={cost:7d} | "
        f"Memory={memory:5.1f} MiB | "
        f"Time={elapsed:.6f} s"
    )

print("KDF benchmark completed.")
