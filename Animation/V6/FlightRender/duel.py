"""Action blocking in seconds. Curved performances and contact cues for the long take."""
from flight import *
from functools import lru_cache
import zenith as z
# The two weaving raiders pass through the patrol's field of view at different heights.
weaves={
 14:(62.25,(-8630,150,3305),(-214,31,35),1),
 15:(67.55,(-9950,127,3544),(-202,92,9),-1)}
leads={
 9:(48.83,(-4780,48,2375),(-249,47,123),2,1),
 87:(62.25,(-8194,21,3273),(-301,35,40),14,-1),
 90:(67.55,(-9650,-11,3545),(-301,49,26),15,1)}
step=1/48
def sample(data,u):
 if u<=0:return data[0]+(data[1]-data[0])*u
 if u>=len(data)-1:return data[-1]+(data[-1]-data[-2])*(u-len(data)+1)
 i=int(u);return mix(data[i],data[i+1],u-i)
@lru_cache(None)
def stageflight(i):
 enemy=i in weaves
 if enemy:mark,p,d,hand=weaves[i]
 else:mark,p,d,opponent,hand=leads[i]
 pos=v(*p);V=v(*d);normal=np.linalg.norm(V);a=v(0,0,0)
 hist=[pos];state='join';log=[]
 for j in range(480):
  h=j*step;t=h+mark;speed=np.linalg.norm(V)
  f=unit(V);right=unit(np.cross(f,v(0,0,1)));up=np.cross(right,f)
  if enemy:
   # A wingover into a descending break, then a climbing reversal.
   roll=hand*(-.39+1.39*S(.16,1.35,h)-1.88*S(1.8,3.4,h)+1.16*S(4.9,6.2,h))
   pull=-.68*sin((h-.28)*1.57)
   state='evade' if h<2.6 else 'counterturn'
  else:
   import incursion
   q=incursion.pos(opponent,t)
   delta=q-pos;dist=np.linalg.norm(delta);aspect=unit(delta)@f
   if state=='join' and aspect>.74 and dist<2100:state='pursue'
   if state=='pursue' and (dist<206 or aspect<.55 or (i==9 and h>1.55)):state='break';at=h
   if state=='break' and h-at>2.15:state='reform'
   if state=='pursue':
    aim=unit(delta+(incursion.pos(opponent,t+.34)-q)*.72)
    roll=np.clip(6.7*(aim@right),-1.,1.)
    pull=np.clip(6.*(aim@up),-.69,.81)
   elif state=='break':
    roll=hand;pull=-.51 if i!=9 else .46
   else:
    roll=-.75*hand;pull=.56*cos(h-.9)
  if not log or state!=log[-1][1]:log.append((t,state))
  accel=(right*roll+up*pull)*(52 if enemy else 47)
  a=mix(a,accel,step*3.35)
  V=unit(V+a*step)*(speed+step*((normal-speed)*.44-.0046*np.dot(a,a)))
  pos=pos+step*V;hist.append(pos)
 return np.array(hist),log
def path(i,t):
 ts=(weaves if i in weaves else leads)[i][0]
 return sample(stageflight(i)[0],(t-ts)/step)
def bank(i,t):
 t+=.14; p=path(i,t);f=unit(path(i,t+.03)-path(i,t-.03))
 right=unit(np.cross(f,v(0,0,1)))
 a=(path(i,t+.45)+path(i,t-.45)-2*p)/(.45**2)
 return -atan2(a@right,11.)+.047*sin(3*t+i)
def rack(side):return v(7.07,side*1.91,-.46)
def gun():return v(3.23,-.485,-.505)
# Authored endpoints for screen action. Two hits, two deflections and a wide miss.
events={2:(9,48.83,51.28,-1,'hit'),7:(44,62.98,64.32,1,'hit'),14:(87,62.36,64.04,-1,'shield'),15:(90,67.54,69.08,1,'miss'),13:(62,69.04,72.4,-1,'shield')}
@lru_cache(None)
def roundData(id):
 import incursion as inc
 i,t,end,side,outcome=events[id]
 at=lambda u:pt(z.pose(i,u),rack(side))
 p=at(t);V=(at(t+.03)-at(t-.03))/.06
 R=z.basis(i,t)
 # Release, short drop, motor light and a continuous Hermite animation to the cue.
 dt=.154;fall=-R[:,2]*3.5
 x=p+dt*(V+fall)+v(0,0,-4.9*dt**2)
 v0=V+fall+v(0,0,-9.8*dt)
 q=inc.pos(id,end)
 if outcome=='miss':q=q+v(13,-56,42)
 if outcome=='shield':q=q+unit(x-q)*17.
 L=end-t-dt
 a=q-x
 v1=(1.34*a/L-.34*v0)
 return p,V+fall,dt,x,v0,q,v1,L
