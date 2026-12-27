all: libsun.so libbonds.so
CXXFLAGS ?= -O3 -std=c++17 -fPIC -fopenmp -Wall
EMBREE ?= -l:libembree4.so.4
libsun.so: sun.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared $< -o $@ $(EMBREE)
libbonds.so: bonds.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared $< -o $@
