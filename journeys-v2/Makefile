CXXFLAGS ?= -O3 -std=c++17 -fPIC -fopenmp -Wall
EMBREE ?= -l:libembree4.so.4
all: libsun.so libsprig.so
libsprig.so: sprig.cpp $(wildcard botany/*.hpp)
	$(CXX) $(CXXFLAGS) -ffp-contract=off -shared $< -o $@
libsun.so: sun.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared $< -o $@ $(EMBREE)
