set -eu
mkdir -p work
g++ -O3 -std=c++17 -ffast-math -fPIC -shared -fopenmp src/render.cpp -l:libembree4.so.4 -o work/atrium.so
