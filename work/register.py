from shape import *
import numpy as np
import json
from PIL import Image,ImageDraw
def project(pt,param):
 d,az,el,roll,u,v,f=param
 n=np.array([sin(az)*cos(el),cos(az)*cos(el),-sin(el)])
 side=np.array([cos(az),-sin(az),0]);up=np.cross(side,n)
 X=np.array(pt)-np.array((5.29,0.,1.715))
 xx=X@side;yy=X@up;zz=d+X@n
 return np.array([u+f*(xx*cos(roll)-yy*sin(roll))/zz,v-f*(yy*cos(roll)+xx*sin(roll))/zz])
pts=[
 ('probe',(-2.246,0,1.925),(73,731),8),
 ('root',(-1.488,0,1.889),(185,739),6),
 ('dorsal',(0,0,2.19),(398,701),6),
 ('green',(0,-.401,1.811),(396,747),5),
 ('lip',(-.249,0,1.072),(358,847),7),
 ('port',body(.341,-1.306),(439,753),6),
 ('inlet',body(1.143,-1.065),(550,731),6),
 ('139',body_side(2.187,1.957,-1),(694,733),7),
 ('139',body_side(2.951,1.462,-1),(783,796),7),
 ('ogive',body_side(3.15,1.481,-1),(797,792),14),
 ('glass tip',(1.566,0,2.355),(594,676),10),
 ('front',hood(2.367,0),(710,637),9),
 ('hood',hood(3.065,0),(777,631),7),
 ('end',hood(3.753,0),(851,639),9),
 ('sill',hood(3.593,-1),(845,678),9),
 ('blade',(4.692,0,3.019),(961,601),14),
 ('trunk',(4.6,0,2.484),(943,661),13),
 ('fin1',(8.32,0,2.452),(1340,687),13),
 ('LE',wing(-.653,wing_bounds(.653)[0],1),(908,779),14),
 ('wingtip',wing(-3.575,9.002,-1),(1677,805),18),
 ('stab',stab(-1.826,13.071,0),(1860,793),12),
 ('gear1',(2.004,0,.241),(647,952),8),
 ('gear2',(6.987,-1.353,.329),(1286,931),6),
 ('gear3',(6.987,1.353,.329),(1120,909),9),
 ('finfront',(11.86,0,3.944),(1624,565),13),
 ('finend',(12.951,0,3.902),(1734,578),7),
 ('finback',(11.559,0,2.394),(1611,717),15),
 ('chute',(12.14,0,2.23),(1664,738),7),
 ('tailend',(12.1,0,1.604),(1673,794),10),
 ('keel',(9.35,0,.63),(1436,894),14),
 ('tip',(11.37,0,.98),(1582,863),11),
 ('exhaust',(11.31,-.535,1.6),(1594,804),20)
]
def fun(p):
 return np.array([k/w for label,pt,pix,w in pts for k in project(pt,p)-np.array(pix)]+[(p[3]-.01)/.05,(p[4]-1040)/80,(p[5]-770)/110])
def optimize(p):
 p=np.array(p,dtype=float)
 for i in range(24):
  r=fun(p)
  J=np.stack([(fun(p+t*.000001)-r)/.000001 for t in np.eye(len(p))],axis=1)
  dp=np.linalg.lstsq(J,r,rcond=None)[0]
  p=min([p-a*dp for a in [1,.5,.25,.1,.01,.001,0]],key=lambda t:np.linalg.norm(fun(t)))
 return p
p=optimize([18,.47,0.,.0,1000,767,2096.])
if __name__=='__main__':
 print(p)
 im=Image.open('references/f_23.jpg');dr=ImageDraw.Draw(im)
 for label,pt,pix,w in pts:
  val=project(pt,p)
  print(label,pix,tuple(np.round(val).astype(int)),tuple(np.round(val-pix).astype(int)))
  dr.line([pix,tuple(val)],(7,220,209),2)
  x,y=val;dr.ellipse((x-3,y-3,x+3,y+3),fill=(235,119,42))
 im.crop((0,490,2000,1020)).save('qa/registration.jpg',quality=96)
 json.dump(list(p),open('register.json','w'))
