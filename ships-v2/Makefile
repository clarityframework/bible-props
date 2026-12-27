CXXFLAGS ?= -O3 -std=c++17 -fPIC -fopenmp
EMBREE ?= -lembree4
work/light.so: src/light.cpp src/field.hpp src/shape.hpp src/sea.hpp
	mkdir -p work
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared src/light.cpp -o $@ $(EMBREE)
