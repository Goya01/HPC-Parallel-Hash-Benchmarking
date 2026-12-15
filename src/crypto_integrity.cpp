
#include <iostream>
#include <vector>
#include <array>
#include <chrono>
#include <iomanip>
#include <cstdint>
#include <openssl/evp.h>
#include <omp.h>

constexpr size_t BLOCK_BYTES = 4 * 1024 * 1024;
constexpr int NUM_BLOCKS = 64;

using Digest = std::array<unsigned char, 32>;

bool hash_block(
    const unsigned char* data,
    Digest& digest
) {
    unsigned int length = 0;

    int success = EVP_Digest(
        data,
        BLOCK_BYTES,
        digest.data(),
        &length,
        EVP_sha256(),
        nullptr
    );

    return success == 1 && length == 32;
}

int main() {
    const size_t total_bytes = BLOCK_BYTES * NUM_BLOCKS;

    std::vector<unsigned char> data(total_bytes);

    // Deterministic synthetic file contents.
    for (size_t i = 0; i < total_bytes; ++i) {
        data[i] = static_cast<unsigned char>(
            (i * 31 + i / BLOCK_BYTES) % 256
        );
    }

    std::vector<Digest> reference(NUM_BLOCKS);

    for (int i = 0; i < NUM_BLOCKS; ++i) {
        if (!hash_block(
            data.data() + i * BLOCK_BYTES,
            reference[i]
        )) {
            std::cerr << "Digest calculation failed\n";
            return 1;
        }
    }

    std::vector<Digest> output(NUM_BLOCKS);

    int configurations[] = {1, 2, 4, 8, 16};

    omp_set_dynamic(0);

    std::cout << "threads,seconds,throughput_mib_s,valid\n";

    for (int threads : configurations) {
        omp_set_num_threads(threads);

        for (int trial = 0; trial < 3; ++trial) {
            int failures = 0;

            auto start =
                std::chrono::steady_clock::now();

            #pragma omp parallel for schedule(static) \
                if(threads > 1) reduction(+:failures)
            for (int i = 0; i < NUM_BLOCKS; ++i) {
                if (!hash_block(
                    data.data() + i * BLOCK_BYTES,
                    output[i]
                )) {
                    failures++;
                }
            }

            auto end =
                std::chrono::steady_clock::now();

            double elapsed =
                std::chrono::duration<double>(
                    end - start
                ).count();

            double mib =
                total_bytes / (1024.0 * 1024.0);

            bool valid =
                failures == 0 && output == reference;

            std::cout
                << threads << ","
                << std::fixed
                << std::setprecision(9)
                << elapsed << ","
                << mib / elapsed << ","
                << valid << "\n";

            if (!valid) {
                return 1;
            }
        }
    }

    return 0;
}
