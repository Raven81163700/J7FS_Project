"""139 | Ground batteries and short-lived interception events.
World-space animation in metres and seconds. Timed choreography, no targeting logic.
"""
from flight import v, unit, sat, S, matrix, np, sin, cos, pi, exp

# Event ordinals 0..13 retain the edit and the exact breakup point for aircraft 01.
hits=[(2.1,(-195,79,0),14),(6.1,(-606,163,142),8.4),(11.5,(-42,205,0),12),
 (18.8,(-328,312,0),18),(22.4,(-501,586,90),7.2),(24.8,(-926,233,4),15),
 (27.4,(-1650,314,345),11),(29.6,(-1328,240,296),10),(32.15,(-1990,804,335),10),
 (34.5,(-2090,1008,0),49),(35.8,(-3081,955,319),12),(37.2,(-3521,997,0),67),
 (39.6,(-3786,1162,1253),14),(40.4,(-3976,287,1008),9),
 (12.95,(-882,864,493),11),(17.66,(485,1102,471),11),
 (24.25,(-1209,998,614),8),(30.05,(-681,1462,715),8),(37.77,(-2250,663,842),11)]
hits=[(t,v(*p),size) for t,p,size in hits]
# Each prop has its own rail and travels to one locked world-space cue.
_cues=[(.83,(-158,92),0,1),(5.65,(-379,392),1,14),(10.99,(209,558),0,15),
 (17.49,(-191,298),0,4),(16.36,(-672,287),1,16),(20.55,(-1038,179),0,6),
 (22.09,(-1089,682),1,17),(24.88,(-1403,419),0,8),(27.84,(-2273,686),1,10),
 (29.25,(-1728,223),1,18),(30.81,(-3202,599),1,12),(32.02,(-3246,143),0,13)]
sams=[]
for start,xy,kind,j in sorted(_cues):
 end,target,_=hits[j]
 sams.append((start,end-start,v(*xy,3.35+kind*.88),target,kind,j))
_air={row[-1] for row in sams}
_length=(5.44,6.92)
# Integrals of two animated throttle ramps. The first hint of motion follows the flash.
def _clock(u,kind):
 h=.684 if kind==0 else .796
 k=.47 if kind==0 else .28
 x=min(u/h,1.)
 return (h*(k*(x*x-x**3/3)+(1-k)*(x**3-.5*x**4))+max(0.,u-h))/(1-h*(.5-k/6))

def _route(path):
 a,L,p,q,kind,j=path
 delta=q-p
 side=unit(v(-delta[1],delta[0],0))
 arc=v(0,0,min(.26*delta[2]+17,129))+side*((36+20*kind)*sin(2.75*j))
 if j==1:arc=v(0,0,20)+side*1.25
 u=np.linspace(0,1,192)
 X=u[:,None]*delta+(4*u*(1-u))[:,None]*arc
 dist=np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))
 return delta,arc,u,np.r_[0,dist/dist[-1]]
_routes={path[-1]:_route(path) for path in sams}
def _sample(path,t):
 t0,L,p,q,k,j=path
 delay=.13+k*.067
 dt=sat((t-t0-delay)/(L-delay))
 d,b,U,F=_routes[j]
 u=np.interp(_clock(dt,k),F,U)
 return p+d*u+b*(4*u*(1-u)), unit(d+b*(4-8*u))
def sampos(path,t):return _sample(path,t)[0]
def _axes(D):
 y=unit(v(-D[1],D[0],0))
 return np.stack((D,y,np.cross(D,y)),axis=1)
def missile_matrix(path,t):
 p,d=_sample(path,t)
 end=path[0]+path[1]
 return matrix(_axes(d)*max(.00001,1-S(end,end+.044,t)),p)

def build_missile(tri,kind):
 L=_length[kind]; r=.189+.035*kind
 white=(192,192,179);rim=(85,85,79);red=(149,65,36)
 rings=[]
 for x,w,c in [(-.5,.78,rim),(-.487,1,rim),(-.435,1,white),(-.418,1,red),
               (-.29,1,white),(-.27,1,rim),(.195,1,white),(.21,1,red),(.292,1,white),
               (.363,.85,white),(.42,.59,(134,142,135)),(.5,.013,(141,149,144))]:
  ring=[(L*x,w*r*cos(i*pi/6),w*r*sin(i*pi/6)) for i in range(12)]
  if rings:
   last=rings[-1]
   for i in range(12):
    tri(last[i-1],last[i],ring[i],c);tri(last[i-1],ring[i],ring[i-1],c)
  rings.append(ring)
 for i in range(12):
  tri((-L*.5,0,0),rings[0][i],rings[0][i-1],(28,30,30))
 for i in range(4):
  a=pi*(i*.5+.25);d=v(0,cos(a),sin(a))
  for x,w,y in ((-.49,.196,3.07),(.075,.139,1.96)):
   def pt(f,u):return tuple(v((x+f*w)*L,0,0)+d*r*u)
   tri(pt(0,.92),pt(1,.92),pt(.29,y),white)
   tri(pt(.29,y),pt(0,y),pt(0,.92),rim)
