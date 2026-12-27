// Clip view rays against the two reveals of each clerestory opening.
// The depth buffer stops the illuminated path at the first piece of visible geometry.
// Output length (metres) is used for a small single-scattering term in the proofs.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
struct V{
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator*(float a)const{return {x*a,y*a,z*a};}
};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
struct Plane {V n;float c;};
struct Beam {vector<Plane> planes;};
constexpr float PI=3.141592653589793f;
constexpr int W=1920,H=1080;
vector<float> depth(W*H),illum(W*H);
vector<uint16_t> part(W*H);
void draw(V a,V b,V c,int id) {
    // Input coordinates are pixel centres and positive reciprocal camera depth.
    if(min({a.z,b.z,c.z})<=0)return;
    int x0=max(0,(int)ceil(min({a.x,b.x,c.x})));
    int x1=min(W-1,(int)floor(max({a.x,b.x,c.x})));
    int y0=max(0,(int)ceil(min({a.y,b.y,c.y})));
    int y1=min(H-1,(int)floor(max({a.y,b.y,c.y})));
    if(x1<x0||y1<y0)return;
    float ax=b.x-a.x,ay=b.y-a.y,bx=c.x-a.x,by=c.y-a.y;
    float det=ax*by-ay*bx;
    if(abs(det)<1.e-10)return;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
        float u=((x-a.x)*by-(y-a.y)*bx)/det,v=((y-a.y)*ax-(x-a.x)*ay)/det;
        if(min({u,v,1-u-v})<-1.e-6)continue;
        float z=(1-u-v)*a.z+u*b.z+v*c.z;
        if(z>depth[y*W+x]){depth[y*W+x]=z;part[y*W+x]=id;}
    }
}
int main(){
    V eye,right,up,forward,sun;
    float focal;
    for(auto p:{&eye,&right,&up,&forward,&sun})if(fread(p,sizeof(V),1,stdin)!=1)return 1;
    if(fread(&focal,4,1,stdin)!=1)return 1;
    int id,n;
    vector<V> tri;
    while(fread(&id,4,1,stdin)==1){
        if(fread(&n,4,1,stdin)!=1)return 1;
        tri.resize(3*n);
        if(fread(tri.data(),sizeof(V),3*n,stdin)!=3u*n)return 1;
        for(int j=0;j<n*3;j+=3)draw(tri[j],tri[j+1],tri[j+2],id);
    }
    vector<Beam> beams;
    for(int k=0;k<16;k++){
        float a=k*PI/8;
        V norm{-sin(a),cos(a),0}, t{cos(a),sin(a),0};
        float incidence=dot(norm,sun);
        if(incidence<.3f)continue;
        Beam beam;
        // For a plane at radius R, find the sun ray intersection (x,h).
        // Apply the left, right, sill and rounded-head half spaces there.
        float tx=dot(t,sun)/incidence,hz=sun.z/incidence;
        V X=t+norm*(-tx),Z=V{0,0,1}+norm*(-hz);
        auto add=[&](V axis,float value){beam.planes.push_back({axis,value+dot(axis,eye)});};
        for(float R:{8.232f,8.874f}){
            add(X,.712f+tx*R);
            add(X*(-1),.712f-tx*R);
            add(Z,hz*R-9.718f);
            for(int j=1;j<9;j++){
                float u=cos(j*PI/9),v=sin(j*PI/9);
                add(X*(-u)+Z*(-v),.708f-u*tx*R-v*(hz*R-11.267f));
            }
        }
        add(norm*(-1),8.232f);
        add(V{0,0,1},0);
        beams.push_back(beam);
    }
    #pragma omp parallel for num_threads(3)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        V ray=forward+right*((x+.5f-W*.5f)/focal)+up*((H*.5f-y-.5f)/focal);
        int i=y*W+x;
        float end=depth[i]>0?min(32.f,1.f/depth[i]):32.f;
        float length=0;
        for(const auto &beam:beams){
            float start=0,stop=end;
            for(auto plane:beam.planes){
                float v=dot(plane.n,ray);
                if(v<0)stop=min(stop,-plane.c/v);
                else if(v>0)start=max(start,-plane.c/v);
                else if(plane.c<0)stop=-1;
                if(start>=stop)break;
            }
            length+=max(0.f,stop-start);
        }
        illum[i]=length*sqrt(dot(ray,ray));
    }
    fwrite(illum.data(),4,W*H,stdout);
    fwrite(part.data(),2,W*H,stdout);
}
