"""Cloud deck choreography in world space. All cues share the same scene clock."""
from flight import *
import zenith as z
import duel
from functools import lru_cache
# Reuse the airfield siege hulls, with slow translation and a port-side firing bay.
hulls=[(-6780,1160,3330,1.04,2.48),(-8835,2120,3740,1.48,2.9),(-10610,886,3830,.94,2.2),(-12740,1750,4270,1.57,2.72),(-14600,350,4490,1.06,-2.49)]
def ship(i,t):
 x,y,h,s,r=hulls[i];u=t-54-4*i
 return matrix(rot(.122*cos(i+.11*u),.041*sin(i),r+.008*u)*s,v(x+u*11,y-u*7,h+14*sin(.25*u)))
def bay(i,t):return pt(ship(i,t),v(-31,46,-24))
# Epoch, centre, velocity and a banking pull-out. Two sizes of split crescent.
raids=[
 (48.59,(-4740,14,2302),(188,-175,93),12),
 (49.76,(-5740,489,2640),(121,-228,-33),-23),
 (51.28,(-5950,268,2920),(245,125,94),21),
 (52.41,(-6840,1350,3000),(-149,-229,69),-18),
 (58.8,(-7530,784,3095),(234,-163,62),19),
 (60.47,(-7601,146,3240),(82,-247,-28),-16),
 (62.64,(-8960,559,3430),(253,-74,-42),19),
 (64.32,(-9260,81,3481),(152,213,37),17),
 (65.78,(-9900,425,3520),(196,-165,60),-25),
 (66.58,(-9480,38,3467),(233,-82,18),23),
 (68.53,(-11000,791,3680),(115,-226,-73),19),
 (70.81,(-10820,198,3645),(-118,-250,41),-13),
 (71.9,(-11860,726,3770),(243,-160,33),21),
 (72.4,(-12500,1540,4010),(152,-216,57),-15),*duel.weaves.values()]
# The last part of the ground engagement is visible above the cloud layer.
sam={1:(-5270,1100,12),3:(-7250,1100,29),4:(-8760,651,20),6:(-9770,995,18),8:(-10940,245,16),10:(-11540,1520,21),12:(-13090,1500,24)}
air={2,7}
losses={2,3,7,10}
def size(i):return [1.04,1.39,1.16,.91,1.12,1.16,1.18,1.25,1.5,1.04,1.34,1.19,1.44,1.23,.94,1.09][i]
def pos(i,t):
 if i in duel.weaves:return duel.path(i,t)
 start,p,d,b=raids[i];u=t-start
 k=(1-exp(-.37*u))/.37 if (i in losses) and u>0 else u
 a=unit(v(-d[1],d[0],0))*b+v(0,0,17*cos(1.9*i))
 return v(*p)+v(*d)*k+a*(6.25*log(cosh(k/2.5)))+v(0,0,-12*(u-k)-5.7*(u-k)**2)
def pose(i,t):
 start,p,d,b=raids[i];u=t-start
 V=pos(i,t+.01)-pos(i,t-.01)
 r=duel.bank(i,t) if i in duel.weaves else atan2(b,10)/cosh(u/2.5)**2
 wreck=max(0.,u) if i in losses else 0.
 R=rot(r+2.81*wreck,atan2(V[2],hypot(*V[:2]))+.028-.55*wreck,atan2(-V[1],-V[0]))
 return matrix(R*size(i),pos(i,t))
def crescent(tri,k):
 # Split swept blades, nested rib plates and recessed ventral emitter.
 iron=(46,50,59);slate=(76,78,81);night=(22,24,28);copper=(119,78,48);hot=(255,87,18,7.9)
 def loft(rows,c):
  prev=None
  for x,y,h,a,b in rows:
   ring=[v(x,y+u*a,h+w*b) for u,w in ((-.66,1),(.62,1),(1,.27),(.85,-.57),(.15,-1),(-.68,-.81),(-1,.07))]
   if prev:
    for i in range(7):
     j=i-1
     col=tuple(a*(1.18,.86,1.1,.72,.66,.82,1)[i] for a in c[:3])+c[3:]
     tri(prev[i],prev[j],ring[i],col);tri(ring[i],prev[j],ring[j],col)
   else:
    for i in range(2,7):tri(ring[0],ring[i-1],ring[i],c)
   prev=ring
  for i in range(2,7):tri(ring[0],ring[i],ring[i-1],c)
 loft([(-13,0,0,.08,.09),(-5,0,.24,2.15,1.44),(1,0,0,3.4,2.1),(6,0,0,2.7,1.1),(8,0,.1,1,.58)],iron)
 loft([(-10,0,.68,.08,.07),(-2,0,1.29,1.56,1.05),(4,0,1.43,1,.5),(9,0,1.1,.1,.08)],slate)
 loft([(-8,0,-.46,.12,.1),(-1,0,-1.81,1.1,.41),(3,0,-1.93,.41,.31)],hot)
 for s in (-1,1):
  y=s*(1+.13*k)
  loft([(-10,y*3.9,.2,.12,.12),(-4,y*3.52,.1,1.07,.91),(2,y*3.16,.64,2.1,1.25),(9,y*4.4,1.1,1.29,.65),(12,y*5,1.64,.12,.09)],night)
  loft([(-7,y*3.94,.52,.12,.09),(-1,y*4.25,.72,.54,.72),(7,y*4.94,1.44,.89,.48),(10,y*5,1.71,.13,.12)],copper)
  loft([(-4,y*2.3,.14,.38,.48),(0,y*4.4,.27,3.28,.95),(4,y*7,-.11,3.96,.74),(9,y*12,-1.6,1.82,.54),(14-4*k,y*15.2,-3,.04,.04)],slate)
  loft([(-1,y*5,-.6,.44,.36),(4,y*8,-.89,2.55,.59),(10,y*12,-2.38,1.25,.34),(12,y*14,-3,.06,.06)],night)
  loft([(1,y*5,.97,.1,.1),(6,y*7.7,1.81,1.11,.59),(13,y*10,4+3*k,.05,.04)],iron)
  for j in range(5):
   x=1.4+j*1.49
   z=.69-.25*j
   loft([(x,y*(6+j*1.23),z,.21,.13),(x+2.6,y*(7+j*1.23),z-.22,.53,.18),(x+4,y*(8+j*1.23),z-.54,.05,.05)],iron)
  loft([(-9,y*4,.12,.08,.09),(-4,y*4.63,.12,.26,.18),(2,y*6.85,-.46,.3,.27),(8,y*12,-1.94,.07,.1)],hot)
  loft([(4,y*3,.15,1,.48),(9,y*3.46,.43,.95,.49),(10,y*3.46,.38,.74,.38)],hot)