def missile(id,t):
 i,start,end,side,result=events[id]
 if t<=start:return pt(z.pose(i,t),rack(side))
 p,d,dt,x,v0,q,v1,L=roundData(id);u=t-start
 if u<dt:return p+d*u+v(0,0,-4.9*u*u)
 s=(u-dt)/L
 if s>1:return q+(t-end)*v1
 return x+(q-x)*s*s*(3-2*s)+s*(1-s)*L*((1-s)*v0-s*v1)
def mount(id,t):
 import battery
 i,start,end,side,result=events[id]
 r=z.basis(i,min(start,t))@np.diag([-1.,-1.,1.])
 if t>start:
  f=unit(missile(id,t+.006)-missile(id,t-.006))
  ax=unit(mix(r[:,0],f,S(start,start+.19,t)))
  side=unit(np.cross(r[:,2],ax))
  r=np.stack([ax,side,np.cross(ax,side)],axis=1)
 return matrix(r*(1.-.99999*S(end,end+.026,t) if result!='miss' else 1.),missile(id,t))
def roundMesh(tri):
 import battery
 def scale(a):return v(*a)*v(.642,.568,.568)
 battery.build_missile(lambda a,b,c,k:tri(scale(a),scale(b),scale(c),k),0)
def armed(tri,skip=0):
 import formation
 formation.wingman(tri,False)
 for j in (-1,1):
  if j==skip:continue
  def add(p):return rack(j)+v(-p[0],-p[1],p[2])
  roundMesh(lambda a,b,c,k:tri(add(a),add(b),add(c),k))
def bake():
 import bpy,stage
 s=bpy.context.scene
 fleet=s.objects['High 09 | Fuselage'].users_collection[0]
 for i,_,_,_,_ in events.values():
  o=s.objects['High %02d | Fuselage'%i]
  o.animation_data_clear();stage.animate(o,lambda t:z.pose(i,t),range(1045,1756),False);stage.linear(o)
 for skip in (0,-1,1):
  name='Delta loaded '+str(skip)
  mesh=bpy.data.meshes.get(name)
  if mesh is None:
   temp,_=stage.mesh_geo(name,lambda tri:armed(tri,skip),fleet)
   mesh=temp.data;bpy.data.objects.remove(temp,do_unlink=True)
  for o in s.objects:
   if o.get('airframe')!='Delta' or not o.name.endswith('Fuselage') or not o.name.startswith('High '):continue
   i=int(o.name.split()[1])
   if i in z.victims:continue
   side=next((j for n,a,b,j,h in events.values() if n==i),0)
   if side==skip:o.data=mesh
 for id,(i,t,end,side,outcome) in events.items():
  name='Arrow %02d'%id
  o=s.objects.get(name)
  if o is None:o,_=stage.mesh_geo(name,roundMesh,fleet)
  o.animation_data_clear();o['sortie']=True;o['launch']=t;o['release_aircraft']=i
  o.hide_render=True;o.hide_set(True)
  frames=sorted(set(range(1045,1757))|set(range(int(t*24)-3,int(end*24)+6)))
  stage.animate(o,lambda u:mount(id,u),frames,True);stage.linear(o)
def shield(p,t,i,puff,strip):
 if not 0<=t<.64:return
 k=S(0,.041,t)*S(.61,.085,t)
 radius=(20+20*S(0,.28,t))*(1.22 if i in (1,6,8,12,13) else 1.)
 puff(p,radius,12,k*1.94,-1.57 if i in (1,4,6,8,12) else 2.7,t)
 for n in range(7):
  d=unit(v(sin(i+n*13),cos(n*51),.56*sin(n+52)))
  a=p+d*(15+t*74)
  strip(a,a+d*(6+t*5),.31,.76,5,k*4.,i,1.)
