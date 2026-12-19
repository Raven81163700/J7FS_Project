"""Two independent formation paths. Curvature drives coordinated bank, Z up."""
from flight import *
from zenith import victims,flights
def choose(o):
 if o.name.startswith("High "):
  i=int(o.name.split()[1])
  return i not in victims and (i in (25,92,83,50) or (i%3==1 and i!=91))
 if o.name.startswith("Interceptor "):
  i=int(o.name.split()[1])
  return i>=6 and i%3==1
 return False

# Natural cubic with continuous velocity and acceleration through the rendezvous.
def curve(rows):
 a=np.array(rows,float);x=a[:,0];y=a[:,1:];dx=np.diff(x)
 m=np.eye(len(a));b=np.zeros_like(y)
 for i in range(1,len(a)-1):
  h,k=dx[i-1:i+1]
  m[i,i-1:i+2]=[h,2*(h+k),k]
  b[i]=6*((y[i+1]-y[i])/k-(y[i]-y[i-1])/h)
 q=np.linalg.solve(m,b)
 def sample(t):
  i=max(0,min(len(x)-2,np.searchsorted(x,t)-1));h=dx[i]
  u=(t-x[i])/h;r=1-u
  return y[i]*r+y[i+1]*u+((r**3-r)*q[i]+(u**3-u)*q[i+1])*h*h/6.
 return sample
cover=curve([(22,139,55,11),(28,76,44,-6),(32,38,31,-5),(35,16,26,3.2),(37,3,25,6.8),(40,-16,29,16),(43,-46,40,34),(47,-130,70,78),(51,-268,173,123),(56,-417,409,44),(64,-622,1104,-382),(74,-660,2340,-745)])
station=curve([(22,24,-23,-1.1),(25,25,-22,-.2),(29,26,-26,5),(32,23,-31,12),(36,11,-33,11),(39,15,-31,3),(43,30,-25,-1),(47,47,-26,2),(50,59,-24,6),(52,56,-26,9),(54.6,37,-26,8),(57,20,-24,4),(59.6,15,-26,1),(62,26,-24,5),(65.5,61,-28,16),(68,54,-23,10),(71,31,-18,3),(74,24,-19,1)])
def point(t):return track(t)+cover(t)
def rig(t):return track(t)+station(t)
def attitude(fn,t):
 h=.35;p=fn(t);l=fn(t-h);r=fn(t+h)
 d=(r-l)/(.7)
 a=(r+l-2*p)/h**2
 yaw=atan2(-d[1],-d[0]);pitch=atan2(d[2],hypot(*d[:2]))
 lateral=a[1]*cos(yaw)-a[0]*sin(yaw)
 bank=-atan2(lateral,11.8)+.042*sin(t*1.36)
 return rot(bank,pitch+.027,yaw)
def pose(t):
 R=attitude(point,t)
 return matrix(R,point(t)-R@v(5.4,0,0))
def mount(t):
 R=attitude(rig,t)
 return matrix(R,rig(t)-R@v(5.4,0,0))
def eye(t):return pt(mount(t),v(-.83,.59,.84))
focal=curve([(22,56),(25,54),(28,49),(30,49),(33,43),(35.5,40),(38,37),(41,39),(44,39),(47,38),(49.9,39),(51.25,42),(52.3,48),(53.4,84),(54.26,107),(54.77,101),(55.64,73),(56.65,37),(57.6,33),(59.57,38),(61.3,40),(63.55,37),(66.2,36),(68,39),(70,45),(73,41)])
def view(t,impulse):
 import zenith
 c=eye(t);w=attitude(rig,t-.18)
 hero=pt(aircraft(t),v(5.63,0,1.76))
 # Operator rides the turn, leads slowly on the wide shots, picks up the incoming track.
 d=hero+v(1.3+1.55*S(24.8,25.7,t)-2.87*S(25.75,28.9,t),0,-.52-1.55*S(25.25,26.2,t)+2.69*S(26.2,29.1,t))
 d+=v(.35*sin(1.66*t),0,.17*cos(2.61*t))
 wing=S(30.9,34.9,t)*(1-S(36.9,41.4,t))
 d=mix(d,point(t),.32*wing)
 d+=v(-4.6,0,-1.9)*S(39,43,t)
 d+=v(3.4,0,.87)*S(56,59,t)
 d+=v(1.51,0,.18)*S(56,58,t)*(1.-S(60.25,62.65,t))
 f=unit(d-c)
 # Wide intercept, long lens on the stricken twin, then fall back in behind 139.
 sweep=S(45.9,49.33,t)
 f=unit(mix(f,unit(v(-1,.325,.293-.071*S(50,52.3,t))),sweep*(1-S(53.3,55.56,t))))
 u=t-54.42
 loss=zenith.position(0,t)+v(-.16+.42*sin(3*t),.22,.29+.26*cos(t*2.8))
 follow=S(50.98,53.38,t)*(1-S(55.68,57.97,t))
 if follow:
  loss+=v(-1,0,1.45)*S(.38,1.6,u)
  f=unit(mix(f,unit(loss-c),follow))
 wide=S(60.1,63.8,t)*(1.-S(67,70.95,t))
 f=unit(mix(f,unit(v(-1,.29,.015+.068*sin(.9*(t-62)))),.92*wide))
 right=unit(np.cross(f,v(0,0,1)));up=np.cross(right,f)
 cloud=S(41.6,42.66,t)*(1-S(43.9,45.1,t))
 kick=impulse(t,30.34,4.5,5.9)+impulse(t,54.705,4.9,6.27)+.52*impulse(t,60.47,5.8,6.1)
 j=1+cloud*5
 # Residual gimbal tracking error, motor vibration and delayed pressure wave
 a=.005*sin(1.91*t)+.0028*cos(3.26*t)+.00059*j*sin(31.9*t)+.003*kick
 b=.004*cos(1.28*t)+.0022*sin(3.37*t)+.00052*j*sin(44.2*t)+.011*kick
 f=unit(f+(a*right+b*up)*min(1.,51/focal(t)[0]))
 roll=.31*atan2(w[2,1],w[2,2])+.011*sin(1.84*t)+.009*cloud*sin(7.51*t)+.016*kick+.071*S(54,55.9,t)-.082*S(56,58,t)
 return c,c+f,roll,float(focal(t)[0])
