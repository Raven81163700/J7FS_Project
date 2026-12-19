from toolkit import *
from airframe import N0,N1,NLIM,M0,M1,MT,MB
G='Landing_Gear'
def tyre(centre,r,h,label):
 # Cross-section through shoulder, sidewall, rim flange and grooved crown. h half-width.
 q=Mesh()
 p=V(centre);w=h
 half=[(1.01,.497,'Sidewall'),(1.03,.547,'Sidewall'),(1.026,.591,'Sidewall'),(1.017,.665,'Sidewall'),(.992,.731,'Sidewall'),(.939,.801,'Sidewall'),(.862,.865,'Sidewall'),(.78,.909,'Rubber'),(.68,.947,'Rubber'),(.569,.972,'Rubber'),(.48,.985,'Rubber')]
 tread=[]
 for y in [.421,.142]:
  u=1-y*y*.064
  tread.extend([(y+.036,u-.0025,'Rubber'),(y+.025,u-.004,'Tread'),(y+.015,u-.024,'Tread'),(y-.014,u-.024,'Tread'),(y-.025,u-.002,'Rubber'),(y-.032,u+.001,'Rubber')])
 half=half+tread
 prof=[(-h*y,r*z,m) for y,z,m in half]+[(0,r,'Rubber')]+[(h*y,r*z,half[max(0,i-1)][2]) for i,(y,z,m) in reversed(list(enumerate(half)))]
 q.lathe(p,ey,prof,'Rubber',92,False,True)
 for s in SIDES:
  for y,z,r0,ma in [(1.027,.568,.005,'Tread'),(1.03,.589,.005,'Rubber'),(1.014,.681,.005,'Sidewall'),(.974,.754,.005,'Tread'),(.963,.769,.0064,'Sidewall'),(.876,.849,.004,'Tread')]:
   q.ring(p+ey*s*y*h,ey,r*z,r*r0,ma,72,5)
  for i in range(48):
   a=2*pi*i/48;v=ex*cos(a)+ez*sin(a)
   q.rod(p+ey*s*h*.92+v*r*.816,p+ey*s*h*.88+v*r*.847,r*.003,'Rubber',5)
 # Soft contact patch for ground pose
 q.v=[(x,y,max(.001,z)) for x,y,z in q.v]
 q.finish(label+' | Pneumatic • four channels',G,origin=p)
def wheel(p,r,w,label,small=False):
 p=V(p);tyre(p,r,w,label)
 q=Mesh()
 q.rod(p-ey*w*1.03,p+ey*w*1.03,.543*r,'Steel',64)
 nh=8 if small else 12
 for s in SIDES:
  d=ey*s
  def at(y):return p+d*y*w
  def spoke(t):return ex*cos(t)+ez*sin(t)
  profile=[(.7,.535,'Aluminum'),(.966,.536,'Machined'),(1.037,.551,'Bright alloy'),(1.075,.544,'Machined'),(1.083,.509,'Satin alloy'),(1.055,.488,'Hub'),(.97,.47,'Oxide'),(.954,.412,'Hub'),(.97,.354,'Hub'),(1.07,.30,'Oxide'),(1.087,.235,'Machined'),(1.109,.217,'Hub'),(1.096,.2,'Hub'),(1.172,.169,'Hub'),(1.185,.134,'Steel'),(1.183,.12,'Oxide'),(1.19,.064,'Hub'),(1.194,.01,'Hub')]
  q.lathe(p,d,[(y*w,z*r,m) for y,z,m in profile],'Hub',64,False)
  q.ring(at(1.062),ey,r*.488,r*.008,'Aluminum',56,6)
  q.ring(at(1.104),ey,r*.232,r*.012,'Machined',44,6)
  for i in range(nh):
   t=2*pi*i/nh;v=spoke(t);v2=spoke(t+pi/nh)
   a=at(.96)+v*r*.402
   q.rod(a,a+d*.005,r*.068,'Tread',14,r*.06)
   q.ring(a+d*.005,ey,r*.058,r*.006,'Hub',14,5)
   q.beam(at(.961)+v2*.476*r,at(1.058)+v2*.28*r,.024*r,.042*r,'Hub',spoke(t+pi/nh+pi/2))
   q.bolt(at(1.065)+v2*.266*r,d,.0195*r,'Machined',True)
   if not small and i%2==0:q.bolt(at(1.178)+v*.15*r,d,.018*r,'Brass')
  q.rod(at(1.15),at(1.235),.117*r,'Hub',36,.109*r,bevel=.002)
  q.rod(at(1.232),at(1.25),.082*r,'Steel',12)
  q.rod(at(1.248),at(1.264),.061*r,'Aluminum',6)
  q.rod(at(1.263),at(1.268),.033*r,'Graphite',10)
  v=spoke(2.59)
  q.rod(at(.971)+v*.468*r,at(1.196)+v*.426*r,.012*r,'Brass',10)
  q.rod(at(1.183)+v*.429*r,at(1.227)+v*.419*r,.016*r,'Graphite',10)
 q.finish(label+' | Forged split hub • valve & retainers',G,origin=p)
