CXXFLAGS ?= -O3 -ffp-contract=off -std=c++17 -fPIC -fopenmp -Wall
EMBREE ?= -l:libembree4.so.4
libsun.so: sun.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared $< -o $@ $(EMBREE)

out/measure: measure.cpp
	mkdir -p out
	$(CXX) -O3 -std=c++17 -Wall $< -o $@
