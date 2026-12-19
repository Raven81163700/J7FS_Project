uniform sampler2D src,zbuf;
uniform vec3 velocity;
float depth(vec2 st){return (2.*clipZ)/max(.000003,1.+clipZ/12700.-(textureLod(zbuf,st,0.).r*2.-1.));}
vec2 project(vec3 p){vec4 h=VP*vec4(p,1);return .5+.5*h.xy/h.w;}
float wave(vec2 st,vec3 p,vec3 q,float width){
 vec2 a=project(p),b=project(q);vec2 d=(b-a)*vec2(1.,.5625),v=(st-a)*vec2(1.,.5625);
 float w=clamp(dot(v,d)/max(dot(d,d),.0001),0.,1.);
 return smoothstep(0.,.14,w)*(1.-smoothstep(.53,1.,w))*(1.-smoothstep(0.,width*(.6+w),length(v-w*d)));
}
in vec2 uv;out vec4 frag;
vec3 fetch(vec2 st,float l){return textureLod(src,st,l).rgb;}
vec3 tone(vec3 x){
 x=max(vec3(.0),x);
 vec3 b=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
 return pow(clamp(b,.0,1.),vec3(.4545));
}
void main(){
 vec2 st=uv-.5;
 vec2 texel=1./vec2(textureSize(src,0));
 float dist=depth(uv);
 vec3 line=ray(uv);
 vec3 loc=eye+line*dist/dot(-cam[2].xyz,line);
 vec2 co=uv;
 if(T>7.7){
  vec3 p=(body*vec4(12.12,0,1.605,1)).xyz;
  vec3 r=(body*vec4(10.54,-.89,1.06,1)).xyz;
  vec3 s=(body*vec4(10.54,.89,1.06,1)).xyz;
  float w=.5*lens/36./length(p-eye);
  float heat=wave(uv,p,p+8.*body[0].xyz,2.06*w)*jet;
  if(fire>0.)heat+=fire*(wave(uv,r,r+mat3(body)*vec3(11,-1.55,-2.1),2.3*w)+wave(uv,s,s+mat3(body)*vec3(11,1.55,-2.1),2.3*w));
  if(dist>dot(p-eye,-cam[2].xyz)-.33)co+=vec2(fnoise(vec3(uv*26.,T*3.)),fnoise(vec3(uv*34.,T*5.)))-vec2(.5),co=uv+(co-uv)*.011*heat*clamp(19./length(eye-p),.18,1.14);
 }
 float focus=dot(hero-eye,-cam[2].xyz);
 focus=mix(focus,94.,smoothstep(50.4,52.9,T)*(1.-smoothstep(55.6,57.8,T)));
 bool ground=loc.z<.12&&T<24.;
 if(T>=11.75 && T<15.)focus=dot((body*vec4(11.7,0,1.60,1)).xyz-eye,-cam[2].xyz);
 float coc=abs(1./max(.3,focus)-1./dist)*lens*lens*(T>=11.75&&T<15.?.0075:.0042);
 float circle=clamp(coc,0.,2.38);
 if(T>20.&&T<23.&&dist<5.)circle=max(circle,2.4);
 vec3 c=fetch(co,circle);
 if(dist<90.){
  float ao=0.;
  for(int i=1;i<=13;i++){
   float x=float(i)*2.39996;
   float r=(.011+.022*float(i));
   float z1=depth(uv+vec2(cos(x),sin(x)*1.7778)*r*lens/36./dist);
   float d=dist-z1;
   ao+=smoothstep(.009,.085,d)*(1.-smoothstep(.16,.5,d));
  }
  c*=1.-ao*.032;
 }
 if((ground || (dist>focus+43. && dist<900.)) && T>15.2 && (T<20. || T>=23.) && T<40.9){
  vec2 speed=(uv-project(loc-velocity*.0147))*.83;
  vec3 run=vec3(0);
  for(int j=0;j<15;j++){
   vec2 a=co+(float(j)/14.-.5)*speed;
   run+=fetch(a,clamp(length(speed)*49.,.04,1.08));
  }
  c=mix(c,run/15.,ground?.68:.52);
 }
 vec3 glow=vec3(0);
 for(float i=2.;i<=7.;i+=1.){
  vec2 d=texel*exp2(i)*.51;
  vec3 v=.25*(fetch(uv+d,i)+fetch(uv-d,i)+fetch(uv+vec2(d.x,-d.y),i)+fetch(uv+vec2(-d.x,d.y),i));
  glow+=max(vec3(0.),v-.87)*.020;
 }
 float adj=.745;
 c+=glow;
 vec3 dd=ray(uv);
 if(veil>0.){float k=fnoise(eye*.037+dd*5.1);c=mix(c,vec3(.835,1.,1.135)*(.45+k*.69+top*.57),min(.942,veil*(.39+.75*k)));}
 c*=mix(adj,.675,top);
 c*=mix(vec3(1.),vec3(.95,.95,.958),smoothstep(45.,47.,T));
 c*=1.025-dot(st,st)*1.07;
 c*=mix(vec3(.905,.971,1.042),vec3(1.0),top);
 c=tone(c);
 c=mix(c,vec3(dot(c,vec3(.26,.63,.11))),.096);
 c=(c-.5)*1.073+.5;
 c+=vec3(.002,.016,.031)*(1.-c);
 c+=.018*(hash(gl_FragCoord.xy+fract(T)*133.2)-.5);
 frag=vec4(c,1);
}
