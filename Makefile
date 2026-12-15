CXX = g++
CXXFLAGS = -O3 -std=c++17 -fopenmp
all: cpu_benchmark
cpu_benchmark: src/cpu_benchmark.cpp
	$(CXX) $(CXXFLAGS) $< -o $@
clean:
	rm -f cpu_benchmark
.PHONY: all clean