def build_launcher(tri,path):
 p,d=_sample(path,path[0]);R=_axes(d)
 H=_axes(unit(v(d[0],d[1],0)))
 def box(center,axes,half,rgb):
  pts=[center+axes@(v(x,y,z)*half) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
  for a,b,c,e in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)):
   tri(pts[a],pts[b],pts[c],rgb);tri(pts[a],pts[c],pts[e],rgb)
 base=v(p[0],p[1],0)
 box(base+v(0,0,.38),H,(3.51,1.77,.31),(80,81,72))
 box(base+v(0,0,1.01),H,(2.15,1.23,.39),(59,64,52))
 for side in (-1,1):
  box(base+H[:,1]*1.46*side+v(0,0,.72),H,(3.23,.29,.54),(43,45,42))
  box(base+H[:,1]*.61*side+v(0,0,(p[2]+.61)*.5),H,(.44,.14,(p[2]-.67)*.5),(100,101,74))
 box(p-.58*R[:,2],R,(_length[path[4]]*.45,.63,.19),(69,78,69))
 box(p-.33*R[:,2],R,(_length[path[4]]*.47,.16,.081),(123,122,105))

def descent(j,t):
 tb,p,r=hits[j]
 u=max(0.,tb-t)
 # Incoming silhouettes are already moving when they emerge from cloud.
 if j==1: return p+v(-60,96,54)*u
 if j in _air: return p+v(-102+68*cos(j),43*sin(4*j),84+27*sin(j))*u
 return p+v(-104+58*cos(j),51+32*sin(j),211+24*cos(j))*u+v(0,0,-4.2*u*u)

def _plume(t,path,puff,strip,glow):
 t0,L,p,tar,k,j=path
 age=t-t0
 if age<0 or age>L+6.55:return
 end=t0+L
 x,d=_sample(path,t)
 G=_length[k]*.5
 exit=x-d*G
 rail=p-_sample(path,t0)[1]*G
 pulse=S(0,.076,age)*(1-S(.16,.68,age))
 if age<.68:
  glow(rail,8.65,pulse*4.6,.82)
  puff(rail,2.96,1,pulse*.85,j,.12)
 # Launch dust lingers at the pad. Gray exhaust spreads higher and blows downwind.
 if age<6.5:
  for i in range(12):
   u=age-.054*i
   if u<=0:break
   b=sin(i*2.37+j)
   a=1-exp(-u*1.42)
   q=rail+v((-2.4+5.4*b)*a-1.2*u,(1.7+4.6*cos(i*2.37))*a+.42*u,0)
   q[2]=.38+(1.5+.83*b)*u*(1 if i%3 else .26)
   puff(q,(1.3+3.8*a+.82*u)*(.97+.28*b),2,.86*S(0,.15,u)*(1-S(1.06,5.74,u)),j+i,.12 if i%3==0 else .76)
 if age<L:
  strength=S(0,.078,age)*(.98+.025*sin(43*t+j))*(1-.35*S(.5,.89,age/L))
  glow(exit,2.42+k*.36,3.45*strength,.81)
  strip(exit,exit-d*(4.9+1.8*k),.34,.81,6,.89*strength,j,.7)
 # Birth times stay fixed. Each smoke knot leaves the motor, then moves independently.
 then=None;w0=0; step=.063 if j==1 else .085
 for i in range(max(0,int((age-6.51)/step)),int(min(age,L)/step)+2):
  ts=min(t0+step*i,t,end)
  elapsed=t-ts
  if ts<t0+.065:continue
  point,ax=_sample(path,ts)
  b=sin(ts*3.77+j)+.53*sin(ts*9.3+j*3)
  p1=point-ax*(G+2.5*(1-exp(-elapsed*5)))+v(-1.43+.31*b,.56+.45*cos(ts*2.75+j),.71+.35*b)*elapsed
  p1[2]=max(.64,p1[2])
  w=(.44+1.23*elapsed**.77)*(.99+.095*b)
  op=(1-S(1.05,6.44,elapsed))*(1-.42*S(.25,.74,(ts-t0)/L))
  if then is not None and np.dot(p1-then,p1-then)>.002:
   strip(then,p1,w0,w,4,.65*op,j,.91)
  if i%2==0:
   puff(p1,1.43*w,2,.29*op*S(0,.2,elapsed),j*14+i,.84)
  then=p1;w0=w
  if ts>=min(end,t):break

