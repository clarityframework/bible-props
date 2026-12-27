#pragma once
#include "trees.hpp"
#include "herbs.hpp"

Model build(string species,float age,float height,string season,unsigned seed,int lod){
    Model a(species,age,height,season,seed,lod);
    if(species=="palm")palm(a);
    else if(species=="thorn")bramble(a);
    else if(species=="dry_grass"||species=="spring_grass"||species=="wheat"||species=="reed")grasses(a);
    else Tree(a).generate();
    a.fit();
    a.dimensionLeaves();
    return a;
}
struct Rot {
    float c,s;
    Rot(float angle):c(cosf(angle)),s(sinf(angle)){}
    V operator()(V v) const {return {c*v.x-s*v.y,s*v.x+c*v.y,v.z};}
};
