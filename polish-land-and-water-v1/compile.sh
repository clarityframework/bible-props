#!/bin/sh
set -eu
mkdir -p work scenes preview
c++ -std=c++17 -O3 -fopenmp -fPIC -shared src/light.cpp -l:libembree4.so.4 -o work/light.so
