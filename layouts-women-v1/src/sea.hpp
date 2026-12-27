#pragma once
#include "field.hpp"
// Incoming long swell plus the fine open water spectrum. Both render and
// response integrator evaluate the same functions, including the phase.
struct Tide{
 int mode;
 float L,stretch,amplitude;
 Field f;
 Tide(int k,float l):mode(k),L(l),f(Request{k?Sea:Lake,0,19,0,0,30,0,0,k==2?9.f:k?2.35f:.8f,1,0}){
   stretch=clamp(l*.045f,.83f,2.2f);
   amplitude=(k==2?min(1.26f,.028f*l+.047f):k==1?min(.184f,.0035f*l+.038f):.022f);
 }
 State eval(float x,float y,float t)const{
   auto q=f.eval(x/stretch,193+y/stretch,t/sqrtf(stretch));
   float a=amplitude;
   float wl=clamp(.94f*L+6.f,13.f,54.f);
   float p=(.72f*x+.69f*y)*tau/wl-t*sqrtf(9.81f*tau/wl)+1.76f;
   float r=(-.18f*x+.984f*y)*tau/(wl*.59f)-t*sqrtf(9.81f*tau/(wl*.59f))-.96f;
   float gain=(mode==0?.83f:mode==1?.37f:.77f)*clamp(L/16,.39f,1.45f);
   float height=q.z*gain;
   q.z=height+a*(.67f*sinf(p)+.365f*cosf(r)+.11f*sinf(2*p-.62f));
   q.foam=sat((height+.22f*a*sinf(p)-a*.18f-.034f)*8.f)*(.23f+.7f*fabsf(sinf(r*3.19f)));
   return q;
 }
};
extern "C" void waterline(int mode,float L,float time,int count,float* points,float* out){
 Tide w(mode,L);
 #pragma omp parallel for if(count>4096)
 for(int i=0;i<count;i++)out[i]=w.eval(points[2*i],points[2*i+1],time).z;
}
