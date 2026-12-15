
import cupy as cp
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

props = cp.cuda.runtime.getDeviceProperties(0)

max_threads = props["maxThreadsPerMultiProcessor"]
warp_size = props["warpSize"]
max_warps = max_threads // warp_size

# Architectural limit for compute capability 8.6
assert (props["major"], props["minor"]) == (8, 6)
max_blocks = 16

block_sizes = [64, 128, 256, 512]

output = ROOT / "results" / "gpu_occupancy.csv"

with open(output, "w", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "block_size",
        "resident_blocks_upper_bound",
        "active_warps_upper_bound",
        "max_warps",
        "occupancy_upper_bound_percent"
    ])

    for threads in block_sizes:

        blocks = min(
            max_blocks,
            max_threads // threads
        )

        active_warps = blocks * (threads // warp_size)

        occupancy = 100 * active_warps / max_warps

        writer.writerow([
            threads,
            blocks,
            active_warps,
            max_warps,
            occupancy
        ])

        print(
            f"Block size: {threads:4d} | "
            f"Blocks/SM: {blocks:2d} | "
            f"Warps: {active_warps:2d} | "
            f"Occupancy upper bound: {occupancy:.2f}%"
        )

print(f"\nResults saved to: {output}")
