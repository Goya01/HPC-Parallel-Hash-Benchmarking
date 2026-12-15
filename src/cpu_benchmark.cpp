
#include <iostream>
#include <vector>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <omp.h>

int main(int argc, char* argv[]) {
    int n = argc > 1 ? std::stoi(argv[1]) : 1048576;
    int threads = argc > 2 ? std::stoi(argv[2]) : 1;

    omp_set_dynamic(0);
    omp_set_num_threads(threads);

    std::vector<uint32_t> input(n);
    std::vector<uint32_t> output(n);

    for (int i = 0; i < n; i++)
        input[i] = static_cast<uint32_t>(i % 1024);

    auto start = std::chrono::steady_clock::now();

    #pragma omp parallel for schedule(static) if(threads > 1)
    for (int i = 0; i < n; i++) {
        uint32_t x = input[i];
        output[i] = x * x + 3u * x + 7u;
    }

    auto end = std::chrono::steady_clock::now();

    double elapsed =
        std::chrono::duration<double>(end - start).count();

    uint64_t checksum = 0;

    for (uint32_t value : output)
        checksum += value;

    std::cout << std::setprecision(12)
              << elapsed << "," << checksum << std::endl;

    return 0;
}
