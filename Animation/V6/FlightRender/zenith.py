"""Above the deck | timed camera choreography. Positions in world metres.
Flights share their leader's curved path with staggered spacing. All events are fixed animation cues.
"""
from flight import *
flights=[]
# clock, centre, velocity, lateral acceleration, number, stagger, width, interception on lead
def section(clock,p,d,b,n=3,gap=69,width=44,hit=False):
 P=v(*p);D=v(*d);along=unit(D);side=unit(np.cross(along,v(0,0,1)))
 for i in range(n):
  j=(i+1)//2;s=(-1 if i%2 else 1)*j
  q=P-along*(j*gap)+side*width*s+v(0,0,s*9)
  flights.append((clock,q,D,side*b,s,hit and not i))
section(54.42,track(54.42)+v(-4,62,22),(-255,-9,39),4.3,1,hit=True)
section(46.86,(-4845,822,2040),(-219,-65,22),5,3)
section(47.6,(-5590,1650,2280),(207,-105,29),-3,3)
section(49.2,(-5700,246,2460),(-171,-145,29),-4,3)
section(50.65,(-5990,77,2670),(-177,160,-34),5,2,hit=True)
section(51.8,(-6900,823,2830),(197,-129,46),-6,4)
section(51.7,(-6320,-147,2950),(-245,31,16),3,3)
section(52.62,(-7010,520,2450),(133,-217,-38),6,3,hit=True)
section(55.54,(-6850,1600,1820),(192,-110,31),5,3)
section(59.86,(-7460,99,3227),(-338,-16,14),-6,1)
section(60.4,(-7780,824,3322),(225,65,36),-5,3,hit=True)
section(60.4,(-8430,1280,3040),(-250,-45,9),5,4)
section(60.21,(-8370,1605,3700),(-196,-168,8),-5,3)
section(63.16,(-9160,148,3210),(-138,206,-40),5,3,hit=True)
section(63.8,(-9230,312,3475),(-248,65,19),6,3)
section(65.6,(-9500,-14,3430),(-236,-64,18),-6,3)
section(65.5,(-9800,293,3320),(-164,-180,-24),4,4)
section(65.12,(-10240,811,3345),(48,-238,41),6,3,hit=True)
section(65.68,(-10940,181,3000),(204,126,61),-4,3)
section(66.97,(-10230,127,3355),(107,215,-10),-4,2,hit=True)
section(66.3,(-11320,1310,3710),(-211,-128,-12),3,4)
section(69.3,(-10350,617,3630),(-267,66,34),-5,3)
section(70.48,(-11110,736,3745),(193,-107,11),3,2,hit=True)
section(71.5,(-11700,355,3930),(-245,40,52),4,4)
section(72.61,(-12570,1252,3950),(-128,-198,-50),-6,3,hit=True)
section(72.1,(-12980,562,3750),(174,185,49),5,3)
section(49.6,(-5430,430,2570),(-243,-13,34),6,3,47,36)
section(51.6,(-6840,392,3010),(-244,67,28),-6,3)
section(62.99,(-8940,269,3215),(-231,36,53),-3,3,58,47)
section(64.7,(-9220,112,3375),(-245,33,-19),-8,3,48,39)
section(67.42,(-9990,393,3565),(-221,-82,23),7,3)
section(70.56,(-10700,167,3645),(-248,9,47),-4,3)
victims=[i for i,f in enumerate(flights) if f[-1]]
def position(i,t):
 import duel
 if i in duel.leads:return duel.path(i,t)
 clock,p,d,a,s,hit=flights[i]
 u=t-clock
 if hit and u>0:
  if i==0:
   k=(1-exp(-.157*u))/.157
   return p+d*k+v(0,3.63*u*u,-5.93*u*u-54*(u-k))
  k=(1-exp(-.21*u))/.21
  return p+d*k+v(-1.2*u*u,4.6*u*u,-4.905*u*u-27*(u-k))
 return p+d*u+a*(18*log(cosh(u/4.24)))+v(0,0,2.9*sin(.78*u)*s)
def basis(i,t):
 import duel
 clock,p,d,a,s,hit=flights[i];u=t-clock
 vel=position(i,t+.015)-position(i,t-.015)
 b=atan2(np.linalg.norm(a),9.81)*(1 if a[1]>0 else -1)*(-1 if d[0]<0 else 1)/cosh(u/4.24)**2
 if i in duel.leads:b=duel.bank(i,t)
 yaw=atan2(-vel[1],-vel[0]);pitch=atan2(vel[2],hypot(*vel[:2]))+.029
 if hit and u>0:
  if i==0:
   b+=2.85*(u-(1-exp(-u*2.4))/2.4);pitch-=.5*S(0,1.65,u)+.064*sin(4*u);yaw+=.14*sin(u*2.7)
   return rot(b,pitch,yaw)
  b+=2.67*(u-(1-exp(-u*3.1))/3.1);pitch-=.38*S(.0,1.45,u)+.17*sin(5*u);yaw+=.24*sin(u*3.3)
 return rot(b,pitch,yaw)
