from toolkit import *
from dashboard import board,controls,label
from landing import conduit
G='Cockpit'
def cushion(name,p,size,m,tilt=0,crease=True):
 q=Mesh();origin=V(p);rot=rotation((0,tilt,0))
 rx,ry,rz=V(size)*.5
 def pt(t,v):
  x=rx*pow_s(cos(v),.405)*pow_s(cos(t),.39)
  y=ry*pow_s(cos(v),.405)*pow_s(sin(t),.39)
  z=rz*pow_s(sin(v),.47)
  if crease:
   x+=.003*sin(117*y+12*z)*clamp((-x/rx-.75)*4)+.002*sin(z*115-y*28)*clamp((-x/rx-.89)*8)
   y+=.002*sin(z*93)*clamp(abs(y)/ry)
  return origin+rot@V((x,y,z))
 row=q.grid(seq(-pi,pi,56)[:-1],seq(-pi*.5,pi*.5,29),pt,m)
 bridge(q,row[-1],row[0],m,True,True)
 q.finish(name,G,merge=True)
 q=Mesh()
 q.tube([pt(t,.17) for t in seq(0,2*pi,80)[:-1]],.0026,'Web edge' if m=='Olive drab' else 'Leather',7,True)
 q.finish(name+' • sewn edge',G)
def strap(q,pts,w,across=ey,m='Olive web',stripe=True):
 path=smoothpath(pts,5)
 def p(i,u,b):
  i=int(i);t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
  ax=V(across);n=t.cross(ax).normalized();r=n.cross(t).normalized()
  return path[i]+u*r*w+n*(.0015*b+.0025*(.64-3.45*u*u)+.0006*cos(22*u))
 pairgrid(q,list(range(len(path))),seq(-.5,.5,7),p,m,m,'Web edge')
 if stripe:
  for t in [-.415,.415]:
   for b in [-1,1]:
    q.tube([p(i,t,b) for i in range(len(path))],.00073,'Web edge',5)
