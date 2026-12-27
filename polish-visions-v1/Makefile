CXX ?= g++
EMBREE ?= -l:libembree4.so.4
src/light.so: src/light.cpp src/cloud.hpp
	$(CXX) -std=c++17 -fopenmp -O3 -ffast-math -fPIC -shared $(CPPFLAGS) $< $(EMBREE) -o $@
