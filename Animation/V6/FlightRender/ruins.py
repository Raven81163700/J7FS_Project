"""Depressed impact basins, partial structural failures and damaged infrastructure."""
from random import Random
from math import *
holes=[(1,17,2.8),(-32,15,3.4),(-89,18,4.5),(-164,16,3.3),(-235,20,4.8),(-441,3,10),(-476,-10,8.6),(-488,16,5.3),(-550,23,11),(-710,-9,7),(-1114,7,9),(-1140,0,8.8),(-1470,23,18),(-1815,-14,12),
(-2160,720,61),(-2320,930,35),(-2505,1190,70),(-2260,1130,29),(-2400,1390,46),(-2480,758,50),(-2700,884,27),(-3230,1320,52),(-3550,905,75),(-3720,580,45),(-3290,410,50),(-1640,750,35),(-1430,539,48),(-2810,335,32),(-1830,345,24),(-2375,520,31),(-1210,386,35),(-1910,796,29)]
ash=(33,30,29);wall=(119,111,98);dust=(76,63,54);iron=(62,55,49);tar=(46,46,45)
class Damage:
 def __init__(self,tri,q,box,pole,rect,stripe,fires):
  self.tri,self.q,self.box,self.pole,self.rect,self.line,self.fires=tri,q,box,pole,rect,stripe,fires
  self.r=Random(332);self.u=self.r.uniform
 def broken(self,x,y,r,n):
  u=self.u
  for i in range(n):
   a=u(0,tau);m=u(.1,1.2)*r;w=r*u(.055,.30);X=x+m*sin(a);Y=y+m*cos(a)
   c=self.r.choice([ash,dust,wall,iron])
   p=[(X+w*cos(a+j*2.094),Y+w*sin(a+j*2.094),.06) for j in range(3)]
   for k in range(3):self.tri(p[k-1],p[k],(X+w*.45,Y-w*.2,w*.43),c)
 def replace(self,x,y,w,d,h,c,forced=False):
  if y>2250 or x<-4800 or x>-550:return False
  u=self.u
  if any(hypot(X-x,Y-y)<r*1.28+max(w,d)*.55 for X,Y,r in holes):return True
  if not forced and u(0,1)>(.53 if y<1480 else .21):return False
  self.rect(x,y,w*1.14,d*1.12,tar,.074)
  roll=u(0,1);k=0 if roll<.25 else u(.12,.45) if roll<.66 else u(.58,.93)
  B=self.box
  # exposed slab ends, sheared wall and displaced floor plates
  if k>0:
   B(x,y,h*.0,w,d,k*h,tuple(int(a*u(.46,.82)) for a in c),False,ash)
   z=h*k
   B(x-.28*w,y,z,w*.42,d*.94,h*.19,c,False,iron)
   B(x+w*.05,y+d*.45,z,w*.79,d*.076,h*.16,dust)
   for j in range(1,min(6,int(h*.19/3.1)+2)):
    Z=z+3.1*j
    a=x+.46*w-u(0,.31)*w
    B((a+x)/2,y,Z,a-x,d*.93,.35,wall)
    if j<=2:B(x+w*.39,y-.42*d,z,.61,.61,4*j,iron)
   if roll>.85 and y<1700:self.fires.append((x+.33*w,y-.3*d,z+1.2,u(4,9)))
  else:
   for j in range(3):B(x-w*.45+j*w*.45,y,0,1.32,d,u(1,5),dust)
  self.broken(x+.27*w,y-.28*d,w*.73,13 if y<1600 else 4)
  return True
 def fallout(self):
  B=self.box;P=self.pole;u=self.u;L=self.line
  # Crater surface carries a negative material flag so the flat ground stencil only cuts the old road.
  for j,(x,y,r) in enumerate(holes):
   N=37 if j<14 else 26
   ring=[(cos(tau*i/N),sin(tau*i/N),u(.82,1.11)) for i in range(N)]
   last=None
   for f,z,c in [(1.74,.002,dust),(1.07,.009,ash),(.89,.086,dust),(.74,.121,(91,77,64)),(.62,.024,dust),(.43,-.178,iron),(.28,-.214,ash),(0,-.23,ash)]:
    a=[(x+dx*f*r*(.53+.47*k),y+dy*f*r*(.53+.47*k),.034+z*r*u(.5,1.49)) for dx,dy,k in ring]
    if last:
     for i in range(N):
      shade=u(.57,1.19)
      self.q(last[i-1],last[i],a[i],a[i-1],(*[b*shade for b in c],-1))
    last=a
   for i in range(13):
    A=u(0,tau);m=u(.97,1.84)*r
    self.broken(x+m*sin(A),y+m*cos(A),r*u(.07,.34),3)
   if j%4==1:
    for i in range(N):
     p,q=ring[i-1],ring[i]
     self.tri((x,y,-.088*r),(x+p[0]*.52*r,y+p[1]*.52*r,-.088*r),(x+q[0]*.52*r,y+q[1]*.52*r,-.088*r),(50,64,68,-2))
  # Freight yards and partially collapsed mill roofs along the north edge
  for X,Y,n in [(-2185,440,3),(-1680,805,8),(-3675,730,6),(-3740,1250,5),(-2580,1380,2),(-1520,473,6),(-3560,475,4)]:
   for i in range(n):
    x=X+102*i;y=Y
    self.rect(x,y,99,136,(60,54,49),.075)
    self.replace(x,y,65,72,u(12,39),wall,True)
    for a in range(5):
     z=u(3,14)
     B(x-35+a*15,y-44,0,1.1,1.1,z,iron)
     if a%2:P((x-35+a*15,y-44,z),(x-27+a*15,y-42,z+3),.6,iron,4)
    if i%3==0:
     self.fires.append((x+24,y-43,1.2,u(7,15)))
     for a in range(3):B(x+13+11*a,y-43,0,9,9,u(2,7),ash)
   L(X-50,Y-73,X+102*n,Y-73,14,tar,.13)
  # Bent two-track viaduct, highway interchange, snapped spans
  for i in range(108):
   x=-4580+i*34;y=300+sin(i*.15)*19;g=300+sin((i+1)*.15)*19
   B(x,y,0,3,11,14,iron)
   if i in [27,28,52,66,67,81,99]:
    self.broken(x,y,21,34)
    P((x,y,13),(x+27,y+3,.4),4.7,dust,4)
    continue
   L(x,y,x+34,g,18,iron,14);L(x,y,x+34,g,.63,wall,14.24)
   for a in [-8,8]:P((x,y+a,14.2),(x+34,g+a,14.2),.66,wall,4)
   if i%3:B(x+u(0,22),y-4,14,6,2.3,1.76,ash)
  for side in [-1,1]:
   for i in range(17):
    a=i*pi/16;b=a+pi/16
    L(-2400+side*(92+86*cos(a)),341+side*145*sin(a),-2400+side*(92+86*cos(b)),341+side*145*sin(b),12,tar,.25)
  for i in range(67):
   x=-4380+56*i;y=371+u(-5,5)
   slope=u(-.27,.35) if i%4 else .89
   P((x,y,0),(x+16*slope,y,16*(1-slope*.8)),.38,iron,4)
   if i%7==0:B(x+4,y,6,12,.9,4.7,dust)
   for k in range(5):
    X=x+k*9;Y=y+u(9,23);z=u(2,14);m=u(-4,4)
    P((X,Y,0),(X+m,Y,z),.85,ash,4,.12)
    if k%3:P((X+.4*m,Y,z*.41),(X+u(-4,5),Y-2,z*.83),.41,ash,3,.044)
   if i%6==0:
    for a in [-1,1]:
     P((x+a*5,y+42,0),(x+2*a,y+42,36),.72,iron,4)
    for h in [21,28,33]:B(x,y+42,h,22,2,.84,iron)
  for x,y,r in [(-6,14,1.1),(22,20,1.9),(8,28,1.5),(-22,31,1.8),(-68,17,1.3),(-132,16,2.1),(-204,19,1.6),(-294,27,2.9),(-383,16,1.7),(51,-20,1.27)]:
   self.broken(x,y,r*2.57,48)
   B(x,y,.24,3.75,1.85,.68,ash);B(x+.48,y,.92,1.96,1.77,.7,iron)
   for k in [-1,1]:
    for h in [-1,1]:P((x+k*1.31,y+h*.78,.46),(x+k*1.31,y+h*1.06,.46),.417,ash,9)
   self.fires.append((x-.81,y,.91,r))
   self.fires.append((x+1.1,y-.88,.18,r*.42))
   P((x+1,y+2,0),(x+6,y+2.3,1.8),.109,iron,6)
   B(x+6,y+2.3,1.79,.93,.66,.23,dust)
  for x,y,r in [(-2130,602,19),(-2530,1020,13),(-2470,1520,19),(-2340,605,13),(-3160,983,16),(-3440,855,25),(-3670,1100,22),(-2260,1310,15),(-1710,976,9),(-2630,530,10)]:
   self.broken(x,y,2.05*r,47)
   self.fires.append((x,y,2,r))
   for i in range(3):self.fires.append((x+u(-2,2)*r,y+u(-2,2)*r,1,u(.26,.59)*r))