def _event(t,j,puff,strip,glow,smoke,fireball):
 tb,p,r=hits[j]
 dt=t-tb
 air=j in _air
 land=p[2]<6
 if dt<0:
  life=2.52 if air else 3.69
  if dt< -life:return
  alpha=S(-life,-life+.53,dt)
  head=descent(j,t)
  glow(head,2.88 if air else 5.3,1.91*alpha,.35)
  strip(descent(j,t-(.11 if air else .19)),head,.13,.79 if air else 1.32,5,3.22*alpha,j,.52)
  if not air:
   strip(descent(j,t-.58),head,.91,1.74,4,.31*alpha,j,.25)
  return
 if dt>(6.8 if air else 12.):return
 # The flash precedes the plume, most of the expanding cloud is already cool.
 active=.62 if air else (1.37 if not land else 2.38)
 hot=1-S(.03,active,dt)
 u=1-exp(-dt*(6.0 if air else 3.3))
 core=p+v(-1.96,.64,.29*r if land else .71)*dt
 if dt<active:
  glow(core,r*(1.7+u),8.2*exp(-dt*11)+hot*.92,.81)
  for i in range(6 if air else 12):
   d=v(cos(i*2.135+j),sin(i*2.135+j),sin(i*3.32+j))
   if land:d[2]=abs(d[2])+.22
   q=core+d*r*(.41+.16*sin(i*3.3))*u
   puff(q,r*(.37+.146*cos(i*1.48))*u+.23,1,hot*(.9 if air else 1.25),i+j*22,dt*.71)
 if land:
  fireball(p,r*.41,j)
  smoke(p,r*.55,j,min(13,2+int(dt*2.3)),.93)
  for i in range(7):
   a=i*pi*2/7+.37*j
   q=p+v(cos(a),sin(a),.06)*r*(1.48*u+.37*dt)
   puff(q,r*(.36+.36*u+.18*dt),2,.61*S(0,.39,dt)*(1.-S(.86,4.7,dt)),i*1.17+j,.18)
 for i in range(7 if air else 10):
  d=v(sin(4*i+j),cos(i*3.61),sin(i*7.81)*.59+.35)
  site=core+d*r*(.59*u+.111*dt)
  puff(site,r*(.37+.32*u+.14*dt),0,.76*S(.04,.42,dt)*(1-S(1.98,6.4,dt)),i+j*13,dt+.38)
 if dt<3.14:
  for i in range(12 if air else 27):
   d=v(sin(43.33*i+j),cos(i*5.244),sin(i*7.877)+(1.19 if land else .26))
   d*=min(72.,3.41*r)*(.83+.37*cos(i*4.4))
   def frag(u):return p+d*u/(1.+u*.38)+v(-1.4*u,.4*u,-4.905*u*u)
   a=frag(dt)
   if a[2]<0 or dt<.006:continue
   f=1-S(.39+abs(sin(i)),2.21+.84*cos(3*i),dt)
   strip(frag(max(0,dt-.067)),a,min(.13,r*.011),min(.44,r*.026),5,2.28*f,i,.23)
   if i%3==0:strip(frag(dt*.49),a,.4+.26*dt,.21,4,.61*(1-S(.88,3.14,dt)),i,.17)

def draw_battle(t,eye,puff,strip,glow,smoke,fireball):
 for path in sams:_plume(t,path,puff,strip,glow)
 for j in range(len(hits)):_event(t,j,puff,strip,glow,smoke,fireball)
 # Infrequent tracer groups, anchored to the ground throughout the camera move.
 for j,(a,xyz,xyz2) in enumerate([
    (4.08,(-482,147,3),(-210,35,94)),(10.22,(147,255,3),(-162,34,101)),
    (21.18,(-498,228,3),(-142,76,126)),(25.36,(-954,292,3),(-138,78,221)),
    (28.87,(-1444,518,3),(-108,52,207)),(34.6,(-2134,329,3),(-124,114,238)),
    (36.85,(-2504,632,3),(-150,102,265))]):
  u=t-a
  if u<=0 or u>.95:continue
  p=v(*xyz);d=v(*xyz2)
  for i in range(3):
   dt=u-.098*i
   if dt<=0 or dt>.72:continue
   q=p+(d+v(i*.57,i*.42,-1.3*i))*dt
   strip(q-d*min(.025,dt),q,.066,.205,5,2.76*(1-S(.31,.71,dt)),i,.22)
