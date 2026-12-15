
import csv
import statistics
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
PLOTS = ROOT / "plots"
PLOTS.mkdir(exist_ok=True)

groups = defaultdict(list)

with open(RESULTS / "crypto_integrity.csv") as f:
    for row in csv.DictReader(f):
        assert int(row["valid"]) == 1
        groups[int(row["threads"])].append(
            float(row["seconds"])
        )

threads = sorted(groups)
baseline = statistics.median(groups[1])

summary = []

for t in threads:
    samples = groups[t]
    median = statistics.median(samples)
    speedup = baseline / median

    summary.append({
        "threads": t,
        "median_seconds": median,
        "std_seconds": statistics.stdev(samples),
        "throughput_mib_s": 256 / median,
        "speedup": speedup,
        "efficiency_percent": 100 * speedup / t
    })

with open(
    RESULTS / "crypto_integrity_summary.csv",
    "w",
    newline=""
) as f:
    writer = csv.DictWriter(
        f, fieldnames=list(summary[0])
    )
    writer.writeheader()
    writer.writerows(summary)

def values(key):
    return [r[key] for r in summary]

def finish(filename, ylabel, title):
    plt.xlabel("OpenMP Threads")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.xticks(threads)
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(PLOTS / filename, dpi=300)
    plt.close()

# Execution time
plt.figure(figsize=(8, 5))
plt.errorbar(
    threads,
    [v * 1000 for v in values("median_seconds")],
    yerr=[v * 1000 for v in values("std_seconds")],
    marker="o",
    capsize=5
)
finish(
    "crypto_integrity_time.png",
    "Execution Time (ms)",
    "Parallel SHA-256 Execution Time"
)

# Speedup
plt.figure(figsize=(8, 5))
plt.plot(
    threads, values("speedup"),
    marker="o", label="Measured"
)
plt.plot(
    threads, threads,
    "--", label="Ideal"
)
plt.legend()
finish(
    "crypto_integrity_speedup.png",
    "Speedup",
    "Parallel SHA-256 Speedup"
)

# Efficiency
plt.figure(figsize=(8, 5))
plt.plot(
    threads,
    values("efficiency_percent"),
    marker="o"
)
plt.axhline(100, linestyle="--")
finish(
    "crypto_integrity_efficiency.png",
    "Parallel Efficiency (%)",
    "Parallel SHA-256 Efficiency"
)

# Throughput
plt.figure(figsize=(8, 5))
plt.bar(
    [str(t) for t in threads],
    values("throughput_mib_s")
)
plt.xlabel("OpenMP Threads")
plt.ylabel("Throughput (MiB/s)")
plt.title("Parallel SHA-256 Data Throughput")
plt.grid(axis="y", alpha=0.25)
plt.tight_layout()
plt.savefig(
    PLOTS / "crypto_integrity_throughput.png",
    dpi=300
)
plt.close()

print("Cryptographic summary and four plots generated.")
