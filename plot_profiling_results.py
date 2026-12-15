
import csv
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

RESULTS = Path("results")
PLOTS = Path("plots")
PLOTS.mkdir(exist_ok=True)

block_sizes = [64, 128, 256, 512]
records = []

for block in block_sizes:
    path = RESULTS / f"ncu_{block}.csv"

    with path.open() as f:
        lines = [
            line for line in f
            if not line.startswith("==")
        ]

    metrics = {
        row["Metric Name"]: row["Metric Value"]
        for row in csv.DictReader(lines)
        if row.get("Metric Name")
    }

    records.append({
        "block_size": block,
        "theoretical_occupancy": float(
            metrics["Theoretical Occupancy"]
        ),
        "achieved_occupancy": float(
            metrics["Achieved Occupancy"]
        ),
        "active_warps": float(
            metrics["Achieved Active Warps Per SM"]
        ),
        "memory_throughput": float(
            metrics["Memory Throughput"]
        ),
        "compute_throughput": float(
            metrics["Compute (SM) Throughput"]
        ),
        "registers_per_thread": int(
            metrics["Registers Per Thread"]
        )
    })

with (RESULTS / "profiling_summary.csv").open("w") as f:
    writer = csv.DictWriter(
        f, fieldnames=list(records[0])
    )
    writer.writeheader()
    writer.writerows(records)

x = np.arange(len(block_sizes))
width = 0.35

def values(key):
    return [r[key] for r in records]

def finish(filename, ylabel, title):
    plt.xticks(x, block_sizes)
    plt.xlabel("Threads per Block")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig(PLOTS / filename, dpi=300)
    plt.close()

# Figure 1: Theoretical vs. achieved occupancy
plt.figure(figsize=(8, 5))

plt.bar(
    x - width / 2,
    values("theoretical_occupancy"),
    width,
    label="Theoretical"
)

plt.bar(
    x + width / 2,
    values("achieved_occupancy"),
    width,
    label="Achieved"
)

plt.ylim(0, 110)
plt.legend()

finish(
    "measured_gpu_occupancy.png",
    "Occupancy (%)",
    "Theoretical vs. Achieved GPU Occupancy"
)

# Figure 2: Compute and memory utilization
plt.figure(figsize=(8, 5))

plt.bar(
    x - width / 2,
    values("memory_throughput"),
    width,
    label="Memory Throughput"
)

plt.bar(
    x + width / 2,
    values("compute_throughput"),
    width,
    label="Compute Throughput"
)

plt.ylim(0, 110)
plt.legend()

finish(
    "gpu_resource_utilization.png",
    "Throughput (% of Peak)",
    "GPU Memory and Compute Utilization"
)

# Figure 3: Achieved active warps
plt.figure(figsize=(8, 5))

plt.bar(x, values("active_warps"))

plt.axhline(
    48,
    linestyle="--",
    label="Architectural Maximum"
)

plt.ylim(0, 52)
plt.legend()

finish(
    "gpu_active_warps.png",
    "Active Warps per SM",
    "Achieved Active Warps per SM"
)

print("Profiling summary and plots generated.")
