// Adapter to the published fire-v1 shape library. No source assets embedded.
#include "objects.hpp"
#include <cstdio>
int main(){
 for (int k:{Lamp,Stand,Candle,Torch,Fire}) {
     Maker a({Dust,27,1,32,18,1,1,k==Torch?.33f:k==Fire?.47f:.038f,0});
     a.m=Mesh{}; a.kind=k;
     if(k==Torch)a.torch();
     if(k==Lamp||k==Stand)a.lampstand();
     if(k==Candle)a.candle();
     if(k==Fire)a.brazier();
     int nv=a.m.v.size(),nf=a.m.f.size();
     fwrite(&nv,4,1,stdout);fwrite(&nf,4,1,stdout);
     fwrite(&a.root,12,1,stdout);
     fwrite(a.m.v.data(),sizeof(Vertex),nv,stdout);
     fwrite(a.m.f.data(),sizeof(Face),nf,stdout);
 }
}
