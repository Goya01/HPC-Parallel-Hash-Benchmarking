
import csv
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent

# Cryptographic latency comparison

with open(ROOT / "results/digest_baseline.csv") as f:
    digest = list(csv.DictReader(f))

with open(ROOT / "results/kdf_results.csv") as f:
    kdfs = list(csv.DictReader(f))

labels = ["SHA-256"]
times = [float(digest[0]["median_seconds"])]

for row in kdfs:
    labels.append(
        f'{row["algorithm"]}\n{row["cost_parameter"]}'
    )
    times.append(float(row["median_seconds"]))

plt.figure(figsize=(12, 6))
plt.bar(labels, times)
plt.yscale("log")
plt.ylabel("Median latency (seconds)")
plt.title("Cryptographic Digest and KDF Latency")
plt.xticks(rotation=35, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    ROOT / "plots/cryptographic_comparison.png",
    dpi=300
)

plt.close()

# GPU theoretical occupancy upper bound

with open(ROOT / "results/gpu_occupancy.csv") as f:
    rows = list(csv.DictReader(f))

blocks = [r["block_size"] for r in rows]

occupancy = [
    float(r["occupancy_upper_bound_percent"])
    for r in rows
]

plt.figure(figsize=(8, 5))
plt.bar(blocks, occupancy)
plt.xlabel("Threads per block")
plt.ylabel("Occupancy upper bound (%)")
plt.title("Theoretical GPU Occupancy Upper Bound")
plt.ylim(0, 110)
plt.grid(axis="y", alpha=0.3)

for i, value in enumerate(occupancy):
    plt.text(
        i, value + 2,
        f"{value:.1f}%",
        ha="center"
    )

plt.tight_layout()

plt.savefig(
    ROOT / "plots/gpu_occupancy.png",
    dpi=300
)

plt.close()

print("Generated 2 additional performance graphs.")