def pose(i,t):
 R=basis(i,t)
 return matrix(R,position(i,t)-R@v(5.4,0,0))
def shed(i,t,j):
 clock,p,d,a,s,hit=flights[i]
 u=max(0.,t-clock-(.082+.255*j if not i else .035*j))
 if not u:return pose(i,t)
 R0=basis(i,t-u);C=v(8.05,2.51,0) if not j else v(11.1,0,1.)
 if not i:C=v(8,2.26,-.21) if not j else v(12.9,0,1.8)
 R=R0@rot(u*(3.2-j),-u*4.7,u*(1.6+3*j))
 k=(1-exp(-(.51+.17*j)*u))/(.51+.17*j)
 return matrix(R,pt(pose(i,t-u),C)+k*(d+v(6,12-24*j,11-5*j))+v(0,0,-4.905*u*u)-R@C)
def bake():
 import stage,bpy
 fleet=stage.collection('06   /   云上战区   •   HIGH COVER')
 model=bpy.data.objects['Interceptor 01'].data
 def damaged(tri,part):
  def collect(a,b,c,col):
   x,y,z=(np.array(a)+b+c)/3
   k=1 if y>1.3 and x>3 else 2 if x>8 and z>.66 else 0
   if part==k:tri(a,b,c,col)
  stage.wingman(collect)
 pieces=[]
 for k in range(3):
  obj,_=stage.mesh_geo('Struck / %d'%k,lambda tri:damaged(tri,k),fleet)
  pieces.append(obj.data)
  bpy.data.objects.remove(obj,do_unlink=True)
 for i,(clock,p,d,a,s,hit) in enumerate(flights):
  frames=set(range(1045,1756,6))|{1753}
  if hit:frames.update(range(int(24*clock)-2,min(1754,int(24*clock)+180),2))
  for k,data in enumerate(pieces if hit else [model]):
   o=stage.add('High %02d | '%i+['Fuselage','Starboard','Fin'][k],data,fleet)
   o['sortie']=True
   stage.animate(o,lambda t:shed(i,t,k-1) if k else pose(i,t),sorted(frames),False)
   stage.linear(o);o.hide_set(True);o.hide_render=True
 return len(flights)
