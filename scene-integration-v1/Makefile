CXXFLAGS ?= -O3 -Wall -Wextra -std=c++17 -fPIC
all: contact.so light.so
contact.so: contact.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -shared $< -o $@
light.so: light.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -fopenmp -shared $< -o $@ -l:libembree4.so.4
