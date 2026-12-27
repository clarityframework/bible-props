// Exact vertical support of a triangle mesh against a selected height band.
// Max difference of affine heights lies on an overlap vertex or an edge crossing.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
namespace {
struct P {
    double x,y,z;
    P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
    P operator+(P b)const{return {x+b.x,y+b.y,z+b.z};}
    P operator*(double f)const{return {x*f,y*f,z*f};}
};
double dot(P a,P b){return a.x*b.x+a.y*b.y+a.z*b.z;}
double det(P a,P b){return a.x*b.y-a.y*b.x;}
P cross(P a,P b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,det(a,b)};}
struct Box{
 P l{1e20,1e20,1e20},h{-1e20,-1e20,-1e20};
 void add(P p){l={min(l.x,p.x),min(l.y,p.y),min(l.z,p.z)};h={max(h.x,p.x),max(h.y,p.y),max(h.z,p.z)};}
 bool xy(const Box&b)const{return l.x<=b.h.x&&l.y<=b.h.y&&h.x>=b.l.x&&h.y>=b.l.y;}
 bool meets(const Box&b)const{return xy(b)&&l.z<=b.h.z&&h.z>=b.l.z;}
};
struct Tri:Box{
 P p[3],n;
 int id;
 Tri(float*v,int*f,int i):id(i){
    for(int j=0;j<3;++j){
        float*w=v+15*f[4*i+j];p[j]={w[0],w[1],w[2]};add(p[j]);
    }
    n=cross(p[1]-p[0],p[2]-p[0]);
 }
};
double gap(const Tri&a,const Tri&b){
    double g=-1e10;
    for(int q=0;q<2;q++){
        const Tri&u=q?b:a;const Tri&v=q?a:b;
        if(abs(v.n.z)<1e-17)continue;
        for(auto t:u.p){
            P x=t-v.p[0],m=v.p[1]-v.p[0],n=v.p[2]-v.p[0];
            double a0=det(x,n)/v.n.z,a1=det(m,x)/v.n.z;
            if(a0>=-1e-10&&a1>=-1e-10&&a0+a1<=1+1e-10)
               g=max(g,(q?-1:1)*(x.z-a0*m.z-a1*n.z));
        }
    }
    for(int i=0;i<3;i++)for(int j=0;j<3;j++){
        P x=a.p[i],y=b.p[j],u=a.p[(i+1)%3]-x,v=b.p[(j+1)%3]-y;
        double d=det(u,v);if(abs(d)<1e-17)continue;
        double t=det(y-x,v)/d,s=det(y-x,u)/d;
        if(t>=0&&t<=1&&s>=0&&s<=1)g=max(g,x.z+t*u.z-y.z-s*v.z);
    }
    return g;
}
bool pierces(const Tri&a,const Tri&b,double tol){
    // A cut must cross the plane, and lie in the opposing triangle.
    double len=sqrt(dot(b.n,b.n));
    if(len<1e-16)return false;
    double h[3];for(int j=0;j<3;j++)h[j]=dot(a.p[j]-b.p[0],b.n)/len;
    if(*min_element(h,h+3)>=-tol||*max_element(h,h+3)<=tol)return false;
    for(int j=0;j<3;j++){
        int k=(j+1)%3;
        if(h[j]*h[k]>0||abs(h[j]-h[k])<1e-15)continue;
        P x=a.p[j]+(a.p[k]-a.p[j])*(h[j]/(h[j]-h[k]));
        bool inside=true;
        for(int i=0;i<3;i++){
            P edge=b.p[(i+1)%3]-b.p[i];
            if(dot(cross(edge,x-b.p[i]),b.n)<-len*1.e-10*sqrt(dot(edge,edge))){inside=false;break;}
        }
        if(inside)return true;
    }
    return false;
}
}
extern "C" double relation(int an,float*av,int*af,int bn,float*bv,int*bf,double height,double range,double tol,int *ids){
    bool probe=range>0;
    ids[0]=ids[1]=-1;
    Box zone;vector<Tri> obj;
    for(int i=0;i<bn;i++){
        Tri b(bv,bf,i);
        if(probe&&b.l.z>height+range)continue;
        zone.add(b.l);zone.add(b.h);obj.push_back(b);
    }
    if(probe){zone.l.z=height-range;zone.h.z=height+range;}
    vector<Tri> env;
    for(int i=0;i<an;i++){
        Tri a(av,af,i);
        if(!zone.meets(a))continue;
        if(probe&&(a.l.z>height+range||a.n.z*a.n.z<.18*dot(a.n,a.n)))continue;
        env.push_back(a);
    }
    double delta=-1e10;
    for(auto&a:env)for(auto&b:obj){
        if(probe){
            if(a.h.z-b.l.z<=delta||!a.xy(b))continue;
            double d=gap(a,b);
            if(d<=range && d>delta){ids[0]=a.id;ids[1]=b.id;delta=d;}
        }else if(a.meets(b)&&(pierces(a,b,tol)||pierces(b,a,tol))){
            ids[0]=a.id;ids[1]=b.id;return 1;
        }
    }
    return probe?delta:0.;
}