# Film effects. Thin linear tails and clumped smoke are emitted along previous transforms.
def draw(t,eye,cam,puff,strip,glow,fireball,engine):
 import bpy
 scene=bpy.context.scene
 if t>24:
  M=np.array(scene.objects['J8F | Cover'].matrix_world)
  if np.linalg.norm(eye-M[:3,3])<1600:
   for side in (-1,1):
    end=pt(M,v(14.02,.523*side,0))
    burn=.79+.117*cos(.89*t)+.055*sin(1.86*t)+.02*sin(t*11+side)
    engine(end,M[:3,0],burn,side*1.95,1.043)
    glow(end,.79,.58)
 fade=S(44.95,46.65,t)
 if not fade:return
 def visible(p,r=0):
  x,y,z=(p-eye)@cam[:3,:3]
  return -z+r>0 and abs(x)<-z*.76+r and abs(y)<-z*.53+r
 for i,(clock,p,d,a,s,hit) in enumerate(flights):
  u=t-clock
  if abs(u)>11.5:continue
  site=position(i,t)
  dist=np.linalg.norm(eye-site)
  if dist>5200 or not visible(site,1900):continue
  power=fade*S(4900,1600,dist)*S(11.5,7.9,abs(u))
  if power<.003:continue
  if not hit or u<0:
   axis=basis(i,t)[:,0]
   twin=scene.objects['High %02d | Fuselage'%i].get('airframe') in ('J8F','J8F Strike')
   for side in ((-1,1) if twin else (0,)):
    end=site+axis*(8.62 if twin else 6.56)+basis(i,t)[:,1]*(side*.523)
    if twin:
     engine(end,axis,power*(.81+.12*sin(.83*t+i)),i+side*.92,1.043)
    else:strip(end,end+axis*3.8,.42,.18,5,power*2.39,i,.41)
    glow(end,1.1 if twin else 1.56,power*(1.1 if twin else 1.83))
   if cos(5*t+i)>.939:glow(site+v(0,0,1.1),1.7,1.31*power)
  # Aerodynamic condensation, lit from the horizon. Vary water content across air masses.
  duration=2.4+(i%5)*.85
  if i==0:duration=1.95
  prev=None
  for j in range(26):
   h=.066+duration*(j/25)**1.42
   stamp=t-h
   if hit and stamp>=clock:continue
   pt0=position(i,stamp)+v(-1.36*h,.34*h,.18*h*sin(i+stamp*2.3))
   width=.41+1.22*h**.82
   if prev is not None and visible(pt0,110):
    alpha=power*(.26+.096*cos(i))*S(duration,.15*duration,h)*S(.06,.29,h)
    strip(prev,pt0,wr,width,9,alpha,i,h)
   prev=pt0;wr=width
  if not hit:continue
  if u<0 or u>8.2:continue
  if not i:
   # Strike behind the cockpit. Keep the nose readable through the first roll.
   p=pt(pose(0,clock),v(8.8,1.38,.18))
  flash=exp(-u*6.3)
  glow(p,(.27 if not i else 1.)*(27+28*S(0,.2,u)),power*(flash*8+1.5*exp(-2*u)),.22)
  for j in range(16):
   a=j*2.4
   c=p+d*.23*(1-exp(-u*3.72))+v(11*cos(a)-u*4,13*sin(a*1.63),10*sin(a)+u*6)*S(-.07,.46,u)
   r=(4.3+5.41*S(0,.62,u)+u*3.8)*(.71+.34*sin(j))
   if not i:c=p+.26*(c-p);r*=.24
   puff(c,r,0,power*S(.01,.39,u)*S(4.6,.92,u),2*j,.14+u)
   puff(c,r*(.72+.62*flash),1,power*S(1.04,.12,u),j,u*.72)
  # Ejecta maintain their initial velocity, diverge and fall.
  for j in range(24 if not i else 43):
   dv=v(59*sin(17*j),68*sin(33*j+.7),68*cos(7.63*j))
   drag=.26+(j%8)*.136
   def sh(a):return p+(d+dv)*((1-exp(-a*drag))/drag)+v(0,0,-4.905*a*a)
   q=sh(u)
   if not i:strip(sh(max(.0,u-.012)),q,.016,.044+(j%4)*.012,5,3.6*power*S(.69,.083,u),j,j%3*.24)
   else:strip(sh(max(.0,u-.025)),q,.027,.123+(j%4)*.066,5,6*power*S(1.93,.26,u),j,j%3*.24)
   if j%6==1:
    for h in range(27):
     at=u-.012*h
     if at<0:break
     strip(sh(at),sh(at+.012),.39+h*.062,.34+h*.062,4,.67*power*(1-h*.037)*S(2.,.66,u),j,.11)
  # Continuous burning fall. Emit at fixed time intervals so knots move only with the wind.
  q=site
  if q[2]>1630:
   q=pt(pose(i,t),v(8.,0,0))
   glow(q,4.2 if not i else 7.8,1.82*power,.13)
   puff(q,1.12 if not i else 2.16,1,.95,i,.1)
  if not i:
   # Hot oil at the broken root entrains in a short turbulent wake, then darkens.
   root=pt(pose(i,t),v(8.24,1.14,.12))
   for n in range(7):
    h=sin(t*24+4*n)
    spot=pt(pose(i,t),v(7.81+.59*n,1.05+.18*h,.33+.37*sin(n*3+t*18)))
    puff(spot,(.65+.25*h+.76*exp(-u*3)),1,.87,n,.21+.11*h)
   front=root
   for j in range(min(int(u*157)+1,270)):
    stamp=floor(t*157)/157-j/157;age=t-stamp
    if stamp<clock:break
    R=pose(i,stamp)
    q=pt(R,v(8.24,1.14,.12))+v(-2*age,.54*sin(77*stamp),3*age+.71*cos(51*stamp))*S(.0,.05,age)
    r=(.68+5.6*age**.55)*(.97+.22*sin(131*stamp)+.15*cos(243*stamp))
    w=S(1.63,.61,age)
    if age>.002:strip(front,q,r,r*.94,4,w*.94,i,.0)
    puff(q,r*1.33,0,w*.86*S(.002,.029,age),stamp*2.1,.87+age*3)
    if age<.038:
     puff(q,r*1.14,1,S(.039,.011,age)*.94,stamp*8.,age*17)
    front=q
   continue
  prev=q
  for j in range(min(int(u*72)+1,306)):
   stamp=floor(t*72)/72-j/72;age=t-stamp
   if stamp<clock:break
   q=(pt(pose(i,stamp),v(9.6,1.04,.05)) if i==0 else position(i,stamp))+v(-2.5*age, .4*age+sin(stamp*16)*1.1,3*age+1.75*sin(stamp*20))*min(1.,age*6)
   if age<.025:continue
   r=1.96+age**.69*7.52+sin(stamp*9.)*1.27
   if not i:r*=.56
   w=power*S(4.24,1.47,age)*S(1640,1740,q[2])
   strip(prev,q,r*.88,r*.92,4,.81*w*S(.072,.35,age),i,.0)
   puff(q,r*1.47,0,w*.58*S(.07,.31,age),stamp*3.91,age*3.11)
   if age<.23:
    puff(q,(.53 if not i else 1.)*(2.92+sin(stamp*32)*1.19),1,.89*w*S(.217,.043,age),stamp*17,age*3.71)
    strip(prev,q,1.85,2.18,5,1.33*w*S(.18,.04,age),j,.12)
   prev=q
 import incursion
 incursion.draw(t,eye,cam,puff,strip,glow,fireball)
 for j in range(19):
  p=v(-6510-j*617,(-1)**j*(593+272*(j%6)),1220)
  if not visible(p,450):continue
  for k in range(12):
   a=(k+t*.14)%12
   puff(p+v(-27*a,8*a,(41+9*sin(j))*a),81+9*a,0,.52*fade*S(0,3,a)*S(12,6,a),j+k-floor(t*.14),3)

