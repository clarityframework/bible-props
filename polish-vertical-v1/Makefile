.DEFAULT_GOAL := all
CXX ?= g++
EMBREE ?= -l:libembree4.so.4
src/light.so: src/light.cpp
	$(CXX) -std=c++17 -fopenmp -O3 -ffast-math -fPIC -shared $(CPPFLAGS) $< $(EMBREE) -o $@.tmp && mv $@.tmp $@

all: src/light.so src/contact.so
src/contact.so: src/contact.cpp
	$(CXX) -std=c++17 -O3 -fPIC -shared $(CPPFLAGS) $< -o $@.tmp && mv $@.tmp $@

all: src/sea.so
src/sea.so: src/sea.hpp src/field.hpp src/shape.hpp
	$(CXX) -std=c++17 -fopenmp -O3 -ffast-math -fPIC -shared $(CPPFLAGS) -x c++ $< -o $@.tmp && mv $@.tmp $@
