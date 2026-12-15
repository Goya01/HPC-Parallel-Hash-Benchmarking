
from mpi4py import MPI
import numpy as np
import statistics
import csv
from pathlib import Path

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

ROOT = Path(__file__).resolve().parent.parent

# Fixed synthetic numerical experiments
tasks = [
    (2**power, repetition)
    for power in (18, 19, 20, 21, 22)
    for repetition in range(8)
]

def experiment(task):
    n, repetition = task

    x = np.arange(n, dtype=np.float64)
    x = x / n

    for _ in range(12):
        x = np.sin(x) + np.cos(x)

    return float(np.sum(x))

local_tasks = tasks[rank::size]

times = []
checksums = []

for _ in range(3):

    comm.Barrier()
    start = MPI.Wtime()

    local_results = [
        experiment(task)
        for task in local_tasks
    ]

    total = comm.reduce(
        sum(local_results),
        op=MPI.SUM,
        root=0
    )

    elapsed = MPI.Wtime() - start

    maximum = comm.reduce(
        elapsed,
        op=MPI.MAX,
        root=0
    )

    if rank == 0:
        times.append(maximum)
        checksums.append(total)

if rank == 0:

    median = statistics.median(times)

    output = ROOT / "results/mpi_results.csv"
    output.parent.mkdir(exist_ok=True)

    with open(output, "a", newline="") as f:

        writer = csv.writer(f)

        if f.tell() == 0:
            writer.writerow([
                "processes",
                "tasks",
                "median_seconds",
                "checksum"
            ])

        writer.writerow([
            size,
            len(tasks),
            median,
            checksums[0]
        ])

    print(
        f"Processes={size} | "
        f"Tasks={len(tasks)} | "
        f"Median={median:.6f} s | "
        f"Checksum={checksums[0]:.6f}"
    )