def streaks(t,puff,strip,glow):
 import incursion as inc,bpy
 def low(i):return bpy.context.scene.objects["High %02d | Fuselage"%i].get("airframe")=="Delta"
 for id,(i,start,end,j,result) in events.items():
  if t<start or t>end+1.93 or not low(i):continue
  age=t-start
  stop=end+(.67 if result=='miss' else 0.)
  if age>.154 and t<stop:
   tail=missile(id,t)
   d=unit(tail-missile(id,t-.012))
   q=tail-d*1.7
   strength=S(.154,.212,age)*S(stop+.01,stop-.16,t)
   glow(q,2.27,5*strength,.74)
   strip(q,q-d*6,.23,.59,6,strength*1.24,i,.11)
   if age<.31:glow(q,3.6,3*S(.31,.166,age),.8)
  last=missile(id,min(t,stop))
  for l in range(1,60):
   stamp=max(start+.154,min(t,stop)-l*.033)
   h=t-stamp
   if stamp>=t:break
   a=missile(id,stamp)+v(-1.1*h,.55*h,.33*h)
   width=.39+1.18*h
   strip(last,a,width,width+.058,9,.875*S(1.87,.29,h)*S(.154,.26,stamp-start),i,h)
   last=a
   if stamp<=start+.154:break
  if result=='shield' and t>=end:shield(inc.pos(id,t),t-end,id,puff,strip)
 # Short, individually timed bursts. Fire only through an open nose arc.
 for who,target,clock in ((9,2,49.72),(87,14,63.32),(87,14,64.23),(90,15,68.17),(90,15,68.97),(93,11,69.32),(84,6,61.83),(77,1,48.64)):
  if not clock<t<clock+1.68 or not low(who):continue
  for n in range(8):
   stamp=clock+.052*n
   u=t-stamp
   if u<0:break
   m=z.pose(who,stamp);a=pt(m,gun())
   b=inc.pos(target,stamp);r=np.linalg.norm(b-a)
   dur=r/1050.
   d=inc.pos(target,stamp+dur)-a
   if unit(d)@(-m[:3,0])<.948 or r>925:continue
   if u<.039:glow(a,1.58,6.5,.42)
   if u>dur:continue
   d+=v(cos(27*n),sin(3*n),cos(9*n))*r*.014
   q=a+d*(u/dur)
   strip(q-unit(d)*min(17.,u*910.),q,.16,.35,5,13.,n,.71)
 # Staggered hostile plasma bursts with crossing fire, including the turn after the merge.
 for who,target,clock in ((0,9,48.05),(2,9,49.68),(4,27,58.69),(5,30,59.37),(6,36,62.28),(7,87,63.35),(9,87,65.77),(8,56,66.03),(11,90,69.68),(12,68,71.22)):
  if not clock<t<clock+1.66:continue
  for n in range(4):
   tau=clock+n*.119;u=t-tau
   if u<0:break
   if who in inc.losses and tau>=inc.raids[who][0]:break
   m=inc.pose(who,tau)
   a=pt(m,v(-7,0,-1.65))
   dur=np.clip(np.linalg.norm(z.position(target,tau)-a)/1130,.18,1.19)
   if u>dur:continue
   b=z.position(target,tau+dur)+v(3.,16*cos(who+n),12+17*sin(3*n))
   q=mix(a,b,u/dur)
   if u<.07:glow(a,6.,4.2)
   strip(q-unit(b-a)*min(u*880.,38.),q,.41,1.03,5,14.,n,.02)
   glow(q,2.65,3.9)
 # Secondary bays volley on adjacent formation elements.
 for idx,mark,clock in ((0,78,47.77),(1,30,57.65),(2,41,61.89),(3,89,64.55),(4,69,69.31)):
  u=t-clock
  if not 0<u<3.35:continue
  for j in (-1,1):
   h=u-.217*(j+1)
   if h<=0:continue
   a=pt(inc.ship(idx,t-h),v(-40,83*j,-25))
   duration=2.59
   b=z.position(mark,t-h+duration)+v(0,j*29,-22)
   if h<.39:glow(a,44,7*exp(-h*6.))
   if h>=duration:continue
   def cue(y):
    k=y/duration
    return mix(a,b,k)+v(53,j*84,66)*sin(k*pi)
   q=cue(h)
   strip(cue(max(0.,h-.085)),q,1.55,1.24,5,7.,idx,.065)
   glow(q,5.3,5.)
   for k in range(13):
    if h<.052*k:break
    strip(cue(max(0.,h-.052*(k+1))),cue(h-.052*k),1.2,1.1,10,.73*(1.-k/13),idx,.05*k)
