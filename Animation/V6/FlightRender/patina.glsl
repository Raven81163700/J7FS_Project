// Local X follows airflow. Each aircraft retains the same patina on every frame.
float band(float s,float w){return exp(-sq(s/w));}
void service(vec3 q,bool twin,float dist,inout vec3 paintColor,inout float roughness,inout float metallic){
 float seed=twin?float(airID):U.y;
 float life=hash(vec2(seed,19.));
 float x=q.x,y=abs(q.y),z=q.z;
 float root=twin?1.12:.68;
 float at=twin?4.15:3.72;
 float chord=twin?6.65:5.36;
 float span=twin?4.67:3.94;
 float tail=twin?13.84:11.81;
 float detail=1.-smoothstep(55.,450.,dist*40./lens);
 float carbon=smoothstep(tail-3.65,tail-.12,x)*(1.-smoothstep(.45,1.54,abs(z)))*(1.-smoothstep(root,root+.78,y));
 float joint=band(y-root,.39)*band(z+.075,.32)*band(x-at-chord*.52,chord*.54);
 float belly=smoothstep(.0,.71,-z)*(1.-smoothstep(root,root+.37,y));
 float inlet=band(x-(twin?2.38:.42),1.14)*band(y-root,.38);
 float edge=band(x-at-(y-root)*(twin?1.77:1.367),.066)*step(root,y)*step(y,span);
 float m=1.-.45*smoothstep(.064,.234,abs(paintColor.r-paintColor.g));
 float dry=.034+.26*joint+.12*belly+.16*inlet;
 float oil=0.,chip=0.,fade=.023;
 if(detail>.0){
  vec3 s=q+vec3(7.3,-4.7,3.1)*life;
  float cloudy=fnoise(s*2.17);
  float flow=fnoise(s*vec3(.69,14.,17.));
  float flecks=fnoise(s*vec3(6.,54.,62.));
  float seam=band(fract(x*(twin?.89:1.13)+.316)-.5,.021);
  float bay=band(x-at-chord*.69,1.57)*band(y-root-.47,.79);
  float hinge=band(x-at-chord*.87,.22)*smoothstep(root,root+.35,y);
  float port=band(x-tail+2.13,.87)*band(abs(z)-.23,.34);
  oil=detail*smoothstep(.43,.78,flow)*(bay*.22+port*.24+hinge*.29+seam*.091+joint*.17);
  dry+=detail*(.088*seam+.15*joint+.12*inlet)*cloudy;
  dry*=mix(1.,.24+cloudy+.45*flow,detail);
  carbon*=mix(1.,.39+.76*flow+.48*cloudy,detail);
  fade+=detail*cloudy*cloudy*.143*smoothstep(-.2,.56,z+.29*y);
  chip=smoothstep(.54,.81,flecks)*detail*(edge+.21*seam+.6*hinge);
 }
 float k=m*(.88+.37*life);
 paintColor=mix(paintColor,vec3(.55,.538,.514),fade*k);
 paintColor=mix(paintColor,vec3(.103,.083,.066),dry*k);
 paintColor=mix(paintColor,vec3(.023,.019,.013),k*(.45*carbon+oil));
 paintColor=mix(paintColor,vec3(.44,.438,.421),chip*.73);
 roughness=clamp(roughness+.3*dry+.15*carbon-.31*oil-.13*chip,.22,.89);
 metallic=mix(metallic,.64,chip);
}
