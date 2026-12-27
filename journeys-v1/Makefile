CXXFLAGS ?= -O3 -std=c++17 -fPIC -fopenmp -Wall
EMBREE ?= -lembree4
all: libsun.so libsprig.so
libsprig.so: sprig.cpp $(wildcard botany/*.hpp)
	$(CXX) $(CXXFLAGS) -ffp-contract=off -shared $< -o $@
libsun.so: sun.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared $< -o $@ $(EMBREE)