@lru_cache(None)
def tracks():
 out=[]
 for j,i in enumerate(z.victims):
  end=z.flights[i][0];h=[0,0,0,1,2,2,2,3,3][j]
  start=50.91 if i==0 else end-max(1.3,np.linalg.norm(z.position(i,end)-bay(h,end))/716)
  q=pt(z.pose(i,end),v(8.8,1.38,.18)) if not i else z.position(i,end)
  crossfire={36:(9,1.64),49:(14,1.11),64:(15,1.14)}
  if i in crossfire:
   craft,flightTime=crossfire[i];start=end-flightTime
   out.append((start,end,pt(pose(craft,start),v(-7,0,-1.65)),q,v(4,8,-9),3,craft))
  else:out.append((start,end,bay(h,start),q,v(257,204,116) if not i else v(60,90,85),1,i))
 for i,site in sam.items():
  end=raids[i][0];q=pos(i,end);p=v(*site)
  out.append((end-np.linalg.norm(q-p)/709,end,p,q,v(-163,120,85),0,i))
 # Returning fire from a raider; a crossing shot clears the escort's tail.
 for i,j,t in [(0,2,47.21),(5,25,59.52),(9,43,65.77),(11,65,69.1)]:
  out.append((t,t+.88,pos(i,t),z.position(j,t+.88)+v(0,29,43),v(0,0,22),3,i))
 return out
def tracer(entry,t):
 start,end,p,q,a,k,i=entry
 u=(t-start)/(end-start)
 if k==1 and i==0:a=a+v(100,0,104-202*u)
 return mix(p,q,u)+a*(4*u*(1-u))
def draw(t,eye,cam,puff,strip,glow,fireball):
 for j,item in enumerate(tracks()):
  start,end,p,q,a,k,i=item
  if t<start or t>end+2.7:continue
  hostile=k in (1,3)
  h=min(t,end);r=tracer(item,h)
  if t<end:
   if hostile and t-start<.51:glow(p,47 if k==1 else 9,9*exp(-7*(t-start)))
   glow(r,3.85 if k==1 and i==0 else 6.6 if k==1 else 7,7*(S(end,end-.32,t) if k==3 and j>=len(z.victims) else 1.),.05 if hostile else 1.)
   strip(tracer(item,h-.033),r,.98,.36,5,16*(S(end,end-.32,t) if k==3 and j>=len(z.victims) else 1.),j,0 if hostile else 1)
  for l in range(1,39):
   stamp=max(start,h-l*.068);site=tracer(item,stamp);age=t-stamp
   w=(.88 if hostile else 1.74)+age*1.35
   if site[2]>1380:strip(r,site,w,w+.12,10 if hostile else 9,1.14*S(.92 if k==1 and i==0 else 2.55,.07,age),j,age)
   r=site
   if stamp==start:break
  if k!=0 or t<end:continue
  if i not in losses:
   duel.shield(pos(i,t),t-end,i,puff,strip)
   continue
  burst(q,t-end,puff,glow)
 duel.streaks(t,puff,strip,glow)
 for i in air:
  u=t-raids[i][0]
  if 0<=u<2.7:burst(pos(i,raids[i][0]),u,puff,glow)

 for i,(clock,p,d,b) in enumerate(raids):
  u=t-clock
  if abs(u)>7:continue
  m=pose(i,t);power=S(7,4,abs(u))
  if (i in losses) and u>0:
   if u<3.4:
    prev=pos(i,t)
    for n in range(65):
     h=n*.027
     if h>u:break
     q=pos(i,t-h)
     if n:strip(prev,q,3.9+h*6,4.1+h*6,4,.88*S(1.72,.32,h),i,.03)
     prev=q
     puff(q,5+h*7,0,.68*S(1.68,.1,h),i+h,.63+h)
     if h<.086:puff(q,4.2,1,.75,n,.15+h*4.)
   continue
  for side in (-1,1):
   q=pt(m,v(10,3.46*side,.38))
   glow(q,3.8,2.7*power,.04)
   strip(q,q+m[:3,0]*5,.73,.1,5,2.5*power,i,.05)





def burst(q,u,puff,glow):
  glow(q,43,6.1*exp(-u*6.2))
  for n in range(8):
   c=q+v(sin(16*n),cos(7*n),sin(3*n))*u*29.
   puff(c,6+12*u,0,S(0,.19,u)*S(2.6,.4,u),n,u)
   puff(c,7+u*12,1,S(.61,.12,u),n,u)
