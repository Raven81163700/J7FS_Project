from toolkit import *
from landing import conduit
G='Cockpit'
def label(q,p,right,top,w,h,i):
 u=V(right);v=V(top);p=V(p)
 q.grid([-.5,.5],[-.5,.5],lambda x,y:p+u*x*w+v*y*h,'Placards',lambda x,y:((i%4+.5+.983*x)/4,1-(i//4+.5-.976*y)/14),smooth=False)
# Cockpit instrument board coordinates, with rake and a central overhanging eyebrow
TY=-.132
normal=V((cos(TY),0,-sin(TY)));up=V((sin(TY),0,cos(TY)))
def panel(y,z,x=0):return V((2.45,0,2.09))+ey*y+up*(z-2.09)+normal*x
def board():
 q=Mesh()
 shape=[(-.329,1.815),(.329,1.815),(.339,2.085),(.298,2.199),(.226,2.241),(.157,2.276),(-.157,2.276),(-.226,2.241),(-.298,2.199),(-.339,2.085)]
 q.prism([panel(y,z) for y,z in shape],normal*-.095,'Jade','Tub')
 q.finish('02 | Sloping main panel',G,bevel=.006)
 q=Mesh();q2=Mesh();q3=Mesh()
 # mechanical gauge stacks, individual machined bezels and knurled reset pins
 data=[(-.256,2.078,.041,0),(-.145,2.080,.054,1),(-.036,2.077,.0415,2),
 (-.258,1.978,.0425,5),(-.148,1.96,.051,6),(-.037,1.976,.042,12),
 (-.259,1.877,.041,10),(-.147,1.854,.035,11),(-.045,1.877,.041,19),
 (.092,2.008,.071,18),(.218,2.036,.04,7),(.296,2.036,.029,9),
 (.224,1.943,.041,3),(.134,1.885,.039,8),(.298,1.944,.028,16),(.223,1.856,.033,15),(.297,1.862,.028,14),
 (-.22,2.197,.033,4),(.201,2.17,.036,13)]
 for j,(y,z,r,k) in enumerate(data):
  c=panel(y,z,.0012);axis=normal
  def offset(y,z,o):return c+y*r*ey+z*r*up+axis*o
  if k not in (18,13):
   q.box(c+axis*.003,(.009,r*2.03,r*2.036),'Panel',(0,TY,0))
  q.lathe(c,axis,[(0,r*1.008),(.009,r),(.013,r*.972,'Steel'),(.016,r*.952),(.0167,r*.89),(.015,r*.861),(.012,r*.85),(.003,r*.855)],'Bakelite',36,False,True)
  if k==18:
   q.lathe(c,axis,[(.003,r*.926),(.020,r*.958),(.042,r*1.017),(.044,r*.957),(.023,r*.898),(.009,r*.843)],'Steel',48,False,True)
  q.ring(c+axis*.0163,axis,r*.91,.0011,'Machined' if k in (1,4,6,18) else 'Steel',32,5)
  centre=q2.vert(offset(0,0,.009),((k%5+.5)/5,1-(k//5+.5)/4))
  vv=[]
  for a in seq(0,2*pi,40)[:-1]:
   vv.append(q2.vert(offset(.876*cos(a),.876*sin(a),.009),((k%5+.5+.489*cos(a))/5,1-(k//5+.5-.489*sin(a))/4)))
  for i,v in enumerate(vv):q2.face([centre,vv[i-1],v],'Instruments',False)
  q3.rod(offset(0,0,.0123),offset(0,0,.0126),r*.864,'Crystal',32)
  for a in SIDES:
   for b in SIDES:
    if k in (18,13):continue
    p=offset(a*.84,b*.84,.0069)
    q.rod(p,p+.0019*axis,.003,'Titanium',10)
    q.beam(p-axis*(-.002)-up*.0017,p+axis*.002+up*.0017,.00071,.00051,'Graphite',ey)
  if j%3!=2:
   o=offset(.54,-.74,.011)
   q.rod(o,o+.015*normal,.004,'Steel',10)
   q.rod(o+.011*normal,o+.019*normal,.00523,'Bakelite',10)
 q.finish('03 | Instrument bezels, reset posts & screws',G)
 q2.finish('04 | Analog flight instruments • 19 faces',G)
 q3.finish('05 | Instrument crystal',G)
 q=Mesh();q2=Mesh()
 # signal light panel
 q.box(panel(.231,2.115,.01),(.023,.159,.068),'Graphite',(0,TY,0))
 for i in range(4):
  for j in range(3):
   v=panel(.175+i*.037,2.095+j*.0198,.023)
   q.box(v,(.004,.032,.016),'Steel',(0,TY,0))
   q.box(v+normal*.0024,(.004,.027,.011),['Red oxide','Oxide','Red oxide','Bakélite','Brass','Oxide'][(j*2+i)%6],(0,TY,0))
   label(q2,v+normal*.0046,ey,up,.028,.012,32+j*4+i)
 for i in range(3):
  v=panel(-.304+.023*i,2.145,.011)
  q.rod(v-normal*.012,v+normal*.015,.010,'Bakelite',16)
  q.rod(v+normal*.015,v+normal*.019,.008,['Indicator','Warning','Oxide'][i],14)
 q.box(panel(-.135,2.18,.016),(.038,.074,.043),'Bakelite',(0,TY,0))
 for j in range(5):
  v=panel(-.16+j*.013,2.181,.036)
  q.box(v,(.003,.01,.022),'Steel',(0,TY,0))
  label(q2,v+normal*.0021,ey,up,.010,.019,48+j)
 for y,z,i in [(-.148,2.228,21),(-.035,2.14,17),(.045,1.908,24),(.265,2.162,26),(-.216,2.139,27)]:
  q.box(panel(y,z,.0008),(.003,.054,.017),'Bakelite',(0,TY,0))
  label(q2,panel(y,z,.00251),ey,up,.052,.0147,i)
 for j in range(7):
  k=panel(.022+j*.018,1.837,.016)
  q.rod(k-normal*.016,k,.0075,'Panel',14)
  q.rod(k,k+.003*normal,.0058,['Cyan','Oxide','Nav red','Oxide','Brass','Oxide','Cyan'][j],10)
 q.finish('06 | Caution annunciator & counter',G)
 q2.finish('07 | Panel legends',G)
 # Aerodynamic coaming and reflector sight
 q=Mesh()
 def cowl(t,a,k):
  x=mix(2.015,2.52,t)
  w=mix(.211,.313,t)
  return x,w*sin(a),2.202-.048*t+.179*cos(a)+k*.0065
 pairgrid(q,seq(0,1,13),seq(-1.38,1.38,37),cowl,'Panel','Tub','Seal')
 q.tube([cowl(1,a,1) for a in seq(-1.38,1.38,36)],.012,'Bakelite')
 def cap(x,y,h=0):
  t=(x-2.015)/.505
  a=asin(y/mix(.211,.313,t))
  return V(cowl(t,a,1))+ez*h
 for s in SIDES:
  for i in range(7):
   x=2.07+i*.039
   a=cap(x,.121*s,.001);b=cap(x+.024,.115*s,.001)
   q.rod(a,b,.004,'Black',10)
   q.rod(a+ey*s*.003,b+ey*s*.003,.0018,'Graphite',8)
  for x in [2.051,2.176,2.304,2.431]:
   t=(x-2.015)/.505
   p=V(cowl(t,1.11*s,1))
   n=V((0,.8*s,.6))
   q.rod(p-n*.002,p+n*.0012,.0042,'Steel',12)
  # Shield attachment strips following the instrument hood.
  for angle in [1.09,1.32]:
   q.tube([V(cowl(t,angle*s,1)) for t in seq(0,1,34)],.0021,'Bakelite',8)
 # Bent sheet closing the leading edge of the instrument brow.
 q.grid(seq(-1.38,1.38,45),[0,1],lambda a,t:lerp3(cowl(0,a,1),(2.015,.211*sin(a),2.184),t),'Graphite',flip=False)
 q.finish('08 | Instrument glare shield',G)
 q=Mesh()
 # Removable anti-glare shelf beneath the windscreen and its two demist ducts.
 def shelf(x,v,up=0):
  t=clamp((x-1.525)/.512)
  y=rail(x,1)[1]*v
  edge=rail(x,1)[2]-.022+.012*step(t,.21,.89)
  h=mix(2.316,2.356,step(t,.1,1))
  z=mix(h,edge,abs(v)**1.72)+up
  return V((x,y,z))
 pairgrid(q,seq(1.525,2.037,36),seq(-1,1,38),lambda x,v,b:shelf(x,v,(b-1)*.005),'Panel','Tub','Graphite')
 for s in SIDES:
  q.tube([shelf(x,.834*s,.001) for x in seq(1.604,2.031,30)],.010,'Bakelite',12)
  q.tube([shelf(x,.774*s,.0048) for x in seq(1.649,2.02,30)],.0033,'Steel',9)
  for x in [1.659,1.732,1.825,1.921,1.99]:
   p=shelf(x,.834*s)
   n=(shelf(x+.001,.834*s)-p).normalized()
   q.rod(p-n*.004,p+n*.004,.0114,'Graphite',14)
   q.rod(p-n*.007,p-n*.004,.0115,'Titanium',14)
   q.bolt(shelf(x,.921*s,.0006),ez,.0031,'Steel')
  for x in seq(1.756,1.943,7):
   a=shelf(x,.25*s,.0012);b=shelf(x,.57*s,.0012)
   q.rod(a,b,.0041,'Black',9)
   q.rod(a+ex*.003,b+ex*.003,.0019,'Bakelite',8)
 for x in [1.693,1.991]:
  q.tube([shelf(x,v) for v in seq(-.77,.77,24)],.0016,'Steel',8)
 q.finish('08B | Windscreen sill and demist slots',G)
 q=Mesh()
 q.box((2.474,0,2.285),(.157,.211,.181),'Panel')
 q.box((2.544,0,2.291),(.041,.231,.151),'Graphite')
 q.box((2.569,0,2.298),(.011,.124,.119),'Bakelite')
 q.box((2.576,0,2.325),(.005,.095,.038),'Panel')
 for ii in range(11):
  pp=(2.579,-.041+ii*.0082,2.32)
  q.box(pp,(.0012,.0018,.012 if ii%5==0 else .007),'Wiring')
 q.box((2.58,.009,2.334),(.0025,.0028,.011),'Indicator')
 q.box((2.5,0,2.376),(.145,.188,.038),'Panel')
 q.rod((2.488,0,2.39),(2.488,0,2.411),.067,'Graphite',32)
 q.rod((2.488,0,2.406),(2.488,0,2.413),.054,'Cyan',32)
 q.ring((2.488,0,2.413),ez,.056,.0026,'Steel',40)
 for s in SIDES:
  for i in range(4):
   p=V((2.564,s*.091,2.234+.034*i))
   q.rod(p,p+ex*.016,.012,'Steel',14)
   q.rod(p+ex*.016,p+ex*.027,.010,'Cool grey',12)
   q.rod(p+ex*.027,p+ex*.028,.008,'Wiring',12)
   q.box(p+ex*.002-ey*.018*s,(.003,.009,.004),'Ivory')
  q.rod((2.558,s*.036,2.257),(2.598,s*.036,2.257),.021,'Graphite',16)
  q.rod((2.598,s*.036,2.257),(2.602,s*.036,2.257),.017,'Steel',16)
  q.box((2.602,s*.036,2.267),(.002,.003,.011),'Ivory')
  for z in [2.252,2.339]:q.bolt((2.5744,.057*s,z),ex,.004)
  for y in [.047,.073]:q.bolt((2.548,s*y,2.395),ez,.0035)
  # swept glass supports
  a=V((2.544,.091*s,2.387));b=V((2.434,.114*s,2.567))
  q.beam(a,b,.014,.013,'Panel',ey)
  q.beam((2.392,.093*s,2.368),b,.012,.013,'Graphite',ey)
  q.rod(b-.009*ey,b+.009*ey,.0124,'Bakelite',12)
  q.bolt(b+.01*ey*s,s*ey,.0062)
  q.rod((2.453,.083*s,2.385),(2.453,.112*s,2.39),.014,'Steel',18)
  q.rod((2.453,.107*s,2.39),(2.453,.135*s,2.39),.024,'Cool grey',24)
  q.rod((2.453,.132*s,2.39),(2.453,.14*s,2.39),.019,'Bakelite',20)
 q.finish('09 | Optical sight housing & adjusters',G,bevel=.0014)
 q=Mesh()
 # inclined combiner
 face=[(2.547,-.089,2.402),(2.547,.089,2.402),(2.441,.104,2.558),(2.427,.091,2.579),(2.427,-.091,2.579),(2.441,-.104,2.558)]
 q.prism(face,(.0035,0,.002),'Sight glass');q.tube(face+[face[0]],.0013,'Cyan',6)
 q.finish('10 | Reflector glass',G)
def controls():
 q=Mesh()
 # rudder pedals
 q.rod((2.073,-.191,1.533),(2.073,.191,1.533),.018,'Titanium',24)
 for s in SIDES:
  q.box((2.078,s*.161,1.51),(.089,.04,.082),'Gull gray')
  q.rod((2.073,s*.141,1.533),(2.073,s*.178,1.533),.029,'Hydraulic',18)
  q.bolt((2.073,s*.19,1.533),ey*s,.009)
  q.rod((2.10,s*.123,1.567),(2.192,s*.057,1.519),.014,'Titanium',16)
  q.box((2.345,s*.061,1.498),(.047,.056,.053),'Gull gray')
  q.rod((2.212,s*.04,1.69),(2.212,s*.196,1.69),.018,'Hydraulic',18)
  q.beam((2.058,s*.124,1.513),(2.21,s*.122,1.714),.042,.032,'Steel',ey)
  q.box((2.238,s*.125,1.702),(.027,.154,.125),'Titanium',(0,-.38,0))
  q.box((2.254,s*.125,1.703),(.023,.118,.106),'Rubber',(0,-.38,0))
  for i in range(6):q.box((2.246+i*.007,s*.125,1.75-i*.018),(.006,.128,.006),'Tread')
  q.rod((2.154,.061*s,1.521),(2.354,.062*s,1.514),.017,'Cool grey')
 q.finish('11 | Pedal carriers',G)
 q=Mesh()
 q.box((2.782,0,1.485),(.19,.192,.027),'Gull gray')
 for s in SIDES:
  for r in SIDES:q.bolt((2.782+.083*s,.084*r,1.498),ez,.0048)
 q.box((2.782,0,1.554),(.151,.159,.142),'Tub')
 q.rod((2.79,0,1.57),(2.79,0,1.665),.022,'Titanium',16)
 for z,r in [(1.619,.079),(1.633,.071),(1.646,.061),(1.66,.054),(1.673,.044)]:
  q.rod((2.791,0,z),(2.791,0,z+.014),r,'Rubber',24,r-.009)
 q.tube(smoothpath([(2.79,0,1.655),(2.73,0,1.752),(2.723,0,1.856),(2.768,0,1.95)]),.017,'Steel',18)
 q.rod((2.74,0,1.892),(2.791,0,2.014),.026,'Bakelite',18,.024)
 for j in range(5):
  q.ring((2.745+j*.0094,0,1.906+.021*j),(.42,0,1),.024,.0029,'Graphite',16,6)
 q.sphere((2.79,0,2.025),(.039,.042,.04),'Bakelite')
 q.box((2.783,0,2.035),(.046,.085,.042),'Panel')
 q.rod((2.793,-.022,2.036),(2.816,-.022,2.036),.016,'Red oxide',20)
 q.rod((2.815,-.022,2.036),(2.825,-.022,2.036),.012,'Indicator',16)
 q.rod((2.793,.019,2.033),(2.82,.019,2.033),.014,'Steel',18,.011)
 q.rod((2.787,.008,2.041),(2.787,.008,2.067),.011,'Machined',12)
 q.rod((2.787,.008,2.063),(2.787,.008,2.074),.015,'Bakelite',16)
 q.tube([(2.766,-.008,2.038),(2.736,-.008,2.014),(2.726,-.008,1.99),(2.728,-.008,1.964)],.006,'Indicator',8)
 conduit(q,[(2.793,.026,2.014),(2.786,.048,1.961),(2.717,.044,1.821),(2.715,.023,1.728),(2.755,.039,1.622)],.0041)
 q.finish('12 | Control column • grip & switches',G,bevel=.0015)
 for s in SIDES:
  tag=side_name(s)
  q=Mesh();q2=Mesh()
  q.box((2.951,s*.295,1.723),(.916,.144,.269),'Jade')
  q.box((2.954,s*.294,1.859),(.891,.139,.023),'Panel')
  for j in range(5):
   X=2.59+j*.172
   q.box((X,s*.294,1.874),(.163,.125,.0139),'Graphite' if j%2 else 'Panel')
   for k in SIDES:
    for h in SIDES:q.bolt((X+k*.070,s*.294+h*.052,1.8808),ez,.0035,'Aluminum',True)
   if s<0 and j in [1,2]:continue
   label(q2,(X+.052,s*.294,1.881),ey,-ex,.067,.018,[28,20,18,26,27][j] if s>0 else [29,27,26,30,16][j])
   for col in range(3):
    for row in range(3):
     p=V((X-.045+row*.031,s*.294+(col-1)*.036,1.881))
     q.rod(p-ez*.002,p+ez*.006,.010,'Steel',10,.0095)
     if j in [0,2,4] and col!=1:
      b=p+ez*.026+ex*(.009 if row==1 else -.007)
      q.rod(p,b,.0027,'Aluminum',8,.0025)
      q.rod(b,b+ez*.004,.0044,'Indicator' if (j+row)%4==0 else 'Wiring',8)
     else:
      q.rod(p+ez*.006,p+ez*.018,.009,'Red oxide' if (j+col+row)%7==0 else 'Bakelite',10)
      q.box(p+ez*.018,(.009,.002,.0015),'Ivory',(0,0,.35*(row-col)))
  # canopy release lever and sidewall details
  q.beam((2.603,s*.342,2.132),(3.182,s*.339,2.125),.024,.021,'Steel',ez)
  for j in range(4):
   x=2.563+j*.217
   q.box((x,s*.343,2.054),(.052,.013,.339),'Jade')
   for z in [1.935,2.017,2.115,2.185]:q.bolt((x,s*.3366,z),-s*ey,.0047,'Machined')
  q.box((2.575,s*.334,2.077),(.041,.035,.126),'Panel')
  q.box((3.527,s*.336,2.126),(.039,.027,.121),'Tub')
  for x in [2.718,2.937,3.148,3.293]:
   q.box((x,s*(.329-.007*step(x,3.04,3.34)),2.021),(.014,.019,.108),'Steel')
   for z in [1.975,2.067]:
    q.bolt((x,s*(.320-.007*step(x,3.04,3.34)),z),-ey*s,.004,'Machined')
  for i in range(3):
   z=1.98+i*.033
   conduit(q,[(2.588,s*.327,z+.063),(2.687,s*.332,z),(3.024,s*.328,z+.009),(3.32,s*.319,z+.012),(3.52,s*.332,z+.115)],.0055,'Hose' if i else 'Wiring')
  q.rod((2.682,.344*s,2.127),(2.685,.312*s,2.143),.025,'Graphite',18)
  q.rod((2.686,.311*s,2.143),(2.87,.295*s,2.149),.011,'Red oxide',14)
  q.rod((2.798,.300*s,2.149),(2.906,.287*s,2.149),.016,'Indicator',16,bevel=.003)
  q.finish('13 | Side consoles and circuit breakers'+tag,G)
  q2.finish('14 | Console placards'+tag,G)
 q=Mesh()
 # throttle quadrant
 q.box((2.848,-.293,1.902),(.286,.107,.061),'Tub')
 q.lathe((2.847,-.341,1.802),ey,[(0,.143),(.076,.143)],'Jade',30)
 q.ring((2.847,-.308,1.802),ey,.143,.008,'Steel',36)
 for i,t in enumerate(seq(-.954,.954,17)):
  p=V((2.847,-.328,1.802))+(ez*cos(t)+ex*sin(t))*.144
  q.rod(p,p+ey*(.014 if i%4 else .022),.0018,'Ivory',6)
 q.beam((2.826,-.286,1.92),(2.77,-.275,2.062),.028,.03,'Steel',ey)
 q.rod((2.775,-.319,2.061),(2.775,-.216,2.061),.034,'Bakelite',22,.037,bevel=.007)
 q.rod((2.775,-.217,2.061),(2.775,-.21,2.061),.018,'Red oxide',16)
 q.finish('15 | Throttle quadrant',G,bevel=.002)
