#!/bin/sh
set -eu
mkdir -p work
c++ -O3 -std=c++17 -fPIC -shared -fopenmp stone.cpp -o work/stone.so
c++ -O3 -std=c++17 -fPIC -shared -fopenmp light.cpp -l:libembree4.so.4 -o work/light.so
