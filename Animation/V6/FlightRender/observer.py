"""Physical camera stations. Times in seconds, 36 mm horizontal film gate.
'Flight unit' in the .blend carries the baked edit. No look-at constraints.
"""
from math import *
import numpy as np

cuts=[(0.,'01  |  机场观测台'),(8.,'02a  |  机坪 · 地勤'),(11.75,'02b  |  尾喷口 · 长焦'),
      (15.,'03a  |  助推 · 低位跟车'),(20.,'03b  |  跑道 · 固定摇摄'),
      (23.,'04  |  歼八伴飞 · 越过云海')]
def impulse(t,start,decay,hz):
 dt=max(t-start,0.)
 return (1-exp(-dt*66))*exp(-dt*decay)*(sin(dt*6.283*hz)+.39*sin(dt*4.37*hz))
def lens(t):
 from flight import v,aircraft,pt,unit,rot,S,matrix,track,vel
 m=aircraft(t); ctr=pt(m,v(5.63,0,1.76))
 roll=0
 if t<8:
  # Tripod on a shelter roof. Pressure arrives well after the impact flash.
  eye=v(84,-57,8.0)
  shock=impulse(t,2.1+310/343,5.3,6.8)+.29*impulse(t,1.66,6.2,8.5)
  aim=v(-160,82+10*S(1.4,6.7,t),34+12*S(1.4,6.4,t)-2.1*S(6.4,8,t))
  aim+=v(0,.57*sin(t*.92)+.36*shock,.28*sin(t*1.56)+.82*shock)
  roll=.0024*shock;foc=38.5+3.1*S(1,7,t)
 elif t<11.75:
  # Ground crew at the line. Half a step to clear a safety post.
  u=t-8
  w=S(-.45,2.1,u)
  eye=v(-5.9+1.68*w,-16.9-.64*w,1.47+.031*sin(u*4.9)+.096*w)
  aim=v(3.86+1.42*S(.08,3.7,u),0,1.68+.037*sin(3.11*u)+.035*sin(1.6*u))
  aim[0]+=.057*sin(2.6*u)+.013*cos(9.3*u)
  roll=.006*sin(3.29*u)-.008*(1-w)
  foc=45.5+2.*S(.28,3.85,u)
 elif t<15:
  u=t-11.75
  q=S(.33,2.66,u)
  j=impulse(t,12.23,5.,7.)*.6+impulse(t,13.12,6.5,8.)*.29
  eye=v(15.69+.12*sin(u*1.42),-10.24,.94+.044*sin(u*1.66))
  aim=v(10.13+2.79*q+.036*sin(2.86*u),0,1.51+.058*sin(2.23*u)+.044*j)
  foc=60.-3.7*q;roll=.002*sin(u*2.4)+.0032*j
 elif t<20:
  u=t-15
  # Dolly on the clear lane. The aircraft first pulls away from its nose.
  j=impulse(t,15.074,4.75,7.7)+.19*impulse(t,19.9,5.,7.1)
  d=S(.21,4.45,u)
  eye=track(t)+v(20.35-12.82*d,-17.1-3.42*d,.69+.35*d)
  aim=ctr+v(2.94-2.87*S(.12,3.6,u)+.21*sin(2.03*u)+.08*j,0,-.22+.036*sin(u*4.3)+.159*j)
  aim+=d*v(.009*sin(33.*t),0,.018*cos(37.*t))
  foc=40.2-3.6*d;roll=.011*j-.004*sin(2.4*u)
 elif t<23:
  # A low runway pan head. Track in angular space, then recover from the wake.
  u=t-22.32
  eye=v(track(22.32)[0]+5.6,-13.,.61)
  lag=.014+.020*S(-.42,-.02,u)-.031*S(.06,.27,u)
  P=pt(aircraft(t-lag),v(5.7,0,1.62))
  d=P-eye
  angle=atan2(d[1],d[0])+.015*cos(t*2.63)+.030*S(.06,.21,u)*(1.-S(.22,.56,u))
  j=impulse(t,22.432,6.3,8.2)
  elev=atan2(d[2],hypot(*d[:2]))+.014+.009*sin(4*u)+.011*j
  aim=eye+v(cos(angle)*cos(elev),sin(angle)*cos(elev),sin(elev))*np.linalg.norm(d)
  roll=.005*sin(t*3.7)-.017*exp(-28*u*u)+.014*j
  foc=31.5+34.*(1.-S(-2.06,-.31,u))
 else:
  import patrol
  eye,aim,roll,foc=patrol.view(t,impulse)
 f=unit(aim-eye);right=unit(np.cross(f,v(0,0,1)));up=np.cross(right,f)
 return matrix(np.array([right,up,-f]).T@rot(c=roll),eye),foc


