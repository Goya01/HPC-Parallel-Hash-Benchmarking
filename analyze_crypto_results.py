
import csv
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
PLOTS = ROOT / "plots"
PLOTS.mkdir(exist_ok=True)

with open(RESULTS / "digest_baseline.csv") as f:
    baseline = float(
        next(csv.DictReader(f))["median_seconds"]
    )

with open(RESULTS / "kdf_results.csv") as f:
    rows = list(csv.DictReader(f))

summary = []

for row in rows:
    latency = float(row["median_seconds"])

    summary.append({
        "algorithm": row["algorithm"],
        "cost_parameter": int(row["cost_parameter"]),
        "estimated_memory_mib": float(
            row["estimated_memory_mib"]
        ),
        "median_seconds": latency,
        "relative_latency": latency / baseline
    })

with open(
    RESULTS / "crypto_analysis.csv", "w", newline=""
) as f:
    writer = csv.DictWriter(
        f, fieldnames=list(summary[0])
    )
    writer.writeheader()
    writer.writerows(summary)

labels = ["SHA-256"] + [
    f'{r["algorithm"]}\n{r["cost_parameter"]}'
    for r in summary
]

latencies = [1.0] + [
    r["relative_latency"] for r in summary
]

plt.figure(figsize=(12, 6))
plt.bar(labels, latencies)
plt.yscale("log")
plt.ylabel("Latency Relative to SHA-256")
plt.xlabel("Algorithm and Cost Parameter")
plt.title("Relative Cryptographic Computational Cost")
plt.xticks(rotation=35, ha="right")
plt.grid(axis="y", alpha=0.25)
plt.tight_layout()
plt.savefig(
    PLOTS / "relative_crypto_cost.png", dpi=300
)
plt.close()

for row in summary:
    print(
        f'{row["algorithm"]:8s} | '
        f'Cost={row["cost_parameter"]:7d} | '
        f'Relative latency='
        f'{row["relative_latency"]:,.2f}x'
    )

print("Cryptographic analysis completed.")
