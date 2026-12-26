// Fixed lighting, moving eye. Rasterize every triangle at every pose and
// lookup the outgoing light at the visible world point from three Cycles views.
// No transport is stored on the asset. Input and output are little-endian.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <stdexcept>
using namespace std;
constexpr int W=1280, H=880, N=96, S=2, X=S*W, Y=S*H;
struct Point { float x,y,z; };
struct Tri { uint32_t a,b,c; };
struct RGB { uint8_t c[3]; };
using Image=vector<RGB>;
using Depth=vector<float>;
static_assert(sizeof(Point)==12 && sizeof(Tri)==12 && sizeof(RGB)==3);
Point motion;
float focal;
vector<Point> world;
vector<Tri> faces;
array<Image,3> images;
array<Depth,3> zref;

template<class T> void read_data(ifstream& file,T *p,size_t n=1) {
    if (!file.read(reinterpret_cast<char*>(p),n*sizeof(T)))
        throw runtime_error("Missing or truncated input");
}
float pose(int i) {
    float t=float(i)/(N-1);
    return .5f*t+.5f*t*t*(3-2*t);
}

void load(const string& dir) {
    ifstream g(dir+"/geometry.bin",ios::binary);
    read_data(g,&motion);
    read_data(g,&focal);
    if (abs(sqrt(motion.x*motion.x+motion.y*motion.y+motion.z*motion.z)-1.5)>1.e-5)
        throw runtime_error("Incorrect dolly distance");
    while (g.peek()!=EOF) {
        uint32_t np,nf;
        read_data(g,&np);
        read_data(g,&nf);
        size_t a=world.size(),b=faces.size();
        world.resize(a+np);
        faces.resize(b+nf);
        read_data(g,world.data()+a,np);
        read_data(g,faces.data()+b,nf);
        for(size_t i=b;i<faces.size();++i) {
            auto& t=faces[i];
            if(max({t.a,t.b,t.c})>=np) throw runtime_error("Bad triangle");
            t.a+=a; t.b+=a; t.c+=a;
        }
    }
    cerr<<world.size()<<" vertices, "<<faces.size()<<" triangles per frame\n";
    for(int j=0;j<3;j++){
        const char *name[]={"morning","mid","end"};
        ifstream f(dir+"/"+name[j]+".rgb",ios::binary);
        images[j].resize(W*H);
        read_data(f,images[j].data(),W*H);
    }
}

// Perspective-correct reciprocal depth at four coverage samples per pixel.
Depth raster(float t) {
    vector<Point> p(world.size());
    Depth d(X*Y,0);
    for(size_t i=0;i<p.size();++i) {
        auto q=world[i];
        float iz=1.f/(q.z-motion.z*t);
        p[i]={X*.5f-.5f+(q.x-motion.x*t)*focal*S*iz,
              Y*.5f-.5f-(q.y-motion.y*t)*focal*S*iz,iz};
    }
    for(auto f:faces) {
        Point a=p[f.a],b=p[f.b],c=p[f.c];
        int x0=max(0,int(ceilf(min({a.x,b.x,c.x}))));
        int x1=min(X-1,int(floorf(max({a.x,b.x,c.x}))));
        if(x0>x1) continue;
        int y0=max(0,int(ceilf(min({a.y,b.y,c.y}))));
        int y1=min(Y-1,int(floorf(max({a.y,b.y,c.y}))));
        if(y0>y1) continue;
        float bx=b.x-a.x,by=b.y-a.y,cx=c.x-a.x,cy=c.y-a.y;
        float det=bx*cy-by*cx;
        if(fabsf(det)<1.e-9f) continue;
        float inv=1.f/det;
        for(int y=y0;y<=y1;y++){
            float dy=y-a.y;
            for(int x=x0;x<=x1;x++){
                float dx=x-a.x;
                float u=(dx*cy-dy*cx)*inv, v=(dy*bx-dx*by)*inv;
                if(u>=-1.e-5f && v>=-1.e-5f && u+v<=1.00001f){
                    float z=a.z+(b.z-a.z)*u+(c.z-a.z)*v;
                    d[y*X+x]=max(d[y*X+x],z);
                }
            }
        }
    }
    return d;
}

Point project(float x,float y,float inv,float dt) {
    float z=inv/(1+dt*motion.z*inv);
    return {x+dt*z*(focal*motion.x-(x-W*.5f)*motion.z),
            y+dt*z*(-focal*motion.y-(y-H*.5f)*motion.z),z};
}

void frame(int i,const string& dir) {
    float t=pose(i);
    auto depth=raster(t);
    Image rgb(W*H);
    vector<float> reduced(W*H);
    for(int y=0;y<H;y++) for(int x=0;x<W;x++){
        float pixel[3]={};
        for(int sy=0;sy<S;sy++) for(int sx=0;sx<S;sx++) {
            float vx=x+(sx+.5f)/S, vy=y+(sy+.5f)/S;
            float iz=depth[(y*S+sy)*X+x*S+sx];
            reduced[y*W+x]+=iz/(S*S);
            float c[3]={},sum=0;
            for(int j=0;j<3;j++){
                float dt=t-.5f*j;
                auto pt=project(vx,vy,iz,dt);
                if(pt.x<0||pt.y<0||pt.x>=W||pt.y>=H) continue;
                int k=int(pt.y*S)*X+int(pt.x*S);
                float err=(zref[j][k]-pt.z)/(.00035f+.008f*pt.z);
                float weight=(.0025f+1.f/(1+err*err))/(.016f+dt*dt);
                float xx=clamp(pt.x-.5f,0.f,W-1.001f),yy=clamp(pt.y-.5f,0.f,H-1.001f);
                int offset=int(yy)*W+int(xx);
                float a=xx-int(xx),b=yy-int(yy);
                const auto *p=&images[j][offset];
                for(int ch=0;ch<3;ch++){
                    float top=(1-a)*p[0].c[ch]+a*p[1].c[ch];
                    float base=(1-a)*p[W].c[ch]+a*p[W+1].c[ch];
                    c[ch]+=weight*((1-b)*top+b*base);
                }
                sum+=weight;
            }
            for(int ch=0;ch<3;ch++)
                pixel[ch]+=(sum>0?c[ch]/sum:images[0][y*W+x].c[ch])/(S*S);
        }
        for(int ch=0;ch<3;ch++) rgb[y*W+x].c[ch]=uint8_t(clamp(pixel[ch]+.5f,0.f,255.f));
    }
    char label[32]; snprintf(label,sizeof label,"/%03d",i);
    ofstream color(dir+label+".rgb",ios::binary),z(dir+label+".inv",ios::binary);
    if(!color.write((char*)rgb.data(),W*H*3)||!z.write((char*)reduced.data(),W*H*4))
        throw runtime_error("Frame output failed");
}

int main(int argc,char **argv) {
    if(argc!=2) return 2;
    load(argv[1]);
    #pragma omp parallel for
    for(int i=0;i<3;i++) zref[i]=raster(.5f*i);
    #pragma omp parallel for schedule(dynamic)
    for(int i=0;i<N;i++){
        frame(i,argv[1]);
        if(i%12==11) cerr<<"Rendered pose "<<i+1<<" / "<<N<<"\n";
    }
}
