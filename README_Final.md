# Parallel Password-Hash Benchmarking in a Controlled Environment

**CIIC 5019 --- Final Project \| Project 12**\
Computer Science and Engineering Department --- University of Puerto
Rico, Mayagüez

## Project overview

This project characterizes cryptographic performance and parallel
computational scaling in a controlled environment. It compares SHA-256,
PBKDF2-HMAC-SHA256 and scrypt using fixed public synthetic fixtures,
implements parallel SHA-256 integrity hashing with OpenMP and OpenSSL,
and evaluates numerical workloads using OpenMP, CUDA and MPI4Py. NVIDIA
Nsight Compute provides empirical GPU hardware measurements.

All experiments use synthetic data or public test vectors. No real
credentials are processed or recovered.

## Reproduce the experiments

See **[RUN_INSTRUCTIONS.md](RUN_INSTRUCTIONS.md)** for step-by-step
installation, compilation, benchmark execution, graph generation and
optional GPU profiling instructions.

## Experimental environment

  Component               Configuration
  ----------------------- ----------------------------------------------------
  Operating system        Ubuntu under WSL2
  CPU                     AMD Ryzen 7 4800H, 8 cores / 16 logical processors
  GPU                     NVIDIA RTX 3060 Laptop GPU, 6 GiB
  Compiler                G++ 13.3.0
  Python                  3.12.3
  MPI                     Open MPI 4.1.6
  Cryptographic library   OpenSSL 3.0.13
  GPU profiler            NVIDIA Nsight Compute

CUDA experiments require a compatible NVIDIA GPU and driver. Hardware
counter collection additionally requires appropriate permissions.

## Experiments

### Cryptographic algorithm comparison

-   SHA-256: fixed synthetic fixture, 101 latency samples.
-   PBKDF2-HMAC-SHA256: 10,000 to 600,000 iterations.
-   scrypt: N = 1,024 to 32,768, r = 8, p = 1.
-   KDF measurements use five timed repetitions after warm-up and a
    32-byte output.
-   scrypt working-memory estimates are theoretical; PBKDF2 memory was
    not estimated.
-   All three algorithms passed public test-vector validation.

### Parallel SHA-256 integrity hashing

OpenMP and OpenSSL process 64 independent 4 MiB synthetic data blocks
(256 MiB total). Thread configurations are 1, 2, 4, 8 and 16, with three
trials each. Every digest is checked against its sequential reference.

### OpenMP and CUDA numerical benchmarks

Both implementations execute the same unsigned integer transform on
synthetic arrays containing 2\^18 through 2\^24 elements. CPU thread
counts range from 1 to 16; GPU block sizes range from 64 to 512 threads.
Three repetitions are used per configuration. Aggregate checksums are
compared.

CUDA kernel-only timing excludes host/device transfers; separate
end-to-end timing includes transfers and allocation. CPU timing excludes
initialization and checksum reduction.

### MPI4Py numerical benchmark

Forty independent numerical tasks are distributed round-robin across 1,
2, 4 or 8 MPI ranks on a single host. Three trials are performed per
configuration. Timing uses the maximum elapsed rank time, including
result reduction.

### GPU profiling

Theoretical occupancy bounds are compared with empirical NVIDIA Nsight
Compute measurements for the numerical CUDA kernel. Memory throughput,
compute throughput and achieved active warps are also examined.

## Principal results

  Metric                                                                  Result
  ------------------------------------------------ -----------------------------
  Parallel SHA-256 maximum speedup                             7.36x (8 threads)
  Parallel SHA-256 efficiency                                 92.02% (8 threads)
  Parallel SHA-256 median execution time                    18.54 ms (8 threads)
  Parallel SHA-256 throughput                        13,804.64 MiB/s (8 threads)
  Parallel digest verification                               15/15 trials passed
  Cryptographic test-vector validation                                3/3 passed
  CUDA numerical kernel-only speedup                                      25.58x
  MPI numerical speedup                                                    3.08x
  Peak achieved GPU occupancy (numerical kernel)                          81.61%
  Peak GPU memory throughput (% of peak)                                  94.64%
  Peak GPU compute throughput (% of peak)                                 17.92%

The SHA-256 integrity workload scales nearly linearly through eight
threads, with reduced performance at sixteen threads. Increasing KDF
cost parameters increases measured latency. GPU kernel acceleration does
not imply equivalent end-to-end acceleration.

## Repository organization

-   `src/` --- benchmark and validation source code.
-   `results/` --- experimental CSVs and hardware measurements.
-   `plots/` --- generated performance figures.
-   `benchmark.py` --- CPU/CUDA numerical benchmark driver.
-   `plot_results.py` --- numerical performance plots.
-   `plot_extended_results.py` --- cryptographic comparison and
    theoretical occupancy plots.
-   `analyze_crypto_results.py` --- relative cryptographic latency
    analysis.
-   `plot_crypto_integrity.py` --- parallel SHA-256 performance
    analysis.
-   `RUN_INSTRUCTIONS.md` --- reproduction guide.
-   `requirements.txt` --- Python dependencies.
-   `Makefile` --- build configuration.

## Selected figures

![Parallel SHA-256 speedup](plots/crypto_integrity_speedup.png)

![Parallel SHA-256 throughput](plots/crypto_integrity_throughput.png)

![Relative cryptographic latency](plots/relative_crypto_cost.png)

## Scope and limitations

The original proposal concerns parallel password-candidate hashing. This
implementation partially fulfills that objective through sequential
password KDF characterization and parallel SHA-256 integrity hashing.
Direct parallel password-candidate evaluation and distributed KDF
execution were not implemented. CUDA and MPI results describe numerical
workloads, not cryptographic acceleration. Large-buffer SHA-256
throughput cannot be interpreted as password guesses per second.

GPU occupancy measurements apply to the numerical CUDA kernel, with one
profiled launch per block configuration. Three-trial performance
summaries provide limited estimates of variability. Aggregate numerical
checksums do not establish elementwise correctness. Timing depends on
hardware and system load. Preserve original CSVs before rerunning
experiments; some scripts overwrite results and the MPI script appends
rows.

The research report is provided separately.
