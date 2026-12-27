// Perspective-correct receiver coordinates for the moving shadow.
// Input triangles carry camera x/y, reciprocal depth and two light-space coordinates.
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <cstdio>
using namespace std;
constexpr int W=1920,H=1080;
struct Vertex {float x,y,d,s,t;};
struct Texel {float s,t;};
vector<float> depth(W*H);
vector<Texel> mapUV(W*H,{-1,-1});
int main(){
    Vertex q[3];
    while (fread(q,sizeof(Vertex),3,stdin)==3) {
        auto a=q[0],b=q[1],c=q[2];
        if(min({a.d,b.d,c.d})<=0) continue;
        int x0=max(0,(int)ceil(min({a.x,b.x,c.x})));
        int x1=min(W-1,(int)floor(max({a.x,b.x,c.x})));
        int y0=max(0,(int)ceil(min({a.y,b.y,c.y})));
        int y1=min(H-1,(int)floor(max({a.y,b.y,c.y})));
        if(x1<x0 || y1<y0) continue;
        float bx=b.x-a.x,by=b.y-a.y,cx=c.x-a.x,cy=c.y-a.y,det=bx*cy-by*cx;
        if(abs(det)<1e-9) continue;
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
            float u=((x-a.x)*cy-(y-a.y)*cx)/det;
            float v=((y-a.y)*bx-(x-a.x)*by)/det;
            if(min({u,v,1-u-v})<-.00004f)continue;
            float i=a.d*(1-u-v),j=b.d*u,k=c.d*v;
            float d=i+j+k;int p=y*W+x;
            if(d<=depth[p])continue;
            depth[p]=d;
            mapUV[p]={(i*a.s+j*b.s+k*c.s)/d,(i*a.t+j*b.t+k*c.t)/d};
        }
    }
    return fwrite(mapUV.data(),sizeof(Texel),W*H,stdout)!=W*H;
}