def conduit(q,pts,r=.006,m='Hose',ferrule='Brass',n=8):
 pts=list(map(V,pts))
 q.tube(smoothpath(pts,5),r,m,n)
 for p,t in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
  u=(t-p).normalized()
  q.rod(p,p+u*.022,r*1.76,ferrule,8);q.rod(p+u*.022,p+u*.036,r*1.4,'Aluminum',10)
def actuate(q,a,b,r,ma='Hydraulic',ratio=.58,eye=ey):
 a,b=V(a),V(b)
 def f(t):return a.lerp(b,t)
 q.rod(a,b,r*.56,'Chrome',18)
 q.rod(f(.056),f(ratio),r,ma,20,bevel=.0021)
 q.rod(f(.09),f(.21),r*1.08,ma,20,bevel=.0011)
 q.rod(f(ratio-.066),f(ratio-.02),r*1.095,'Steel',20)
 q.rod(f(ratio-.02),f(ratio+.01),r*1.03,'Machined',20)
 for p in (a,b):
  q.rod(p-eye*r*1.03,p+eye*r*1.03,r*.96,'Titanium',16,bevel=.001)
  for s in SIDES:q.bolt(p+s*eye*r*1.03,s*eye,r*.478,'Brass')
def forward():
 x=2.004;p=V((x,0,.241))
 wheel(p,.248,.070,'10 | Nose wheel',True)
 q=Mesh();a=V((1.788,0,.583));b=V((1.944,0,1.346));d=(b-a).normalized()
 def f(u):return a.lerp(b,u)
 q.rod(a-d*.023,b,.038,'Chrome',32)
 q.lathe(a,d,[(.0,.058),(.018,.071),(.089,.068),(.101,.061),(.111,.058)],'Cool grey',32)
 q.lathe(a,d,[(.228,.059),(.235,.066),(.265,.066),(.271,.057),(.379,.055),(.404,.062),(.454,.062),(.486,.049),(.718,.055),(.768,.068)],'Hydraulic',32)
 for h,r,m in [(.264,.067,'Steel'),(.228,.061,'Machined'),(.104,.062,'Steel'),(.363,.054,'Titanium'),(.42,.063,'Machined')]:
  q.ring(a+d*h,d,r,.004,m,28,7)
 q.rod(b-ey*.174,b+ey*.174,.044,'Cool grey',24)
 q.rod(p-ey*.136,p+ey*.136,.031,'Steel',24)
 q.rod(a-ey*.116,a+ey*.116,.046,'Hydraulic',28,bevel=.005)
 q.finish('11 | Steering post • oleo',G)
 q=Mesh()
 for s in SIDES:
  y=s*.118
  a1=(1.738,y,.584);b1=(2.017,y,.239)
  poly=[(1.747,y,.62),(1.818,y,.605),(1.858,y,.512),(2.037,y,.27),(2.043,y,.227),(2.021,y,.199),(1.968,y,.20),(1.92,y,.304),(1.796,y,.469),(1.733,y,.533)]
  q.prism(poly,-ey*s*.027,'Cool grey')
  q.rod((1.788,y,.577),(1.788,s*.06,.577),.048,'Hydraulic',18)
  q.rod(p+ey*s*.089,p+ey*s*.127,.043,'Cool grey',24,bevel=.003)
  q.rod(p+ey*s*.124,p+ey*s*.135,.029,'Steel',16)
  q.bolt(p+s*ey*.135,s*ey,.016,'Aluminum',True)
  q.beam((1.775,y,.581),(1.991,y,.243),.019,.014,'Hydraulic',ey)
  for i in range(3):
   c=V((1.826+.05*i,y,.5-.078*i))
   q.rod(c,c+s*ey*.002,.012-i*.0013,'Steel',12)
  q.bolt((1.788,y,.58),ey*s,.017)
 q.finish('12 | Trailing forks and axle',G,bevel=.0031)
 q=Mesh()
 # steering motor, links, torque scissors and hydraulic lines
 for s in SIDES:
  A=f(.081)+ey*s*.039; B=V((1.963,s*.039,.757)); C=f(.406)+ey*s*.039
  q.beam(A,B,.023,.026,'Titanium',ey);q.beam(B,C,.021,.027,'Cool grey',ey)
  for P in [A,B,C]:
   q.rod(P-ey*.017,P+ey*.017,.019,'Hydraulic',14);q.bolt(P+ey*s*.017,ey*s,.009)
  q.rod((1.791,s*.064,.935),(1.858,s*.064,.814),.038,'Steel',18,bevel=.003)
  q.rod((1.821,s*.078,.93),(1.871,s*.078,.835),.029,'Cool grey',20)
  q.bolt((1.831,s*.107,.883),ey*s,.012,'Machined')
  q.rod((1.731,s*.12,1.356),(1.939,s*.071,1.086),.027,'Belly primer',14)
  conduit(q,[(1.878,.116*s,1.313),(1.776,.10*s,1.12),(1.76,.078*s,.965),(1.806,.089*s,.825)],.007)
  conduit(q,[(1.782,.074*s,.879),(1.724,.071*s,.848),(1.698,.069*s,.74),(1.696,.061*s,.616),(1.754,.07*s,.549)],.006)
  q.box((1.78,.067*s,.978),(.06,.034,.052),'Titanium')
  q.rod((1.796,.103*s,.573),(1.787,.126*s,.594),.008,'Brass',10)
 q.rod((1.98,-.122,1.11),(1.98,.122,1.11),.034,'Hydraulic',18)
 actuate(q,(1.007,0,1.388),(1.871,0,.958),.034,'Cool grey')
 q.finish('13 | Torque links • steering motor & hoses',G)
 # sculpted paired nose doors
 for s in SIDES:
  tag=side_name(s); q=Mesh()
  def door(x,v,wall):
   ztop=body(x,s*NLIM)[2]
   dz=.161-.052*(1-step(x,N0,N0+.112))-.024*step(x,N1-.099,N1)
   y=abs(body(x,s*NLIM)[1])
   return (body(x,s*NLIM)[0],s*(y+.099*v+.033*sin(pi*v)+wall*.005),ztop-dz*v+.016*(x-1.32))
  pairgrid(q,partition(N0-.002,N1+.012,.038,[N0+.04,N0+.086,N1-.054]),seq(0,1,12),door,'Porcelain','Duck egg','Fairing',flip=s<0)
  q.finish('14 | Nose door'+tag,G)
  q=Mesh()
  for v in [.13,.84]:
   q.tube([door(t,v,-1) for t in seq(N0+.025,N1-.023,26)],.006,'Hydraulic',8)
  for x in [.638,.862,1.13,1.404,1.697,1.88]:
   q.tube([door(x,v,-1) for v in seq(.1,.87,10)],.005,'Gull gray',7)
   for v in [.11,.832]:q.bolt(door(x,v,1),s*ey,.0042,'Fairing')
  for x in [.653,1.194,1.785]:
   p0=V(door(x,.054,0));q.rod(p0-ex*.057,p0+ex*.057,.011,'Titanium',12)
   q.beam(p0,p0+ez*.054,.03,.02,'Duck egg',ex)
  actuate(q,(.829,s*.145,1.213),V(door(.924,.744,-1))-ey*s*.035,.013,'Titanium',.59,ex)
  q.box(V(door(.924,.744,-1))-ey*s*.018,(.064,.035,.029),'Duck egg')
  q.finish('15 | Door frames & hinges'+tag,G)
 # wheel box ribbing and electrics
 q=Mesh()
 for x in seq(.563,1.95,8):
  q.rod((x,-.165,1.447),(x,.165,1.447),.009,'Belly primer',9)
  for s in SIDES:q.rod((x,s*.154,1.447),body(x,s*NLIM,-.038),.0085,'Belly primer',10)
 for s in SIDES:
  for j in range(3):
   z=1.15+.048*j
   conduit(q,[(.63,s*.15,z),(.865,s*.157,z+.084),(1.26,s*.151,z+.114),(1.65,s*.153,z+.063),(1.86,s*.139,z+.083)],.0058,'Hose' if j==1 else 'Aluminum')
  for x in [.629,1.847]:
   y=.148 if x<1 else .139
   q.box((x,s*(y+.012),1.202+(.083 if x>1 else 0)),(.042,.034,.16),'Duck egg')
   for i in range(3):
    z=1.15+.048*i+(.083 if x>1 else 0)
    q.rod((x,s*(y-.013),z),(x,s*(y+.015),z),.011,'Titanium',8)
 q.box((.837,0,1.415),(.181,.211,.076),'Cool grey')
 q.box((.837,0,1.449),(.215,.245,.021),'Duck egg')
 for a in SIDES:
  for d in SIDES:q.bolt((.837+a*.071,.087*d,1.377),-ez,.006,'Steel')
 q.finish('16 | Forward bay frames and pressure lines',G)