def striped(q,pts,w):
 a=smoothpath(pts,7)
 for i in range(len(a)-1):q.rod(a[i],a[i+1],w,'Warning' if (i//3)%2 else 'Graphite',10,caps=False)
def seat():
 q=Mesh()
 # Bucket and ejection rails
 q.box((3.164,0,1.617),(.533,.426,.13),'Gull gray')
 q.box((3.417,0,2.105),(.094,.417,.898),'Tub',(0,.179,0))
 for s in SIDES:
  q.box((3.532,s*.179,2.075),(.061,.044,1.079),'Steel',(0,.187,0))
  q.box((3.534,s*.18,2.075),(.066,.012,1.08),'Hydraulic',(0,.187,0))
  q.rod((3.427,s*.158,1.644),(3.627,s*.158,2.624),.025,'Hydraulic',18,.021)
  q.rod((3.578,s*.148,2.473),(3.625,s*.148,2.664),.015,'Steel',14)
  q.prism([(2.909,.192*s,1.602),(3.414,.192*s,1.602),(3.476,.192*s,2.15),(3.365,.192*s,2.161),(3.236,.192*s,1.849),(2.925,.192*s,1.775)],ey*.021*s,'Gull gray')
  q.box((3.104,.213*s,1.805),(.318,.037,.054),'Head pad',(0,-.18,0))
  q.rod((3.013,s*.221,1.751),(3.267,.221*s,1.789),.012,'Steel',12)
  for x in seq(2.956,3.311,5):
   q.bolt((x,s*.214,1.698),ey*s,.011,'Steel')
  q.rod((3.562,s*.21,2.435),(3.379,s*.21,2.335),.032,'Steel',18)
  q.rod((3.412,s*.214,2.348),(3.407,s*.228,2.349),.037,'Titanium',24)
  q.bolt((3.408,s*.227,2.349),ey*s,.012,'Steel')
 q.finish('16 | Escape seat • frame & guide rails',G,bevel=.0023)
 cushion('17 | Seat survival pack',(3.137,0,1.72),(.442,.385,.135),'Khaki',-.043)
 cushion('18 | Parachute back pad',(3.302,0,2.066),(.147,.378,.601),'Olive drab',.164)
 cushion('19 | Shoulder support',(3.381,0,2.353),(.153,.387,.164),'Leather',.16)
 cushion('20 | Padded headbox',(3.442,0,2.514),(.169,.296,.235),'Head pad',.171)
 q=Mesh();q2=Mesh()
 q.box((3.54,0,2.507),(.101,.326,.256),'Graphite',(0,.185,0))
 q.box((3.545,0,2.646),(.142,.287,.035),'Cool grey',(0,.104,0))
 for s in SIDES:
  q.box((3.508,s*.164,2.519),(.115,.023,.206),'Panel',(0,.165,0))
  q.box((3.471,s*.153,2.504),(.05,.014,.15),'Leather',(0,.172,0))
  for j in range(4):q.bolt((3.49+j*.009,s*.1754,2.447+j*.047),s*ey,.0077,'Machined')
  q.rod((3.573,s*.121,2.613),(3.577,s*.122,2.679),.016,'Bakelite',16)
  q.rod((3.571,s*.121,2.656),(3.576,s*.121,2.681),.0165,'Red oxide',16)
  q.box((3.578,.154*s,2.595),(.04,.051,.048),'Steel')
  q.rod((3.374,s*.097,2.409),(3.343,s*.097,2.408),.035,'Steel',16)
  q.rod((3.38,s*.144,2.387),(3.38,s*.036,2.387),.016,'Titanium',20)
  label(q2,(3.523,.1765*s,2.555),-s*ex,ez,.076,.021,31)
  q.rod((3.418,.167*s,2.414),(3.37,.203*s,2.412),.019,'Graphite',16)
  q.rod((3.375,.2*s,2.412),(3.338,.221*s,2.396),.011,'Indicator',16)
 q.finish('21 | Canopy breakers & restraint reels',G,bevel=.0026)
 q2.finish('22 | Safety pin tags',G)
 q=Mesh();r=Mesh()
 for s in SIDES:
  # shoulder webbing is laid over the upholstery, lap straps curl toward the buckle
  path=[(3.412,.102*s,2.396),(3.338,.102*s,2.419),(3.284,.105*s,2.368),(3.258,.118*s,2.271),(3.219,.117*s,2.115),(3.207,.103*s,2.013),(3.176,.092*s,1.927),(3.117,.089*s,1.814),(3.039,.066*s,1.813),(3.011,.032*s,1.853)]
  strap(q,path,.058,ey,'Olive web')
  a=V((3.234,s*.118,2.186))
  q.box(a,(.019,.074,.071),'Steel',(0,.156,0))
  for z in [-.031,.001,.031]:
   q.rod(a+V((-.013,-.036,z)),a+V((-.013,.036,z)),.005,'Machined',9)
  for y in [-.035,.035]:q.rod(a+V((-.013,y,-.031)),a+V((-.013,y,.031)),.004,'Machined',9)
  q.box(a-ex*.012,(.008,.049,.041),'Khaki')
  strap(q,[(3.108,.198*s,1.74),(3.147,.188*s,1.811),(3.126,.159*s,1.847),(3.039,.102*s,1.824),(3.019,.037*s,1.858)],.051,ex)
  q.rod((3.012,s*.018,1.859),(3.015,s*.051,1.856),.016,'Titanium',16)
  p=V((3.035,s*.118,1.83))
  q.box(p,(.057,.027,.016),'Steel',(0,-.14,0))
  for k in SIDES:
   q.rod(p+V((-.024,.011*k,.006)),p+V((.024,.011*k,.012)),.0031,'Machined',9)
  q.rod(p+V((.003,-.011,.009)),p+V((.003,.011,.009)),.0037,'Titanium',9)
  q.box(p+ez*.008,(.048,.014,.003),'Khaki',(0,-.14,0))
  q.rod((2.939,.189*s,1.713),(2.924,.189*s,1.801),.012,'Graphite',14)
  q.rod((2.927,.187*s,1.789),(2.922,.19*s,1.824),.021,'Red oxide',16)
  q.beam((3.193,.198*s,2.096),(3.374,.199*s,2.127),.022,.042,'Gull gray',ey)
  q.rod((3.193,s*.181,2.096),(3.195,s*.221,2.096),.027,'Steel',18)
  q.bolt((3.193,s*.221,2.096),s*ey,.008)
  # rear deck hoses
  conduit(r,[(3.72,s*.254,2.212),(3.65,s*.238,2.385),(3.651,s*.192,2.469),(3.567,s*.181,2.478)],.009,'Hose')
 q.rod((3.014,0,1.823),(3.014,0,1.875),.037,'Titanium',24,.033,bevel=.003)
 q.rod((3.014,0,1.872),(3.014,0,1.883),.027,'Red oxide',22,.022)
 q.box((3.014,0,1.884),(.012,.036,.003),'Ivory')
 striped(q,[(2.939,-.065,1.736),(2.918,-.058,1.784),(2.915,-.047,1.812),(2.917,0,1.825),(2.915,.047,1.812),(2.919,.058,1.784),(2.939,.065,1.737)],.009)
 q.finish('23 | Harness • shoulder and lap restraints',G)
 points=smoothpath([(3.324,-.203,2.12),(3.146,-.194,2.044),(3.082,-.194,1.922),(3.153,-.171,1.852),(3.243,-.128,1.924)],13)
 r.tube(points,.014,'Hose',12)
 for i in range(1,len(points)-1):r.ring(points[i],points[i+1]-points[i-1],.014,.0024,'Graphite',12,5)
 r.rod(points[-3],points[-1]+ez*.029,.019,'Cool grey',14)
 r.rod(points[-1]+ez*.022,points[-1]+ez*.038,.018,'Steel',18)
 r.finish('24 | Oxygen hose and lap connections',G)
def build():board();controls();seat()
