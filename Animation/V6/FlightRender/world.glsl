uniform vec3 eye,sun,hero;
uniform mat4 cam,VP,SV,body;
uniform float clipZ,T,lens,top,fire,jet,veil,ratio;
uniform sampler3D ns;
uniform sampler2D rnd;
const vec3 ash=vec3(.14,.175,.225);
const vec3 amb=vec3(.315,.408,.566);
const vec3 gold=vec3(1.,.53,.245);
const vec3 ember=vec3(1.,.245,.035);
float sat(float a){return clamp(a,0.,1.);}
float sq(float a){return a*a;}
float n(vec3 p){return textureLod(ns,p/32.,0.).x;}
float fnoise(vec3 p){return textureLod(ns,p/11.,0.).y;}
float n2(vec2 p){return texture(rnd,p/1024.).r;}
vec3 ray(vec2 uv){return normalize(mat3(cam)*vec3((uv-.5)*vec2(1.,.5625)*36./lens,-1));}
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 haze(vec3 d){
 float i=max(0.,dot(sun,d));
 return mix(mix(vec3(.32,.32,.34),vec3(1.23,.566,.242),pow(i,5.)),vec3(.515,.72,1.02),top)+gold*(.62*pow(i,19.)+1.34*pow(i,125.));
}
vec3 fog(vec3 col,vec3 p){
 vec3 dir=p-eye;float dis=length(dir);dir/=dis;
 float dens= .000177+.00062*exp(-max(0.,p.z+eye.z)*.0055);
 float k=exp(-dens*dis);
 return mix(haze(dir)*(.85+.15*dir.z),col,k);
}

// Distances to three cumulative extinction levels, and transmission to infinity.
uniform sampler2D deck,skyColor;

float den(vec3 p){
 float h=(p.z-1400.)/284.;
 vec3 a=p*vec3(.0036,.0036,.0048);
 a.y+=T*.008;
 float x=fnoise(a)*.79+.38*n(a*.37)+.088*fnoise(a*4.47)+.060*(fnoise(a*13.4)-.28)+.031*(n(a*27.)-.36);
 return sat((x-.427-.176*abs(h)-.096*h*h)*5.);
}
float transmission(vec2 st,float dis){
 if(dis<110. && eye.z>995. && eye.z<1860.){
  vec3 d=ray(st);
  float tau=0.;
  for(int j=0;j<7;j++)tau+=den(eye+d*((float(j)+.5)*dis/7.));
  return exp(-tau*dis*.024/7.);
 }
 vec4 h=textureLod(deck,st,0.);
 if(h.w>.999||dis<h.x-38.)return 1.;
 float a=max(.56,h.w), b=max(.14,h.w);
 float f=1.-(1.-a)*smoothstep(max(0.,h.x-38.),h.y,dis);
 f-=(a-b)*smoothstep(h.y,h.z,dis);
 return f-(b-h.w)*smoothstep(h.z,h.z+93.,dis);
}