def main_leg(s):
 tag=side_name(s);p=V((6.987,1.353*s,.329));d=ey*s
 wheel(p,.337,.101,'20 | Main wheel'+tag)
 c=V((6.984,s*1.526,.354));top=V((6.928,s*1.574,1.559));a=(top-c).normalized()
 def F(z):return c+(top-c)*((z-c.z)/(top.z-c.z))
 q=Mesh()
 q.rod(p-d*.129,p+d*.232,.046,'Steel',28,bevel=.003)
 q.rod(p+d*.138,p+d*.212,.069,'Hydraulic',28,bevel=.004)
 q.rod(p+d*.213,p+d*.226,.048,'Titanium',24)
 q.bolt(p+d*.227,d,.028,'Machined',True)
 q.rod(c,a*.17+c,.069,'Hydraulic',24,.056,bevel=.006)
 q.rod(F(.416),F(1.16),.044,'Chrome',30)
 q.lathe(F(.666),a,[(0,.061),(.008,.068),(.039,.068),(.049,.061),(.169,.059),(.175,.065),(.221,.065),(.234,.058),(.301,.055),(.705,.059),(.744,.067),(.829,.081),(.892,.082)],'Hydraulic',32)
 for h,r,m in [(.468,.064,'Steel'),(.685,.068,'Titanium'),(.71,.067,'Machined'),(.87,.068,'Steel'),(.951,.056,'Titanium'),(1.134,.058,'Cool grey'),(1.35,.063,'Steel')]:
  q.rod(F(h-.008),F(h+.008),r,m,30)
 q.rod(top-ex*.278,top+ex*.21,.067,'Steel',28)
 for dx in [-.229,.157]:
  q.rod(top+(dx-.032)*ex,top+ex*(dx+.032),.082,'Gull gray',28)
  q.box(top+ex*dx+ez*.022,(.09,.148,.078),'Cool grey')
 q.rod(F(1.4),F(1.4)-d*.166,.043,'Duck egg',24)
 q.finish('21 | Oleo, axle and trunnion'+tag,G)
 q=Mesh()
 # Trapezoidal torsion scissors
 for k in SIDES:
  pts=[F(.488)+d*k*.046,F(.601)-ex*.151+d*k*.046,F(.822)+d*k*.046]
  for A,B in zip(pts,pts[1:]):
   q.beam(A,B,.022,.031,'Cool grey',ey)
  for A in pts:
   q.rod(A-ey*.016,A+ey*.016,.023,'Hydraulic',16)
   q.bolt(A+ey*s*k*.014,ey*s*k,.011)
 q.rod(F(.601)-ex*.151-ey*.06,F(.601)-ex*.151+ey*.06,.012,'Machined',16)
 # inboard folding stay and main retract cylinder
 A=V((6.593,s*.536,1.308));B=V((6.673,s*1.044,1.152));C=F(.943)
 for k in SIDES:
  q.beam(A+ex*k*.031,B+ex*k*.031,.029,.039,'Cool grey',ex)
  q.beam(C+ex*k*.029,B+ex*k*.029,.024,.033,'Titanium',ex)
 for P in (A,B,C):
  q.rod(P-ex*.081,P+ex*.081,.041,'Hydraulic',18,bevel=.004)
  q.bolt(P-ex*.082,-ex,.019,'Steel',True);q.bolt(P+ex*.082,ex,.018)
 actuate(q,(7.169,s*.735,1.481),F(1.042),.038,'Cool grey',.57,ex)
 actuate(q,(6.84,s*.679,1.413),B,.024,'Titanium',.53,ex)
 q.rod((7.162,s*.701,1.504),F(1.335),.015,'Gull gray',12)
 # Trunnion blocks tie all stay eyes back to the well roof and centre frames.
 for xx,yy,zz in [(7.169,.735,1.481),(6.84,.679,1.413),(7.162,.701,1.504),(6.583,1.216,1.48)]:
  pt=V((xx,yy*s,zz))
  ceil=V(wing(s*yy,xx,1,-.011))
  q.beam(pt,ceil,.105,.073,'Belly primer',ex)
  q.rod(pt-ex*.063,pt+ex*.063,.032,'Gull gray',18)
  q.bolt(pt-ex*.0628,-ex,.013,'Steel')
  q.bolt(pt+ex*.0628,ex,.013,'Machined')
 q.beam(A,(6.586,.364*s,1.318),.092,.08,'Gull gray',ex)
 q.beam((6.586,.411*s,1.32),(6.67,.401*s,1.236),.105,.086,'Belly primer',ex)
 q.beam(A,(6.578,.542*s,1.569),.072,.071,'Titanium',ex)
 # Connection from the forward truss to the leg
 q.rod((6.583,s*1.216,1.48),F(1.22),.024,'Titanium',16)
 q.finish('22 | Folding braces & torque scissors'+tag,G,bevel=.0013)
 q=Mesh()
 for j,m in enumerate(['Hose','Machined','Hose']):
  dx=(j-1)*.019
  conduit(q,[top+V((dx,-.22*s,-.046)),F(1.44)+V((dx,.04*s,-.01)),F(1.27)+V((dx,.071*s,0)),F(1.093)+V((dx,.071*s,0)),F(.929)+V((dx,.078*s,.0)),F(.823)+V((dx-.011,.064*s,.0))],.0058,m,'Titanium')
 # A small banjo block at the axle takes the two brake lines. Leave
 # enough free flex length to bridge the exposed stroke of the piston.
 q.box(F(.847)+d*.070,(.084,.036,.055),'Titanium')
 q.box(F(.386)-ex*.052+d*.033,(.049,.064,.048),'Hydraulic')
 q.rod(F(.384)-ex*.061-d*.054,F(.384)-ex*.061+d*.053,.017,'Titanium',14)
 q.bolt(F(.384)-ex*.061+d*.054,d,.010,'Machined',True)
 for i in range(2):
  w=i*.022
  start=F(.823)+d*.079-ex*(.003+w)
  end=F(.389)+d*(.022+w)-ex*.075
  conduit(q,[start,F(.782)+d*.083-ex*(.049+w),F(.664)+d*.109-ex*(.110+w),F(.51)+d*(.081+w*.70)-ex*(.111+.018*i),F(.42)+d*(.027+w)-ex*(.111+.015*i),end],.0076-i*.0017,'Hose')
  q.rod(end+ex*.009,end-ex*.008,.0115-i*.0012,'Titanium',6)
 for z in [.849,1.139,1.346]:
  q.box(F(z)+d*.072,(.076,.017,.012),'Machined')
  for k in [-1,1]:
   q.bolt(F(z)+d*.0804+ex*k*.031,d,.0042,'Steel')
 for z in [1.346,1.138,.954]:
  q.rod(F(z-.006),F(z+.006),.077,'Titanium',24)
 q.box(F(1.295)-ex*.063,(.035,.064,.144),'Steel')
 for z in [1.243,1.301,1.35]:q.bolt(F(z)-ex*(.0804-.046*(z-1.295)),-ex,.007,'Brass')
 q.finish('23 | Brake hoses and junctions'+tag,G)
 # Red aft shield on gear leg, hinged lower shoe of reduced width.
 q=Mesh()
 def shield(z,t,k):
  c=F(z)
  x=.103+.304*step(z,.781,.348)+.056*step(z,.506,.21)
  y=s*mix(1.241,1.635,t)+.019*s*(.64-z)
  if z<.6:y=s*(1.422+(abs(y)-1.422)*(.91-.251*step(z,.60,.21)))
  return (c.x+x+.051*sin(pi*t)+k*.005,y,z)
 for z0,z1 in [(.213,.586),(.593,1.492)]:
  pairgrid(q,seq(z0,z1,15),seq(0,1,17),shield,'Red','Duck egg','Red oxide',flip=s>0)
 q.finish('24 | Scarlet leg shield'+tag,G)
 q=Mesh()
 for t in [0,1]:
  def hem(z,a):
   return V(shield(z,t,1))+ex*(-a*.038)+ey*s*(t-.5)*.012*(1-cos(a*pi/2))
  for z0,z1 in [(.213,.586),(.593,1.492)]:
   q.grid(seq(z0,z1,15),seq(0,1,4),hem,'Red',flip=(t==1)==(s>0))
   q.tube([hem(z,1) for z in seq(z0,z1,15)],.0034,'Red oxide',8)
 for t in [.08,.91]:
  q.tube([shield(z,t,-1) for z in seq(.233,1.451,34)],.008,'Gull gray')
 for z in [.255,.458,.57,.613,.818,1.078,1.339,1.439]:
  q.tube([shield(z,t,-1) for t in seq(.081,.916,12)],.007,'Gull gray',8)
  for t in [.123,.846]:q.bolt(shield(z,t,1),ex,.0048,'Red oxide')
 for z in [1.352,.868,.439]:
  q.beam(F(z),shield(z,.82,-1),.023,.037,'Steel',ez)
 q.finish('25 | Brace shoes & shield reinforcement'+tag,G)
