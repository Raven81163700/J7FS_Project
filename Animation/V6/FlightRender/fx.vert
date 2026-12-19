in vec4 start,stop,par;
flat out vec4 F,J,K;
out vec2 coord;out vec3 origin;out float R;
void main(){
 vec2 corners[6]=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1));
 vec2 co=corners[gl_VertexID];coord=co;F=par;vec3 w;
 J=start;K=stop;
 if(par.x==11.){
  origin=start.xyz+stop.xyz*(par.w+.5)*stop.w/4.;
  R=.84+stop.w/8.;
  w=origin+(co.x*cam[0].xyz+co.y*cam[1].xyz)*R;
 }else if(par.x<3.5||par.x==12.){
  origin=start.xyz;R=start.w;
  w=origin+(co.x*cam[0].xyz+co.y*cam[1].xyz)*R;
 }else{
  vec3 v=stop.xyz-start.xyz;
  float u=co.x*.5+.5;
  origin=mix(start.xyz,stop.xyz,u);
  R=mix(start.w,stop.w,u);
  vec3 axis=normalize(cross(v,eye-origin));
  w=origin+co.y*axis*R;
 }
 gl_Position=VP*vec4(w,1.);
}
