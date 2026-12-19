in vec2 uv;layout(location=0) out vec4 frag;layout(location=1) out vec4 rangeT;
void main(){
 vec3 d=ray(uv);
 float mu=max(dot(d,sun),0.);
 float elev=max(0.,d.z);
 vec3 upper=mix(vec3(.045,.114,.217),vec3(.012,.078,.253),top);
 vec3 sky=mix(haze(d)*1.12,upper,1.-exp(-elev*(5.8+top*1.95)));
 float sp=(pow(mu,40.)*.75+pow(mu,440.)*3.1+pow(mu,2600.)*13.)*(1.-top*.55);
 sky+=mix(gold,vec3(1,.83,.63),top)*sp+vec3(36,25,12)*smoothstep(.99988,.99997,mu);
 vec3 c=eye+d*max(0.,(7400.-eye.z)/max(d.z,.002));
 if(d.z>.002){
  float w=fnoise(c*vec3(.00036,.0016,.002))+.11*n(c*.005);
  sky=mix(sky,vec3(.94,.748,.607)+gold*sp*.6,.28*smoothstep(.4,.79,w)*smoothstep(.01,.25,d.z));
 }
 if(d.z<0.)sky=mix(sky,haze(d)*.66,smoothstep(0.,.18,-d.z));
 float zabs=max(abs(d.z),.0005);
 float first=max(0.,((d.z>0.?1110.:1750.)-eye.z)*sign(d.z)/zabs);
 float last=min(13000.,((d.z>0.?1750.:1110.)-eye.z)*sign(d.z)/zabs);
 vec3 cloud=vec3(0);float tr=1.; vec3 gates=vec3(-1.);
 if(last>first){
  float delta=min(eye.z>1090. && eye.z<1755.?12.:86.,(last-first)/105.);
  float dist=first+delta*(.15+.70*hash(gl_FragCoord.xy));
  for(int i=0;i<114;i++){
   vec3 p=eye+d*dist;
   float dens=den(p);
   if(dens>.002){
    float rim=den(p+sun*43.)*.43+den(p+sun*114.)*.35+den(p+sun*245.)*.22;
    float shade=exp(-rim*4.2);
    float h=sat((p.z-1170.)/530.);
    vec3 scatter=mix(vec3(.072,.087,.121),vec3(.322,.439,.617),h*h);
    scatter+=mix(vec3(1.,.61,.31),vec3(1.1,.93,.82),top)*(.09+shade*1.4+shade*pow(mu,9.)*1.7+shade*sp*.67);
    float stepA=1.-exp(-dens*delta*.024);
    vec3 fill=mix(haze(d)*.80,scatter,exp(-dist*.000159));
    cloud+=tr*fill*stepA;tr*=1.-stepA;
    if(gates.x<0.) gates.x=dist;
    if(gates.y<0. && tr<.56)gates.y=dist;
    if(gates.z<0. && tr<.14)gates.z=dist;
   }
   dist+=delta;
   if(tr<.012||dist>last)break;
  }
 }
 float high=smoothstep(44.7,48.,T);
 sky=sky*tr+cloud*mix(vec3(1.),vec3(.78,.84,.95)*(.66+.39*mu),high);
 sky*=mix(vec3(1.),vec3(.59,.71,.875),high*.59);
 if(eye.z<1070.){
  float h=d.z-.026-.019*sin(d.y*25.)-.021*n(vec3(d.xy*43.,.27))-.006*fnoise(vec3(d.xy*153.,.99))+eye.z*.00013;
  sky=mix(sky,mix(ash*.50,haze(d)*.93,.55+sat(.5+h*7.)*.45),1.-smoothstep(-.005,.002,h));
 }
 if(gates.y<0.)gates.y=gates.x+90.;
 if(gates.z<0.)gates.z=gates.y+135.;
 rangeT=vec4(gates.x,max(gates.x+8.,gates.y),max(gates.y+12.,gates.z),tr);
 frag=vec4(sky,1);
}