def maindoor(s):
 tag=side_name(s);q=Mesh()
 # The inner doors hang clear of the main wheel cutout.
 def door(t,u,b):
  x=5.42+1.007*t
  z=1.439-u*(.838-.124*(step(t,.12,0)+step(t,.87,1))-.051*step(t,.15,0))
  y=.996-.102*u-.072*sin(pi*u)+.068*sin(pi*t)
  return x,s*(y+b*.009),z
 for lo,hi in [(0,.515),(.526,1)]:
  pairgrid(q,seq(.0,1,27),seq(lo,hi,12),door,'Off white','Belly primer','Fairing',flip=s<0)
 q.finish('26 | Inboard clamshell'+tag,G)
 q=Mesh()
 for t in [.042,.232,.489,.763,.958]:
  q.tube([door(t,u,-1) for u in seq(.023,.965,18)],.014,'Duck egg',10)
  if t in [.042,.958]:q.tube([door(t,u,1) for u in seq(.037,.958,20)],.005,'Fairing')
 for u in [.064,.482,.561,.925]:
  q.tube([door(t,u,-1) for t in seq(.029,.971,29)],.011,'Duck egg',9)
  for t in [.074,.315,.674,.915]:q.bolt(door(t,u,1),s*ey,.006,'Fairing')
 for t in [.13,.82]:
  p=V(door(t,0,0))
  q.rod(p-ex*.062,p+ex*.062,.028,'Titanium',16)
  q.beam(p,p+ez*.098,.052,.046,'Gull gray',ex)
 for t in [.21,.52,.826]:
  p=V(door(t,.52,0));q.rod(p-ex*.041,p+ex*.041,.013,'Steel',16)
 q.beam((5.753,s*.19,1.435),(5.753,s*.36,1.405),.047,.052,'Belly primer',ex)
 actuate(q,(5.753,s*.351,1.407),V(door(.32,.411,-1))-ey*s*.028,.021,'Hydraulic',.51,ex)
 q.box(V(door(.32,.411,-1))-ey*s*.019,(.071,.039,.061),'Gull gray')
 q.finish('27 | Door framing & positioners'+tag,G)
 # Continuation of wing into wells, boxed spars, pipes and rod ends
 q=Mesh()
 for a,b,c,d in [(.514,1.131,5.37,6.684),(.751,1.704,6.615,7.248)]:
  for x in [c,d]:
   if d==6.684 and x==d:b1=.751
   else:b1=b
   if c==6.615 and x==c:a1=1.131
   else:a1=a
   q.grid(seq(a1,b1,20),[-1,1],lambda y,k:wing(y*s,x,k,-.003),'Gull gray',flip=(s<0)==(x==d))
  for y in [a,b]:
   if y<.7:continue
   if y==1.131:d1=6.615
   else:d1=d
   if y==.751:c1=6.684
   else:c1=c
   q.grid(seq(c1,d1,26),[-1,1],lambda x,k:wing(y*s,x,k,-.003),'Belly primer',flip=(s<0)==(y==a))
 for t in seq(MT+.048,MB-.059,6):
  q.rod((M0+.02,s*.218,body(M0,t)[2]),(M1,s*.218,body(M1,t)[2]),.0087,'Titanium',10)
 for x in [5.468,5.581,5.704,5.93,6.16,6.38,6.51,6.62]:
  q.beam((x,s*.601,1.653),(x,s*1.11,wing(s*1.11,x)[2]-.016),.024,.038,'Gull gray',ex)
  q.rod((x,s*.246,1.05),(x,s*.246,1.56),.013,'Gull gray',12)
 for i,m in enumerate(['Hose','Aluminum','Titanium','Hose']):
  u=.031*i
  conduit(q,[(5.437,s*.345,1.221+u),(5.611,s*.316,1.244+u),(6.137,s*.315,1.224+u),(6.351,s*.361,1.21+u),(6.582,s*.369,1.36+u)],.007,m)
 q.box((6.23,s*.273,1.295),(.131,.115,.193),'Gull gray')
 q.finish('28 | Spar web & wheel well plumbing'+tag,G)
def build():
 forward()
 for s in SIDES:main_leg(s);maindoor(s)
