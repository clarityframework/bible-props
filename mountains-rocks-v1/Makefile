CXXFLAGS ?= -fopenmp -Wall -std=c++17 -O3 -ffp-contract=off -fPIC
EMBREE ?= -l:libembree4.so.4
libstrata.so: strata.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared $< -o $@ $(EMBREE)
