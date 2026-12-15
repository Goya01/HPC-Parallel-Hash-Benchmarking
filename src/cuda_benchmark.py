
import cupy as cp
import numpy as np
import sys
import time

n = int(sys.argv[1]) if len(sys.argv) > 1 else 1048576
threads = int(sys.argv[2]) if len(sys.argv) > 2 else 256

kernel = cp.RawKernel(r'''
extern "C" __global__
void transform(
    const unsigned int* input,
    unsigned int* output,
    int n
) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;

    if (i < n) {
        unsigned int x = input[i];
        output[i] = x * x + 3u * x + 7u;
    }
}
''', 'transform')

host_input = np.arange(n, dtype=np.uint32) % 1024

gpu_input = cp.asarray(host_input)
gpu_output = cp.empty_like(gpu_input)

blocks = (n + threads - 1) // threads

# Warm-up and compilation
kernel(
    (blocks,), (threads,),
    (gpu_input, gpu_output, np.int32(n))
)
cp.cuda.Stream.null.synchronize()

# Kernel-only measurement
start = cp.cuda.Event()
end = cp.cuda.Event()

start.record()

kernel(
    (blocks,), (threads,),
    (gpu_input, gpu_output, np.int32(n))
)

end.record()
end.synchronize()

elapsed = cp.cuda.get_elapsed_time(start, end) / 1000

# End-to-end measurement, including transfers
wall_start = time.perf_counter()

gpu_input = cp.asarray(host_input)

kernel(
    (blocks,), (threads,),
    (gpu_input, gpu_output, np.int32(n))
)

host_output = gpu_output.get()

wall_elapsed = time.perf_counter() - wall_start

checksum = int(host_output.sum(dtype=np.uint64))

print(f"{elapsed:.12f},{checksum},{wall_elapsed:.12f}")
