in vec3 P,N,skin;
flat in int airID;
in vec2 U;
in vec4 color,metal;
uniform sampler2D paint,rmap,nmap;
uniform sampler2DShadow shadow,cityMap;
uniform mat4 citySV;
uniform int tex,damaged;
uniform vec3 craters[32];
uniform vec4 fires[32];
out vec4 frag;
float occ(vec3 p,vec3 n){
 vec3 k=(SV*vec4(p+n*.009,1)).xyz*.5+.5;
 if(any(greaterThan(abs(k-.5),vec3(.499))))return 1.;
 k.z-=.00028;
 return .25*(texture(shadow,k+vec3(.00029,.00029,0))+texture(shadow,k+vec3(-.00029,.00029,0))+texture(shadow,k+vec3(.00029,-.00029,0))+texture(shadow,k+vec3(-.00029,-.00029,0)));
}
vec3 bump(vec3 nor,vec3 p,vec2 u){
 vec3 q1=dFdx(p),q2=dFdy(p);
 vec2 st1=dFdx(u),st2=dFdy(u);
 vec3 S=cross(q2,nor)*st1.x+cross(nor,q1)*st2.x;
 vec3 B=cross(q2,nor)*st1.y+cross(nor,q1)*st2.y;
 vec3 nm=texture(nmap,u).xyz*2.-1.;
 float w=inversesqrt(max(1e-10,max(dot(S,S),dot(B,B))));
 return normalize(nor*max(.5,nm.z)+.77*w*(nm.x*S+nm.y*B));
}
/* SERVICE */
void main(){
 vec3 V=normalize(eye-P);float dis=length(eye-P);
 vec3 nor=normalize(N);
 vec3 base=color.rgb;
 float rough=metal.x,met=metal.y,e=metal.z;
 bool twin=tex>=3;
 bool fighter=twin||(tex<0&&U.x>.5);
 bool fleet=tex==-2;bool earth=tex<0&&!fighter;if(earth&&!fleet&&eye.z>1270.)discard;bool glass=color.a<.6;
 if(tex>0&&tex<4){
  vec4 p=texture(paint,U);
  if(p.a<.2&&!glass)discard;
  base=pow(p.rgb,vec3(2.2));
  if(tex==3){
   vec3 orm=texture(rmap,U).rgb;
   base*=mix(.43,1.,orm.r);rough=orm.g;met=orm.b;
   nor=bump(nor,P,U);
  }
  if(tex==2){
   rough=texture(rmap,U).r;
   nor=bump(nor,P,U);
  }
 }
 if(fighter&&!glass&&e<.01)service(skin,twin,dis,base,rough,met);
 if(twin&&damaged==1&&T>54.42){
  float grit=fnoise(skin*5.8)+fnoise(skin*13.)*.41;
  float localHeat=band(skin.x-9.,2.1)*band(skin.y-1.,1.12)*smoothstep(54.42,54.59,T);
  base*=1.-.91*smoothstep(.08,.6,localHeat*grit);
  rough+=.24*localHeat;
  float charred=localHeat*smoothstep(.8,.98,grit); base=mix(base,vec3(.53,.08,.009),charred);e+=charred*8.;
 }
 if(tex==2&&!glass){
  vec3 a=transpose(mat3(body))*(P-body[3].xyz)-vec3(0.,0.,1.604);
  if(a.z>-.77&&a.x>-.37&&a.x<12.17){
   float b=abs(a.y);
   float w=band(b-.695,.32)*band(a.x-6.69,2.53)*band(a.z,.39);
   float lower=1.-smoothstep(-.62,.17,a.z);
   float panel=band(a.x-7.36,1.92)+.7*band(a.x-3.23,.72);
   float fumes=smoothstep(8.86,11.72,a.x)*band(b,.88)*band(a.z,.78);
   float flow=fnoise(a*vec3(.98,9.,14.));
   float speck=fnoise(a*vec3(5.2,40.,45.));
   float hot=smoothstep(.38,.81,flow*.74+speck*.26);
   float dust=(.26*w+.17*lower*panel+.09*band(a.x,.36)+.075*band(a.z-.1,.68)*panel)*(.39+.94*fnoise(a*2.2));
   float oil=hot*(w*.31+lower*panel*.27+.41*fumes);
   float mask=1.-.64*smoothstep(.09,.37,base.r-base.g);
   base=mix(base,vec3(.132,.087,.051),dust*mask);
   base=mix(base,vec3(.027,.021,.016),mask*(oil+.14*fumes));
   rough=clamp(rough+.29*dust-.22*oil+.1*fumes,.21,.86);
  }
 }
 if(dot(nor,V)<0.)nor=-nor;
 vec3 H=normalize(V+sun);
 float a=dot(nor,sun);
 vec3 r=reflect(-V,nor);
 float shine=1.;
 if(earth){
  if(!fleet&&P.z>=-.061&&P.z<.25&&e>=0.&&P.x<110.&&P.x>-4800.&&P.y<1900.&&P.y>-150.){
   for(int i=0;i<32;i++){
    vec2 off=P.xy-craters[i].xy;
    if(dot(off,off)<craters[i].z*craters[i].z*.86)discard;
   }
  }
  if(e<-.5){rough=e< -1.5?.185:.51;e=0.;}
  vec2 uv=P.xy+vec2(1.1,2.05)*P.z;
  if(P.z<-.042 && P.z>-.06){
   float grass=fnoise(vec3(uv*.006,3.7));
   vec2 block=uv*mat2(.78,-.616,.616,.78)*vec2(.008,.004);
   vec2 cell=abs(fract(block)-.5);
   float crop=hash(floor(block)*.072);
   base=mix(vec3(.036,.042,.023),vec3(.205,.157,.088),.42*crop+.58*grass);
   base*=.38+.82*grass+.44*fnoise(vec3(uv*.067,4.));
   if(cell.x>.485 ||cell.y>.492)base*=.37;
  }
  float a1=n2(uv*39.58),a2=fnoise(P*.7),a3=fnoise(P*.553+sin(P*.318));
  float wet=smoothstep(.47,.78,a2*.54+a3*.29+fnoise(P*.087)*.24);
  base*=max(.14,1.+(a1-.5)*1.34+(a2-.5)*.73+(a3-.5)*.71-wet*.39);
  if(P.z<.04){
   shine=.029+.29*wet;
   rough=mix(.64,.27,wet);
   nor=normalize(nor+vec3((a1-.5)*.081,(a3-.5)*.086,0.));
  }
 }
 float fres=pow(1.-sat(dot(nor,V)),4.);
 float shadowing=occ(P,nor);if(!earth&&eye.z>500.)shadowing=mix(shadowing,1.,.61);
 if(earth&&P.z<.05){
  vec3 proj=(citySV*vec4(P,1.)).xyz*.5+.5;
  if(all(lessThan(abs(proj-.5),vec3(.499))))shadowing*=.22+.78*texture(cityMap,proj-vec3(0,0,.0004));
 }
 float lit=sat((a+.05)/1.05)*shadowing;
 vec3 key=mix(vec3(2.95,1.39,.585),vec3(2.9,2.42,2.03),top);
 float ao=1.;
 vec3 loc=transpose(mat3(body))*(P-body[3].xyz);
 if(earth){
  vec3 q=(P-hero)*vec3(.19,.45,.63);
  ao*=1.-.90*exp(-dot(q,q));
  for(int i=0;i<3;i++){
   vec3 w=loc-(i==0?vec3(2.,0,0):vec3(6.987,i==1?1.35:-1.35,0));
   ao*=1.-.92*exp(-dot(w,w)*6.);
  }
  if(P.z<.1)ao*=.84;
 }else if(fighter){
  ao*=.83+.17*smoothstep(-.85,.5,skin.z);
 }else{
  ao*=.73+.27*smoothstep(0.,1.8,loc.z);
  if(abs(loc.y)<.69 && loc.x<3.6&&loc.x>1.4&&loc.z>1.95&&!glass)ao*=.62;
 }
 vec3 fill=mix(vec3(.152,.133,.126),amb,nor.z*.5+.5);
 fill+=vec3(.49,.56,.67)*top;
 vec3 direct=fill*ao+key*lit;
 float gloss=clamp(2./pow(max(.16,rough),4.)-2.,4.,1300.);
 float highlight=pow(sat(dot(H,nor)),gloss)*(gloss+2.)*.018*shadowing;
 vec3 env=mix(vec3(.089,.072,.055),mix(haze(r),vec3(.114,.234,.38),smoothstep(.0,.6,r.z)),smoothstep(-.2,.16,r.z));
 vec3 rf=mix(vec3(.043),base,met);
 if(earth && P.z<.07)direct*=vec3(.62,.73,.81);
 vec3 col=base*direct*(1.-.57*met)+mix(rf,vec3(.91),fres)*(env*(1.-rough*.81)+key*highlight)*shine;
 if(glass)col=env*vec3(.58,.77,.93)+key*highlight*.7;
 if(e>0.)col+=base*e;
 if(twin&&(damaged==0||T<54.42)&&skin.x>13.33&&length(vec2(abs(skin.y)-.523,skin.z))<.427)col+=vec3(2.21,.61,.115);
 if(!fighter&&!earth && loc.x>8.895 && loc.x<12.115 && length(loc.yz-vec2(0,1.604))<.391)
  col+=vec3(2.19,.69,.16)*jet*jet*(1.+.12*sin(24.*atan(loc.y,loc.z-1.604)));
 if(eye.z<180. || !earth){
  vec3 L=vec3(0.);
  for(int j=0;j<32;j++){
   vec3 delta=fires[j].xyz-P;
   float w=fires[j].w;
   float d=dot(delta,delta);
   L+=ember*(max(0.,dot(delta,nor)*inversesqrt(d+.001))+.14)*w*w/(d+.1*w*w+.1);
  }
  col+=L*(base+.044);
 }
 vec3 q=loc-vec3(11.6,0,.97);
 float b=fire*(1.+.11*sin(T*89.))*(1.+2.9*exp(-abs(T-15.08)*13.));
 col+=vec3(1.,.34,.065)*(base+.11)*(b*7.+jet*1.7)/(1.+dot(q,q))*(.25+sat(dot(normalize(-q),transpose(mat3(body))*nor)));
 col+=vec3(1.,.45,.18)*fres*sat(dot(-V,sun))*shadowing*(earth?.034:.19);
 if(earth&&P.z<-.043&&dis>3800.)col=mix(col,haze(-V)*.57,smoothstep(3800.,8400.,dis));
 if(earth&&!fleet&&P.z>160.)col=col*.67+base*e*1.25;
 if(earth&&P.z>2.5&&P.y>391.&&dis>98.&&abs(nor.z)<.25&&P.z<146.){
   vec2 room=vec2((P.x+P.y)*.332,P.z*.308);
   vec2 size=fwidth(room);
   vec2 frac=abs(fract(room)-.5);
   vec2 window=vec2(1.)-smoothstep(vec2(.331,.277)-size*.43,vec2(.331,.277)+size*.43+.0002,frac);
   float row=hash(vec2(floor((P.x-P.y)*.03),floor(P.z*.308)));
   float on=hash(floor(room)*.512);
   float gate=1.-smoothstep(1100.,2450.,dis);
   float reflection=.15+.74*pow(sat(dot(normalize(r),sun)),3.);
   col=mix(col,col*(.2+.19*row)+vec3(.051,.071,.107)*reflection+vec3(.42,.249,.102)*smoothstep(.959,.988,on),window.x*window.y*gate);
   col*=1.-.21*(1.-smoothstep(.0,.064+size.x,frac.x));
  }
 float fogFade=fleet?smoothstep(43.75,45.3,T)*smoothstep(1630.,1725.,P.z):earth?(1.-smoothstep(1060.,1267.,eye.z)):1.;
 if(earth&&P.z<0.)fogFade*=1.-smoothstep(5700.,11200.,dis);
 vec3 aerial=fog(col,P);
 if(fleet&&earth){
  vec3 mist=mix(vec3(.45,.56,.71),vec3(.15,.26,.46),smoothstep(.0,.52,-V.z));
  aerial=mix(mist,col,exp(-dis*.000244));
  fogFade*=1.-smoothstep(4400.,9400.,dis);
 }
 vec4 projected=VP*vec4(P,1.);
 vec2 st=.5+.5*projected.xy/projected.w;
 float through=transmission(st,dis);
 if(through<.999)aerial=mix(textureLod(skyColor,st,0.).rgb,aerial,through);
 frag=vec4(aerial,glass?min(.94,color.a+.16+fres*.6):fogFade);
}

