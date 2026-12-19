from math import *
import numpy as np,random
def v(*a):return np.array(a,dtype=float)
def unit(a):return a/max(1e-8,np.linalg.norm(a))
def sat(x):return max(0.,min(1.,x))
def S(a,b,t):
 u=sat((t-a)/(b-a));return u*u*(3-2*u)
def mix(a,b,t):return a+(b-a)*t
def rot(a=0,b=0,c=0):
 A,B,C=map(cos,(a,b,c));x,y,z=map(sin,(a,b,c))
 return np.array([[C*B,C*y*x-z*A,C*y*A+z*x],[z*B,z*y*x+C*A,z*y*A-C*x],[-y,B*x,B*A]])
def matrix(r,p):
 m=np.eye(4);m[:3,:3]=r;m[:3,3]=p;return m
def pt(m,p):return m[:3,:3]@p+m[:3,3]
def direction(t):
 return radians(12*S(21.9,23.9,t)+13*S(23.4,28,t)-9*S(29,33,t)+12*S(33.8,39.6,t)+11*S(39.8,44.3,t)+8*S(45,49,t)-40*S(47.5,56.5,t)+4*S(62,69,t))
def speed(t):
 u=max(0,t-15)
 return 12.6*min(9.9,u)+min(25,max(0,u-9.9))*5.8+max(0,u-34.9)*1.15
def yaw(t):return radians(-4*S(25,31,t)+7*S(31,38,t)-3*S(40,45,t))
def vel(t):
 a=direction(t);return speed(t)*v(-cos(a)*cos(yaw(t)),-cos(a)*sin(yaw(t)),sin(a))
path=[v(0,0,0)]
for i in range(8000):path.append(path[-1]+vel((i+.5)*.01)*.01)
def track(t):
 f=max(0.,t*100);i=int(f)
 return mix(path[i],path[i+1],f-i)
def aircraft(t):
 pitch=direction(t)+radians(7.1*S(20.4,21.94,t)-4.7*S(21.94,24,t)+.55*sin(2.1*t)*S(23,25,t))
 bank=radians(3*S(22,24,t)-16*S(24,27.5,t)+27*S(28.1,32,t)+10*S(32,34,t)-29*S(35.3,40,t)-10*S(40.5,43.4,t)+29*S(43.5,47.6,t)-24*S(48,52,t)+28*S(56,60.5,t)-24*S(60.5,64,t)+23*S(65,70,t)-9*S(70,73,t))
 r=rot(bank,pitch,yaw(t))
 pivot=v(6.987,0,.329)
 return matrix(r,track(t)+pivot-r@pivot)
from observer import lens,cuts
def boost(t):return S(14.967,15.085,t)*(1-S(24.54,24.97,t))
def power(t):return .17+.17*S(7.6,12.6,t)+.65*S(12.88,13.49,t)-.24*S(24.8,30.1,t)+.06*S(34,41,t)+.18*S(44.2,46.4,t)
def nozzles(t):
 m=aircraft(t)
 for s in [-1,1,0]:
  p=v(10.56,s*.9,1.08) if s else v(12.11,0,1.604)
  a=unit(v(1,.145*s,-.198 if s else 0))
  yield s,pt(m,p),m[:3,:3]@a
if __name__=='__main__':
 for t in (0,7,8,14,15,18,21.9,23,25,27,29.6,31,33,34.5,37.2,39.6,41,42.3,44.8,46,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73):
  c,l=lens(t);print(t,track(t).round(1),c[:3,3].round(1),(-c[:3,2]).round(2),l)

