
import csv
import subprocess
import statistics
import sys
from pathlib import Path

Path("results").mkdir(exist_ok=True)

sizes = [2**18, 2**20, 2**22, 2**24]
cpu_threads = [1, 2, 4, 8, 16]
gpu_threads = [64, 128, 256, 512]
repetitions = 3

def run(command):
    output = subprocess.check_output(
        command, text=True
    ).strip()

    return output.splitlines()[-1].split(",")

with open(
    "results/parallel_results.csv", "w", newline=""
) as f:

    writer = csv.writer(f)

    writer.writerow([
        "size", "implementation", "threads",
        "median_seconds", "throughput",
        "speedup", "efficiency",
        "checksum", "end_to_end_seconds"
    ])

    for n in sizes:

        reference = None
        baseline = None

        for threads in cpu_threads:

            samples = []

            for _ in range(repetitions):
                elapsed, checksum = run([
                    "./cpu_benchmark",
                    str(n), str(threads)
                ])

                samples.append(float(elapsed))
                checksum = int(checksum)

                if reference is None:
                    reference = checksum

                assert checksum == reference

            median = statistics.median(samples)

            if threads == 1:
                baseline = median

            speedup = baseline / median

            writer.writerow([
                n,
                "Sequential" if threads == 1 else "OpenMP",
                threads, median, n / median,
                speedup, speedup / threads,
                checksum, ""
            ])

            f.flush()

            print(
                f"CPU | N={n} | Threads={threads} | "
                f"Time={median:.8f} s"
            )

        for threads in gpu_threads:

            samples = []
            wall_samples = []

            for _ in range(repetitions):
                elapsed, checksum, wall = run([
                    sys.executable,
                    "src/cuda_benchmark.py",
                    str(n), str(threads)
                ])

                samples.append(float(elapsed))
                wall_samples.append(float(wall))

                checksum = int(checksum)

                assert checksum == reference

            median = statistics.median(samples)
            wall_median = statistics.median(wall_samples)

            writer.writerow([
                n, "CUDA", threads, median,
                n / median, baseline / median,
                "", checksum, wall_median
            ])

            f.flush()

            print(
                f"GPU | N={n} | Block={threads} | "
                f"Time={median:.8f} s"
            )

print("All parallel benchmarks completed.")
