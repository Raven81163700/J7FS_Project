"""Surface coordinates are metres. +X aft, +Y starboard and +Z up."""
import math
from math import sin,cos,sqrt,pi,atan2,exp,acos,asin,tan,radians,copysign
from bisect import bisect_right
def clamp(x,a=0,b=1):return min(b,max(x,a))
def mix(a,b,t):return a+t*(b-a)
def step(x,a=0,b=1):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def curve(x,rows):
 k=min(max(bisect_right([r[0] for r in rows],x)-1,0),len(rows)-2)
 a,b=rows[k:k+2]; d=b[0]-a[0]; t=clamp((x-a[0])/d)
 prev=rows[k-1] if k>0 else None
 nex=rows[k+2] if k+2<len(rows) else None
 def one(i):
  dy=(b[i]-a[i])/d
  if abs(dy)<1e-10: return a[i]
  def slope(m):return 2*m*dy/(m+dy) if dy*m>0 else 0.
  da=slope((a[i]-prev[i])/(a[0]-prev[0])) if prev else dy
  db=slope((nex[i]-b[i])/(nex[0]-b[0])) if nex else dy
  return mix(a[i],b[i],t*t*(3-2*t))+d*t*(1-t)*((1-t)*da-t*db)
 return tuple(one(j) for j in range(1,len(a)))
def cubic(a,b,c,d,t):return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def pow_s(v,p):return copysign(abs(v)**p,v)
def length(a,b):return math.dist(a,b)
def lerp3(a,b,t):return tuple(mix(i,j,t) for i,j in zip(a,b))
def sgn(v):return 1 if v>=0 else -1
def arc(a,b,n):return [mix(a,b,.5-.5*cos(pi*i/n)) for i in range(n+1)]
def partition(a,b,step,extra=()):
 pts=sorted(set([a,b]+[v for v in extra if a<v<b]))
 out=[a]
 for x,y in zip(pts,pts[1:]):out.extend(seq(x,y,max(1,round((y-x)/step)))[1:])
 return out

# The first frame has an upper ogive and a projecting lower intake lip.
RADY=.401; RADZ=.379; RAD_C=1.811; JUNC=2.17; THROAT=1.69
XLIP=-.235
BODYEND=11.31
def cowling(t):
 t=abs(t);s=(t-THROAT)/(pi-THROAT)
 if t<=THROAT:
  a=t/THROAT*JUNC; return 0,RADY*sin(a),RAD_C+RADZ*cos(a)
 y0=RADY*sin(JUNC);z0=RAD_C+RADZ*cos(JUNC)
 if s<.46:
  v=s/.46
  y=cubic(y0,.432,.52,.52,v);z=cubic(z0,1.579,1.46,1.338,v)
 else:
  v=(s-.46)/.54
  y=cubic(.52,.52,.315,0,v);z=cubic(1.338,1.14,1.06,1.06,v)
 x=XLIP*((z0-z)/(z0-1.06))**.84
 return x,y,z
# station, BL, breadth, vertical semi-axis, exponent, top of fairing, half-width
BODY=[
 (0,1.631,.531,.56,2.12,2.191,.26),
 (.38,1.643,.543,.589,2.10,2.232,.28),
 (1.05,1.661,.561,.620,2.10,2.298,.305),
 (1.54,1.68,.578,.644,2.14,2.338,.32),
 (2.3,1.69,.604,.663,2.2,2.374,.395),
 (3.35,1.679,.627,.674,2.16,2.423,.385),
 (3.68,1.675,.635,.675,2.14,2.466,.355),
 (4.09,1.667,.648,.679,2.135,2.478,.305),
 (4.6,1.657,.658,.683,2.13,2.484,.247),
 (5.72,1.648,.662,.687,2.115,2.478,.226),
 (7.07,1.643,.664,.688,2.09,2.459,.214),
 (8.16,1.641,.659,.674,2.07,2.449,.21),
 (8.58,1.638,.652,.659,2.04,2.442,.21),
 (9.34,1.627,.632,.637,2.035,2.411,.212),
 (10.08,1.618,.606,.615,2.02,2.354,.205),
 (10.66,1.609,.577,.588,2.01,2.277,.182),
 (11.04,1.604,.558,.56,2,2.192,.164),
 (11.25,1.604,.542,.543,2,2.148,.162),
 (BODYEND,1.604,.535,.535,2,2.139,.161)]
from functools import lru_cache
@lru_cache(maxsize=16384)
def sect(x):return curve(x,BODY)
def body(x,t,o=0.):
 if t>pi:t-=2*pi
 if t<-pi:t+=2*pi
 c,r,h,n,top,w=sect(x);a=abs(t)
 k=1 if t>0 else -1
 y=r*abs(sin(a))**(2/n);z=c+h*pow_s(cos(a),2/n)
 if a<1.4:
  f=y/w;z+=max(0,top-c-h)*exp(-1.24*f*f - .43*f**4)
 xx=x
 if x<2.68:
  dx,y0,z0=cowling(a)
  # The crease behind the lip gradually blends into the circular barrel.
  w=1-step(x,0,2.54 if a>1.1 else 2.3)
  w*=1-step(x,0,1.64)*.32
  w*=.98**x
  dz=(z0-(BODY[0][1]+BODY[0][3]*pow_s(cos(a),2/BODY[0][4])))
  dy=(y0-BODY[0][2]*abs(sin(a))**(2/BODY[0][4]))
  y+=dy*w;z+=dz*w;xx+=dx*(1-step(x,0,1.8))
 return (xx,k*y+o*sin(t),z+o*cos(t))
