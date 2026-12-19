// Shared afterburner volume, split into four depth-sorted axial intervals.
float jetLength(float burn,float scale,float phase0){
 return scale*(2.48+2.94*burn+.26*smoothstep(24.6,31.,T))*(.988+.016*cos(15.*T+phase0)+.009*sin(32.*T));
}
float gauss(float q){return exp(-q*q);}
vec3 integrateJet(vec3 base,vec3 axis,float burn,float scale,float phase0,float slice,vec3 view,float z){
 vec3 y=normalize(cross(vec3(0.,0.,1.),axis));
 mat3 local=transpose(mat3(axis,y,cross(axis,y)));
 vec3 O=local*(eye-base);
 vec3 D=local*view;
 float cruise=smoothstep(24.6,31.,T);
 float len=jetLength(burn,scale,phase0);
 float stepX=len/4.;
 float start=slice*stepX-(slice==0.?.123:0.);
 float stop=(slice+1.)*stepX;
 
 float along=z/max(.12,dot(view,-cam[2].xyz));
 float a=dot(D.yz,D.yz)+1.e-9,b=dot(O.yz,D.yz),c=dot(O.yz,O.yz)-.57*.57;
 float d=b*b-a*c;
 if(d<=0.) return vec3(0);
 float u=(start-O.x)/(D.x+1.e-8),v=(stop-O.x)/(D.x+1.e-8);
 float enter=max(.0,max((-b-sqrt(d))/a,min(u,v))),leave=min(along,min((-b+sqrt(d))/a,max(u,v)));
 if(leave<=enter)return vec3(0);
 float stepL=(leave-enter)/14.;
 vec3 p=O+D*(enter+stepL*.5);
 float spacing=scale*(.82+.29*burn+.11*cruise)*(1.+.013*sin(T*10.)+.007*cos(T*25.2));
 vec3 sum=vec3(0.);
 float res=1.-smoothstep(50.,200.,length(O)*38./lens);
 for(int i=0;i<14;++i,p+=stepL*D){
  float x=max(0.,p.x),h=x/len;
  vec3 q=p*vec3(3.8,9.,9.)-vec3(14.*T,phase0,.13*T);
  float turb=(fnoise(q)-.5)*.84+(n(q*3.3)-.5)*.28;
  float edge=length(p.yz)+turb*(.025+.19*h);
  float phase=(x+.052*x*x)/spacing+.038*sin(x*3.7-T*3.5)*h+.035*turb;
  float rd=scale*.361*(1.-.33*h-.15*h*h)*(1.+.054*cos(phase*6.283)*exp(-1.7*h));
  float rr=edge/rd;
  float env=(1.-smoothstep(.76-.35*h,1.06+.21*h,rr))*(1.-smoothstep(.57,1.,h));
  float wave=abs(fract(phase+.01)-.5)*2.;
  float conic=gauss((rr-wave*.87)/(.117+.17*h));
  float disk=gauss(wave/(.105+.108*h))*gauss(rr/.61);
  float cells=(conic*(.81+.57*top)+disk*(3.92+3.55*top))*exp(-1.11*h)*(.32+.68*res);
  float shear=gauss((rr-.8)/.235);
  float amp=exp(-(2.04-.65*top)*h)*(.94+turb*(.33+.8*h));
  vec3 fringe=mix(vec3(.31,.312,.69),vec3(.46,.131,.034),smoothstep(.13,.9,h));
  vec3 core=mix(vec3(2.84,1.19,.49),vec3(.95,.32,.105),smoothstep(.0,.39,h));
  vec3 plume=fringe*(.46+.37*shear)+core*(.33+.93*exp(-x*4.))*(1.-smoothstep(.25,1.16,rr));
  plume+=vec3(.63,.27,.18)*gauss((rr-.38*wave)/.35)*(.45+wave);
  plume+=vec3(2.59,1.39,.51)*cells;
  sum+=plume*amp*env;
 }
 float illumination=burn*(.88+.018*sin(35.*T+phase0))*(1.-.42*top+1.06*smoothstep(45.,48.,T));
 return sum*stepL*illumination*(scale>1.?1.04:1.15);
}
