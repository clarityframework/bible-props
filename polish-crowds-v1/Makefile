.DEFAULT_GOAL := all
CXX ?= g++
CXXFLAGS ?= -O3 -std=c++17 -fPIC -fopenmp -Wall -Wextra
EMBREE ?= -l:libembree4.so.4
sun.so: sun.cpp math3.hpp light.hpp
	$(CXX) $(CXXFLAGS) $(CPPFLAGS) -shared $< -o $@ $(EMBREE)
cast.so: cast.cpp geo.hpp actor.hpp
	$(CXX) $(CXXFLAGS) -Wno-class-memaccess $(CPPFLAGS) -shared $< -o $@
all: sun.so cast.so contact.so
contact.so: contact.cpp
	$(CXX) $(CXXFLAGS) -shared $< -o $@
