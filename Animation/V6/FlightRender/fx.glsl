flat in vec4 F,J,K;
/* REHEAT */
in vec2 coord;in vec3 origin;in float R;
uniform sampler2D zbuf;
out vec4 frag;
float fb(vec3 a){return fnoise(a)*.73+fnoise(a*2.67)*.22+.095*n(a*6.33);}
void main(){
 float typ=F.x,alpha=F.y,seed=F.z,age=F.w;
 float u=coord.x*.5+.5,y=abs(coord.y);
 float l=dot(coord,coord);
 bool blob=typ<3.5||typ==12.;
 if(blob&&l>1.)discard;
 vec3 dir=origin-eye;
 float dist=length(dir);dir/=max(dist,.00001);
 float z=(2.*clipZ)/max(.000002,1.+clipZ/12700.-(texelFetch(zbuf,ivec2(gl_FragCoord.xy),0).r*2.-1.));
 vec2 st=gl_FragCoord.xy/vec2(textureSize(zbuf,0));
 float tr=transmission(st,dist);
 if(typ==11.){
  vec3 e=integrateJet(J.xyz,K.xyz,alpha,J.w,seed,age,ray(st),z);
  frag=vec4(e*tr,0.);return;
 }
 float diff=(z-dot(origin-eye,-cam[2].xyz))/max(.01,R);
 if(diff< -1.)discard;
 float soft=smoothstep(-.38,.86,diff)*tr;
 if(typ==12.){
  float r=sqrt(l),a=atan(coord.y,coord.x);
  float ripple=.016*sin(6.*a+age*9.)+.011*sin(13.*a);
  float arc=exp(-sq((r-.76+ripple)/.037));
  float inner=exp(-sq((r-.62+ripple)/.115));
  float facing=pow(.5+.5*cos(a-seed),3.)+.19*pow(.5+.5*cos(a-seed+2.65),7.);
  float shine=(arc*1.91+.53*inner+.26*(1.-r))*(.025+.975*facing)*alpha*soft;
  frag=vec4(vec3(.19,.81,1.65)*shine,0.);return;
 }
 vec3 col=vec3(0);float a=0.;
 float lit=pow(sat(dot(sun,dir)),6.);
 if(typ<2.5){
  vec3 q=vec3(coord,seed*.31);
  q.y-=T*.083;
  vec3 vv=vec3(coord,sqrt(1.-l));
  float edge=1.-l;
  float f=0.,shade=0.,heat=0.;
  vec3 b=vec3(coord*1.94,seed*64.3+T*.122);
  b.y-=age*.29;
  if(typ==1.)b*=1.29;
  for(int i=0;i<7;i++){
   float h=(float(i)/3.-1.)*sqrt(edge);
   vec3 pos=b+vec3(0.,0.,h*1.97);
   float d=fb(pos);
   float density=sat((edge-h*h-.45+1.29*(d-.43))*1.64);
   float s=fb(pos+vec3(-.37,.42,-.15));
   float sampleDepth=dist+h*R;
   float behind=smoothstep(-.14,.14,(z-dot(origin-eye,-cam[2].xyz))/R-h);
   if(typ==2.&&T>14.95&&T<26.9){
    vec3 air=transpose(mat3(body))*(eye+ray(st)*sampleDepth-body[3].xyz);
    float q=length(air.yz-vec2(0.,1.604));
    float hot=(1.-smoothstep(.42,1.23,q))*smoothstep(11.6,12.3,air.x)*(1.-smoothstep(15.,18.,air.x));
    density*=1.-.94*hot;
   }
   float op=(1.-f)*density*.62*behind;
   shade+=op*sat(.56+2.65*(d-s)+.19*coord.y);
   heat+=op*(.68*d+.32*n(pos*5.9)-.135*l);
   f+=op;
   if(f>.985)break;
  }
  shade/=max(.015,f);heat/=max(.015,f);
  a=alpha*min(1.,f*1.19)*smoothstep(.0,.35,edge);
  if(typ==0.){
   vec3 light=mix(vec3(.08,.085,.099),vec3(.46,.337,.203),lit*.68);
   col=vec3(.013,.014,.021)+light*(.11+shade*shade*shade)*(.72+.65*(1.-f));
   col+=ember*max(0.,1.-age)*.91*(1.-coord.y)*(.19+shade*.7);
  }else if(typ==1.){
   float h=sat((heat-.29)*3.68+(.43-age)*.71);
   col=mix(vec3(.053,.017,.004),vec3(1.7,.17,.008),smoothstep(.0,.36,h));
   col+=vec3(3.4,1.05,.05)*sq(h)+vec3(4.8,3.3,.99)*pow(h,5.);
   col*=1.+.15*sin(33.*T+seed);
   a*=sat(.16+h*2.4);
  }else{
   col=mix(vec3(.296,.219,.155),vec3(.7,.68,.66),age);
   col*=.48+shade*.53+lit*.33;
  }
  vec3 local=transpose(mat3(body))*(origin-body[3].xyz)-vec3(12.13,0.,1.604);
  if(typ==2.)col+=vec3(1.,.43,.14)*(jet*jet*.88+fire*1.18)/(1.+dot(local,local)*.51);
  col=fog(col,origin);
 }else if(typ==3.){
  col=mix(vec3(1.,.253,.034),vec3(1.,.72,.35),age);
  a=(exp(-l*5.)*.25+1.61*exp(-l*48.))*alpha;
  frag=vec4(col*a*soft,0.);return;
 }else if(typ==4.){
  float w=fb(origin.xyz*.052+vec3(seed*.195,T*.061,0));
  a=alpha*smoothstep(26.,118.,dist)*sat((1.-y*y)*(.41+w*1.23)-.07)*(.51+.45*(1.-y));
  col=fog(mix(vec3(.074,.077,.083),vec3(.78,.716,.65),age)*(.57+.55*w+lit*.13),origin);
 }else if(typ==5.){
  vec3 cc=mix(vec3(1.,.25,.022),vec3(1.,.765,.41),age);
  float level=sq(1.-y)*(.16+.84*pow(u,.61));
  frag=vec4(cc*level*alpha*soft,0);return;
 }else{
  if(typ==9.||typ==10.){
   float water=fb(origin*.039+vec3(T*.06,seed,0.));
   float profile=exp(-4.1*y*y)*(1.-smoothstep(.65,1.,y));
   float k=alpha*soft*profile*clamp(.59+.88*water,.42,1.24)*smoothstep(1520.,1720.,origin.z);
   vec3 ice=mix(vec3(.56,.68,.84),vec3(1.59,1.46,1.29),water+.23*lit);
   if(typ==10.){
    vec3 ash=mix(vec3(.12,.09,.084),vec3(.37,.33,.30),water);
    vec3 fire=vec3(3.9,.55,.04)*exp(-age*2.9)*exp(-7.*y*y);
    frag=vec4(k*(fog(ash,origin)+fire),k*.86);return;
   }
   frag=vec4(k*fog(ice,origin),k);return;
  }
  if(typ==8.){
   float k=smoothstep(.0,.55,1.-l)*alpha*soft;
   vec3 chip=mix(vec3(.012,.013,.015),vec3(.78,.62,.46)+gold*lit,smoothstep(.56,.82,age));
   frag=vec4(k*chip,k);return;
  }
  bool rocket=typ==6.;
  float w=fb(vec3(7.*u-T*14.,coord.y*1.42,seed+T*.57));
  float turb=w-.50;
  float center=abs(coord.y+.22*turb*u);
  float edge=(1.-u)*.60+.17+turb*(.46+.59*u);
  float intensity=sat((edge-center)*2.95);
  float shocks=.86+.14*cos(u*34.-T*3.5);
  float cone=pow(1.-u,1.33);
  float e=pow(intensity,.87)*cone*(.76+.57*w)*shocks;
  if(rocket)col=vec3(5.38,1.18,.13)*e+vec3(18.,13.,6.)*e*e*e+vec3(2.,.36,.014)*exp(-5.*center)*cone;
  else col=vec3(4.,.67,.12)*e+vec3(.81,.72,1.37)*e*e*2.4;
  frag=vec4(col*alpha*tr*smoothstep(-.15,.08,diff),0.);
  return;
 }
 a=clamp(a*soft,0.,1.);
 frag=vec4(col*a,a);
}