def theta(x,z):
 a,b=0.,pi
 for i in range(18):
  t=(a+b)/2
  if body(x,t)[2]>z:a=t
  else:b=t
 return (a+b)/2
def body_side(x,z,s=1,o=0):
 t=theta(x,z);return body(x,s*t,o)
def around(x,y,above=True,o=0):
 a,b=(0.,1.54) if above else (pi,1.63)
 for j in range(16):
  t=.5*(a+b)
  if abs(body(x,t)[1])<abs(y):a=t
  else:b=t
 return body(x,t*sgn(y),o)
def fuse_uv(x,t):return ((x+.02)/(BODYEND+.04),.5-t/(2*pi)*.992)
def radome(d,t,o=0):
 # d is fractional distance from the test boom to the base.
 r=.017+(.401-.017)*d*(.75+.66*d-.41*d*d)
 z=mix(1.889,RAD_C,d)+.010*sin(pi*d)
 return -1.488*(1-d),(r+o)*sin(t),z+(r*RADZ/RADY+o)*cos(t)
# Canopy sill angles and top profile
COCK0=1.525;COCK1=3.772
GLASS=[(COCK0,.045,2.338),(1.60,.18,2.373),(1.76,.335,2.448),(2.08,.519,2.598),(2.36,.622,2.723),(2.55,.641,2.753),(2.96,.639,2.786),(3.29,.619,2.78),(3.54,.59,2.75),(3.68,.568,2.721),(COCK1,.545,2.695)]
def canopy_w(x):return curve(x,GLASS)[0]
def canopy_top(x):return curve(x,GLASS)[1]
def hood(x,v,o=0):
 a=min(abs(v),1); w=canopy_w(x);ymax=body(x,w)[1]
 # swept windscreen, sides slightly bulged; v=0 crown and +/-1 sill.
 z0=body(x,w)[2]; h=canopy_top(x)
 f=sin(a*pi*.5)
 z=mix(z0,h,cos(a*pi*.5)**.88)
 if x<2.55:
  k=(1-step(x,2.22,2.55))*.4; z=mix(z,h-(h-z0)*(f**2.8),k)
 return (x,(ymax+o)*f*sgn(v),z+o*cos(a*pi*.5))
def rail(x,v=1):return body(x,canopy_w(x)*v)
# Delta wing. Each wing has fixed leading edge and independent trailing surfaces.
WEND=3.575
ROOT=.495
def wing_bounds(y):
 y=abs(y);rr=clamp((y-3.515)/.06)
 a=3.84+1.535*(y-.485)-.055*(1-step(y,.47,.94))+.034*rr**2
 b=9.047-.045*step(y,3.46,3.575)
 return a,b
def foil(q):
 q=clamp(q)
 return max(0,.2969*sqrt(q)-.126*q-.3516*q*q+.2843*q**3-.1036*q**4)/.1
def wing(y,x,up=1,o=0):
 a,b=wing_bounds(y);q=clamp((x-a)/(b-a));r=abs(y)
 d=(r-.6)/2.975
 za=1.628-.042*(r-.6)+(.010*(1-q)-.012*q)*(1-.5*d)
 # section t/c grows slightly outboard; rounded shoulder fillet
 thick=(b-a)*(.02375+.011*d)+.014*(1-step(r,.47,.93))+.006*step(r,3.15,3.575)
 half=(thick*foil(q)+.0025*(q**7))* (1-.50*step(r,3.543,3.575))
 if r<.94:half+=.057*(1-step(r,.50,.865))*sin(pi*q)**.46
 return (x,y,za+up*(half+o))
def wing_uv(y,x,up):
 # Separate upper and lower islands, the port and starboard maps mirror each other.
 return ((x-3.57)/5.67,.5+up*(.017+(abs(y)-.47)/6.62))
def wing_hinge(y,ail):
 return (8.45+.156*(abs(y)-1.98)) if ail else (8.415-.018*(abs(y)-.6))
def stab_bounds(y):
 y=abs(y)
 return 9.933+1.616*(y-.475),11.99+.8*(y-.475)
STEND=1.826
def stab(y,x,up=1,o=0):
 a,b=stab_bounds(y);q=clamp((x-a)/(b-a))
 return (x,y,1.573-.017*(abs(y)-.51)+.018*(.5-q)+up*((b-a)*.034*foil(q)+.0018*q*q+o))
def stab_uv(y,x,up):
 return ((x-9.70)/3.59,.5+up*(.03+(abs(y)-.41)/3.09))
# fin, rudder and the dorsal root fillet
ZFIN=3.964
FINSEC=[(2.031,8.19,11.199,.073),(2.118,8.167,11.56,.094),(2.16,8.15,11.69,.101),(2.342,8.214,11.615,.115),(2.454,8.333,11.59,.118),(2.529,8.82,11.632,.115),(2.636,9.163,11.715,.108),(3.78,11.527,12.733,.061),(3.878,11.735,12.812,.058),(3.926,11.854,12.80,.055),(3.954,11.969,12.3,.05),(ZFIN,12.055,12.22,.042)]
def fin_bounds(z):return curve(z,FINSEC)
def fin(x,z,s=1,o=0):
 a,b,h=fin_bounds(z); q=clamp((x-a)/(b-a));y=(h*foil(q)+.003*q**5)*(.98-.24*step(z,3.90,ZFIN))
 return x,s*(y+o),z
def rudder(z):return 11.03+.895*(z-2.337)
def fin_uv(x,z,s):return ((x-8.0)/5.03,(z-1.927)/2.116)
def belly_z(x):return body(x,pi)[2]
