# HPC Parallel Benchmarking
CIIC 5019 — Final Project

This project measures password key derivation latency on a fixed public synthetic fixture (PBKDF2-HMAC-SHA256 and scrypt), and separately evaluates CPU/OpenMP, CUDA and MPI parallelism using numerical surrogate workloads. It does not implement parallel password hashing or credential recovery. GPU occupancy was not measured.

## Environment and setup
Original experiments: Ubuntu WSL2, AMD Ryzen 7 4800H (8 cores, 16 logical CPUs), NVIDIA RTX 3060 Laptop GPU (6 GiB), G++ 13.3.0, Open MPI 4.1.6, Python 3.12.3. A working NVIDIA Windows driver with WSL CUDA support is required.

From the repository root in Ubuntu WSL:

```bash
sudo apt update
sudo apt install -y build-essential openmpi-bin libopenmpi-dev python3-venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make
mkdir -p results plots
```

## Reproduce measurements
Existing CSVs are overwritten by the first two scripts. Preserve them before rerunning if needed. MPI output is appended, so remove its old CSV before a fresh run.

```bash
python src/kdf_benchmark.py
python benchmark.py
rm -f results/mpi_results.csv
for p in 1 2 4 8; do
    mpirun --bind-to none -np "$p" python src/mpi_benchmark.py
done
python plot_results.py
```

## Experiments
- CPU/CUDA: identical unsigned integer transform on synthetic arrays of sizes 2^18, 2^20, 2^22, 2^24. CPU threads: 1, 2, 4, 8, 16. CUDA threads per block: 64, 128, 256, 512. Three repetitions, median times, aggregate checksum agreement. CUDA kernel timing excludes transfers; separate wall timing includes transfers and allocation. CPU timing excludes initialization and checksum reduction. GPU efficiency is not defined using block size.
- KDF: fixed public fixture and salt, 32-byte output; five timed repetitions after warm-up. PBKDF2 iterations: 10000, 50000, 100000, 300000, 600000. scrypt N: 1024, 4096, 16384, 32768, r=8, p=1. Memory estimates are theoretical; PBKDF2 memory was not estimated.
- MPI: 40 independent numerical tasks, round-robin distribution, 1/2/4/8 ranks, three repetitions, slowest-rank wall time including result reduction. Floating-point aggregate checksums should agree within numerical tolerance. MPI rank binding disabled.

## Outputs
`results/` contains `kdf_results.csv`, `parallel_results.csv`, `mpi_results.csv` and the original environment record. `plots/` contains generated figures. `plot_results.py` regenerates figures from CSVs without rerunning benchmarks. Speedup uses the matching single-worker baseline; efficiency is speedup divided by CPU threads or MPI ranks. Timing varies with hardware, scheduling and system load. Aggregate checksums do not prove elementwise correctness. The report is prepared separately.

## Extended Experimental Analysis

The project includes two additional analyses to characterize cryptographic computation and GPU architectural constraints.

### Cryptographic Digest Comparison

SHA-256 is evaluated using a fixed synthetic test fixture and compared against PBKDF2-HMAC-SHA256 and scrypt.

```bash
python src/digest_baseline.py
```

### GPU Occupancy Analysis

The theoretical occupancy upper bound is calculated using the architectural limits of the NVIDIA RTX 3060 Laptop GPU.

```bash
python src/gpu_occupancy.py
```

This analysis represents a hardware-based upper bound rather than measured runtime occupancy.

### Extended Visualizations

```bash
python plot_extended_results.py
```

Additional results:

- `results/digest_baseline.csv`
- `results/gpu_occupancy.csv`
- `plots/cryptographic_comparison.png`
- `plots/gpu_occupancy.png`

All experiments use controlled synthetic data. No real credentials are processed or recovered. Parallel numerical benchmarks characterize computational scaling independently of cryptographic latency.

## Final Cryptographic and Hardware Profiling Extension

The final implementation includes additional cryptographic experiments and empirical GPU profiling to strengthen the relationship between cryptographic workloads and high-performance computing.

### Parallel Cryptographic Benchmark

SHA-256 integrity hashing was implemented using OpenSSL and OpenMP. A fixed 256 MiB synthetic dataset was partitioned into 64 independent 4 MiB blocks. Experiments were conducted using 1, 2, 4, 8, and 16 threads, with three trials per configuration.

The eight-thread configuration achieved:

- Speedup: 7.36×
- Parallel efficiency: 92.02%
- Median execution time: 18.54 ms
- Data throughput: 13,804.64 MiB/s
- Correctness: All 15 experimental runs passed digest verification.

### Cryptographic Validation

SHA-256, PBKDF2-HMAC-SHA256, and scrypt were validated against known public test vectors. All three algorithms produced the expected outputs.

### Empirical GPU Profiling

NVIDIA Nsight Compute was used to measure hardware performance counters on the RTX 3060 Laptop GPU.

The highest achieved occupancy was 81.61% using 256 threads per block. Memory throughput reached 94.64% of peak, while compute throughput reached 17.92% of peak.

### Scope and Limitations

All experiments were conducted in a controlled environment using synthetic data and public test fixtures. No real credentials were processed or recovered.

The OpenMP cryptographic benchmark evaluates large-buffer integrity hashing. CUDA and MPI experiments characterize numerical workloads. Direct parallel password-candidate evaluation and distributed password KDF execution were not implemented.

Consequently, numerical acceleration and cryptographic performance are reported separately.