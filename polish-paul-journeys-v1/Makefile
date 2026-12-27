CXXFLAGS ?= -O3 -Wall -Wextra -std=c++17 -fPIC
EMBREE ?= -l:libembree4.so.4
light.so: light.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -fopenmp -shared $< -o $@ $(EMBREE)
contact.so: contact.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared $< -o $@
