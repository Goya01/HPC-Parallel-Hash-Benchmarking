# HPC Final Project — Reproduction Instructions

Project 12: Parallel Password-Hash Benchmarking in a Controlled Environment (partial implementation).

Tested platform: Ubuntu 24.04 under WSL2, Ryzen 7 4800H, RTX 3060 Laptop GPU. CPU experiments do not require a GPU. Commands below assume Bash and a fresh clone. Existing CSVs contain the submitted measurements; rerunning benchmarks may replace them. Timing results depend on hardware.

## 1. Clone and install

```bash
git clone https://github.com/Goya01/HPC-Parallel-Hash-Benchmarking.git
cd HPC-Parallel-Hash-Benchmarking
sudo apt update
sudo apt install -y build-essential openmpi-bin libopenmpi-dev python3-venv libssl-dev pkgconf
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
mkdir -p results plots bin
```

## 2. Cryptographic validation and sequential benchmarks

```bash
python src/crypto_validation.py
python src/digest_baseline.py
python src/kdf_benchmark.py
python analyze_crypto_results.py
```

All three known-answer tests should pass. The benchmarks use fixed public fixtures.

## 3. OpenMP SHA-256 integrity benchmark

```bash
g++ -O3 -std=c++17 -fopenmp src/crypto_integrity.cpp -o bin/crypto_integrity $(pkg-config --cflags --libs openssl)
./bin/crypto_integrity | tee results/crypto_integrity.csv
python plot_crypto_integrity.py
cat results/crypto_integrity_summary.csv
```

All 15 trials should have `valid=1`. The workload is 256 MiB of synthetic file data.

## 4. Numerical CPU and CUDA benchmark

Requires a compatible NVIDIA GPU, driver and CuPy runtime.

```bash
nvidia-smi
make
python benchmark.py
```

## 5. MPI numerical benchmark

```bash
if [ -f results/mpi_results.csv ]; then cp results/mpi_results.csv results/mpi_results_original.csv; fi
rm -f results/mpi_results.csv
for p in 1 2 4 8; do
    mpirun --bind-to none -np "$p" python src/mpi_benchmark.py
done
```

## 6. Generate figures

```bash
python plot_results.py
python src/gpu_occupancy.py
python plot_extended_results.py
python plot_crypto_integrity.py
python analyze_crypto_results.py
python plot_profiling_results.py
```

The profiling plots use the collected profiling summary. If a script is absent, verify that the final branch was merged into `main`.

## 7. Optional hardware profiling

Requires NVIDIA Nsight Compute (`ncu`) and permission to access performance counters. On WSL2, the Windows NVIDIA driver settings may control access. The original setup required elevated privileges and the CUDA 12.9 NVRTC library directory. Run only on a trusted local checkout.

```bash
NVRTC_LIB=$(find "$VIRTUAL_ENV" -name 'libnvrtc-builtins.so.12.9' -print -quit)
if [ -n "$NVRTC_LIB" ]; then
    export LD_LIBRARY_PATH="$(dirname "$NVRTC_LIB")${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
mkdir -p results/reprofile
for t in 64 128 256 512; do
    sudo env LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$(command -v ncu)" \
        --section Occupancy --section LaunchStats --section SpeedOfLight \
        --target-processes all --kernel-name transform --launch-count 1 \
        --csv --log-file "results/reprofile/ncu_${t}.csv" \
        "$VIRTUAL_ENV/bin/python" src/cuda_benchmark.py 16777216 "$t"
done
```

New raw profiles are kept separately; the submitted profiling summary is not automatically replaced.

## Scope

SHA-256 integrity hashing is parallelized using OpenMP. Password key derivation is measured sequentially using PBKDF2 and scrypt. CUDA and MPI experiments use numerical workloads. GPU occupancy measurements apply to the numerical kernel. Direct parallel password-candidate evaluation and distributed KDF execution are not implemented. No real credentials are used.
