// Proper crossings between independently placeable objects, with two-sided tests.
// Bounds are in metres. The tolerance is for single precision vertex roundoff.
#include <algorithm>
#include <cmath>
#include <numeric>
#include <vector>
using namespace std;
namespace {
constexpr double e=0.000001;
struct V {
    double p[3];
    double operator[](int k)const{return p[k];}
    V operator-(V a)const{return {{p[0]-a[0],p[1]-a[1],p[2]-a[2]}};}
    V cross(V a)const{return {{p[1]*a[2]-p[2]*a[1],p[2]*a[0]-p[0]*a[2],p[0]*a[1]-p[1]*a[0]}};}
    double dot(V a)const{return p[0]*a[0]+p[1]*a[1]+p[2]*a[2];}
};
struct Tri { V a,b,c; };
struct Box {
    double lo[3]={1e20,1e20,1e20},hi[3]={-1e20,-1e20,-1e20};
    void include(V v){
        for(int i=0;i<3;i++){lo[i]=min(lo[i],v[i]);hi[i]=max(hi[i],v[i]);}
    }
    bool near(const Box &b) const{
        for(int i=0;i<3;i++)if(hi[i]<b.lo[i]-e||b.hi[i]<lo[i]-e)return false;
        return true;
    }
};
bool edge(V a,V b,const Tri &t){
    V u=t.b-t.a,v=t.c-t.a,n=u.cross(v);
    double x=n.dot(a-t.a),y=n.dot(b-t.a);
    if(x*y>=0||min(x*x,y*y)<=e*e*n.dot(n))return false;
    V d=b-a,h=d.cross(v),w=a-t.a;
    double det=u.dot(h);
    if(abs(det)<1e-21)return false;
    double l=w.dot(h)/det,r=d.dot(w.cross(u))/det;
    return l>=-1e-9&&r>=-1e-9&&l+r<=1.000000001;
}
bool cut(const Tri &a,const Tri &b){
    return edge(a.a,a.b,b)||edge(a.b,a.c,b)||edge(a.c,a.a,b);
}
struct Node:Box {int start,end,left=-1,right=-1;};
struct Tree {
    const Tri *tri;
    vector<int> order;
    vector<Node> nodes;
    explicit Tree(const Tri *t,int n):tri(t),order(n){iota(order.begin(),order.end(),0);make(0,n);}
    int make(int a,int b){
        Node n;
        n.start=a;n.end=b;
        int id=int(nodes.size());
        nodes.emplace_back();
        for(int j=a;j<b;j++){
            auto &f=tri[order[j]];
            n.include(f.a);n.include(f.b);n.include(f.c);
        }
        if(b-a>8){
            int dim=0;
            for(int k=1;k<3;k++)if(n.hi[k]-n.lo[k]>n.hi[dim]-n.lo[dim])dim=k;
            int m=(a+b)/2;
            auto key=[&](int j){auto &v=tri[j];return v.a[dim]+v.b[dim]+v.c[dim];};
            nth_element(order.begin()+a,order.begin()+m,order.begin()+b,[&](int l,int r){return key(l)<key(r);});
            n.left=make(a,m);n.right=make(m,b);
        }
        nodes[id]=n;
        return id;
    }
    bool test(const Tree &other,int i=0,int j=0)const{
        const auto &a=nodes[i],&b=other.nodes[j];
        if(!a.near(b))return false;
        if(i==0&&j==0)for(int k=0;k<3;k++)
            if(a.hi[k]<=b.lo[k]+e||b.hi[k]<=a.lo[k]+e)return false;
        if(a.left>=0&&(b.left<0||a.end-a.start>b.end-b.start))
            return test(other,a.left,j)||test(other,a.right,j);
        if(b.left>=0)return test(other,i,b.left)||test(other,i,b.right);
        for(int u=a.start;u<a.end;u++)for(int v=b.start;v<b.end;v++){
            const Tri &x=tri[order[u]],&y=other.tri[other.order[v]];
            if(cut(x,y)||cut(y,x))return true;
        }
        return false;
    }
};
}
extern "C" void pairs(const Tri* data,const int* first,int groups,int* hits){
    vector<Tree> mesh;
    for(int k=0;k<groups;k++)mesh.emplace_back(data+first[k],first[k+1]-first[k]);
    for(int i=0;i<groups;i++)for(int j=i+1;j<groups;j++)
        hits[i*groups+j]=mesh[i].test(mesh[j]);
}
