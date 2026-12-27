CXX ?= g++
CXXFLAGS ?= -O3 -std=c++17 -fopenmp -Wall -Wextra -fPIC
EMBREE ?= -l:libembree4.so.4
all: proof.so contact.so
proof.so: proof.cpp math3.hpp
	$(CXX) $(CXXFLAGS) $(CPPFLAGS) -shared $< -o $@ $(EMBREE)
contact.so: contact.cpp
	$(CXX) $(CXXFLAGS) -shared $< -o $@
