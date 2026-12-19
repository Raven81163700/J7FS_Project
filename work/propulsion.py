from toolkit import *
Z=1.604
def vec(t):return V((0,sin(t),cos(t)))
def pos(x,r,t):return V((x,r*sin(t),Z+r*cos(t)))
def turn(q,x,prof,m,n=80,caps=False,close=False):
 q.lathe((x,0,Z),ex,prof,m,n,caps,close)
def burnercan():
 g='Engine';q=Mesh()
 # Long reheat pipe, inner lining with rolled and lapped edges.
 turn(q,0,[(8.2,.391),(8.27,.413),(9.02,.422),(10.33,.437),(11.82,.443),(11.82,.468),(8.2,.482)],'Soot',104,False,True)
 q.finish('01 | Reheat tube','Engine',recalc=True)
 q=Mesh()
 for j in range(11):
  x=8.715+j*.267; r=.389+.00288*j
  def path(u,t):
   rr=r+.0079*(1-cos(58*t))+.0035*sin(pi*u)+.007*(step(u,0,.07)+step(u,1,.93))
   return pos(x+.2668*u,rr,t)
  q.grid([0,.056,.12,.51,.88,.95,1],seq(0,2*pi,232)[:-1],path,'Flame liner' if j%3 else 'Oxidized',flip=True,wrap=True)
  turn(q,x,[(0,r+.005),(.011,r-.001),(.019,r-.002),(.026,r+.003),(.027,r+.024),(0,r+.025)][::-1],'Hot steel',96,False,True)
 q.finish('02 | Corrugated flame shield • overlapping courses',g)
 q=Mesh()
 for i in range(44):
  c=i*2*pi/44
  def vane(q,t):
   r=.135+.265*q
   return pos(8.42+.091*t+.028*q,r,c+.186*t+.24*q-.041*sin(pi*q))
  q.grid(seq(0,1,4),seq(0,1,5),vane,'Inconel',flip=False)
 turn(q,0,[(8.218,.393),(8.31,.397)],'Depth',84,True)
 turn(q,0,[(8.33,.158),(8.44,.165),(8.476,.16),(8.495,.143),(8.628,.118),(8.9,.019),(8.915,.006)],'Oxidized',70,True)
 for x,r in [(8.486,.156),(8.535,.136),(8.634,.116)]:q.ring((x,0,Z),ex,r,.005,'Steel',56)
 # Turbine annular shroud and bearing housing.
 turn(q,0,[(8.354,.393),(8.605,.398),(8.619,.415),(8.359,.416)][::-1],'Hot steel',96,False,True)
 turn(q,0,[(8.29,.13),(8.362,.14)],'Oxidized',48,True)
 q.finish('03 | Turbine exit guide vanes and bullet',g)
 q=Mesh()
 # Annular stabilisers and radial supports seen at the end of the duct.
 for i,r in enumerate([.109,.216,.322]):
  turn(q,0,[(9.004,r),(9.067,r+.012),(9.074,r+.009),(9.027,r),(9.074,r-.011),(9.061,r-.016)],'Hot steel',84,False,True)
  turn(q,0,[(9.224,r),(9.282,r+.014),(9.292,r+.011),(9.248,r),(9.292,r-.011),(9.282,r-.014)],'Inconel',84,False,True)
 for i in range(12):
  t=i*pi/6
  q.beam(pos(9.089,.066,t),pos(9.089,.406,t),.017,.046,'Oxidized',vec(t+pi/2))
  q.rod(pos(9.183,.071,t),pos(9.183,.396,t),.008,'Inconel',12)
  for r in [.109,.216,.322]:
   q.rod(pos(9.046,r,t),pos(9.261,r,t),.005,'Inconel',10)
   q.rod(pos(9.172,r,t),pos(9.191,r,t),.009,'Hot steel',10)
 turn(q,0,[(8.89,.021),(9.01,.072),(9.164,.076),(9.288,.039),(9.324,.018)],'Hot steel',40,True)
 q.finish('04 | Concentric flameholders','Engine')
def nozzle():
 g='Exhaust'
 # Annular heat shield, with fastener strips and bands
 q=Mesh()
 def R(x):return curve(x,[(11.287,.533),(11.308,.536),(11.38,.534),(11.785,.496),(11.99,.484),(12.078,.481)])[0]
 def uv(x,t):return ((x-11.27)/.838,.5-t/(2*pi)*.989)
 q.grid(partition(11.302,12.078,.04,[11.314,11.327,11.365,11.382,11.92,12.028,12.066]),seq(-pi,pi,176),lambda x,t:pos(x,R(x),t),'Thermal alloy',uv)
 q.finish('01 | Titanium tail shroud',g,merge=True)
 q=Mesh()
 turn(q,0,[(11.298,.529),(11.299,.536),(11.317,.537),(11.32,.529)],'Joint',128,False,True)
 for x,w,m in [(11.328,.019,'Satin alloy'),(11.376,.008,'Burnished'),(11.576,.019,'Inconel'),(11.934,.008,'Hot steel'),(12.042,.029,'Inconel')]:
  r=R(x)
  turn(q,x,[(0,r-.006),(0,r+.001),(.002,r+.002),(w-.002,R(x+w)+.002),(w,R(x+w)+.001),(w,R(x+w)-.005)],m,144,False,True)
 turn(q,0,[(12.06,.478),(12.07,.483),(12.08,.482),(12.087,.479),(12.087,.467),(12.082,.461),(12.068,.459),(11.82,.463),(11.79,.492)],'Burnished',160,False,True)
 turn(q,0,[(11.538,.438),(11.681,.435),(11.92,.451),(12.066,.454),(12.069,.459),(11.552,.465)][::-1],'Soot',120,False,True)
 for i in range(20):
  t=2*pi*(i+.5)/20
  q.tube([pos(x,R(x)+.00025,t) for x in seq(11.381,12.042,16)],.0017,'Oxidized',6)
  for x in [11.338,11.398,11.584,11.916,12.056]:
   for dt in [-.03,.03,.138]:
    a=t+dt;q.rod(pos(x,R(x)+.0004,a),pos(x,R(x)+.0035,a),.0049,'Titanium' if x<11.6 else 'Hot steel',8,.0041)
 q.finish('02 | Heat shield locking bands',g)
 # WP series serrated inner leaves. Alternate liner and backing plates.
 q=Mesh();q2=Mesh()
 N=24
 for i in range(N):
  t=2*pi*i/N
  def petal(u,v,b):
   c=t+v*(pi/N)*(.83+.078*u)
   ro=.401+.027*cos(u*pi)-.002*cos(pi*v)+.015*u
   x=11.58+.522*u+.003*(i%3)-.013*(abs(v)**3)*u**8
   return pos(x,ro+(.019 if b==1 else 0),c)
  def tex(u,v,b):
   return ((i%6+.07+.86*u)/6,((i//6)+.50-.43*v)/4)
  pairgrid(q,seq(0,1,18),seq(-1,1,9),petal,'Petal plates','Petal plates','Burnished',tex)
  def backing(u,v):
   return pos(11.60+.477*u,.428+.029*cos(u*pi)+.010*u,t+pi/N+.065*v)
  q2.grid(seq(0,1,18),seq(-1,1,6),backing,'Hot steel',flip=True)
  for v in [-.83,.83]:
   q2.tube([petal(u,v,-1) for u in seq(.105,.963,14)],.0023,'Oxidized',6)
  for u in (.3,.8):
   for v in (-.69,.69):
    p=petal(u,v,-1)
    q2.rod(p-vec(t)*.002,p+vec(t)*.001,.0045,'Burnished',8)
  q2.rod(petal(.48,0,1),pos(11.972,.447,t),.009,'Bronze',12,.0065)
  a=pos(11.96,.443,t);q2.rod(a-.024*vec(t+pi/2),a+.024*vec(t+pi/2),.009,'Steel',12)
 q.finish('03 | Nozzle • twenty-four paired vanes',g)
 q2.finish('04 | Leaf overlaps & drive links',g)
def tail_chute():
 g='Vertical_Tail'
 q=Mesh()
 # Drag parachute canister, seated into the fin foot
 c=V((10.414,0,2.123))
 q.lathe(c,ex,[(0,.032),(.128,.068),(.266,.095),(.475,.112),(.916,.127),(1.56,.129),(1.592,.125,'Steel'),(1.606,.126,'Off white'),(1.65,.123),(1.678,.111),(1.697,.086),(1.714,.056),(1.726,.012)],'Porcelain',64)
 for dx,r,ma in [(.73,.124,'Fairing'),(1.095,.128,'Cool grey'),(1.595,.128,'Titanium'),(1.628,.126,'Off white')]:
  q.ring(c+ex*dx,ex,r,.0026,ma,48)
 q.finish('04 | Drag parachute canister',g).location.z+=.107
 q=Mesh()
 # Mount the upper release clevis to a contoured seat on the chute case.
 q.box((11.849,0,2.225),(.219,.068,.027),'Fairing')
 q.box((11.849,0,2.239),(.212,.058,.014),'Off white')
 q.box((11.836,0,2.253),(.19,.048,.023),'Off white')
 q.rod((11.926,-.032,2.25),(11.926,.032,2.25),.012,'Titanium',18)
 for s in SIDES:
  q.bolt((11.926,.032*s,2.25),ey*s,.006,'Machined',True)
  q.box((12.087,s*.044,1.993),(.041,.027,.033),'Cool grey')
  q.bolt((12.086,s*.058,1.992),ey*s,.008,'Machined')
  q.rod((11.829,s*.091,2.173),(11.829,s*.117,2.176),.012,'Fairing',12)
 q.box((11.957,0,2.26),(.056,.047,.021),'Machined')
 q.box((12.02,0,2.003),(.214,.085,.056),'Titanium')
 q.box((12.038,0,1.978),(.138,.067,.031),'Off white')
 for s in SIDES:
  q.rod((11.58,s*.114,2.119),(11.58,s*.132,2.119),.018,'Graphite',20)
  q.bolt((11.58,s*.1318,2.119),ey*s,.009,'Brass')
  q.box((11.911,s*.105,2.193),(.108,.021,.016),'Off white')
  q.rod((12.093,s*.052,1.99),(12.244,s*.052,2.003),.009,'Steel',14,.005)
  q.rod((12.237,s*.051,2.003),(12.293,s*.051,2.006),.006,'Ivory',12)
  for x in [11.21,11.31,11.408,11.72,11.86,11.968]:q.bolt((x,s*mix(.119,.126,step(x,11.18,11.543)),2.124),s*ey,.0052)
 q.finish('05 | Pack release fittings',g,bevel=.0018).location.z+=.128
 q=Mesh()
 def tray(x,t):
  return (x,.087*sin(t),2.126+.057*cos(t)-.018*step(x,11.39,12.08))
 rr=q.grid(seq(11.12,12.041,18),seq(-pi,pi,26)[:-1],tray,'Satin alloy',wrap=True)
 q.face(rr[-1],'Fairing',False,True)
 q.finish('05B | Chute saddle',g)
 q=Mesh()
 # lower tail fillet closes between keel and tailpipe
 q.grid(seq(10.958,11.678,19),seq(-1.23,1.23,20),lambda x,v:(x,.079*sin(v),1.062+.102*step(x,11.0,11.7)-.038*cos(v)),'Titanium',flip=True)
 q.finish('05 | Lower boat-tail fillet','Exhaust')
 # antenna bullet at fin tip, small rear-facing white lens
 q=Mesh();a=V((12.08,0,3.902))
 q.lathe(a,ex,[(0,.012),(.13,.036),(.25,.046),(.6,.051),(.713,.05,'Titanium'),(.734,.047,'Graphite'),(.78,.044,'Off white'),(.842,.033),(.871,.013)],'Porcelain',36)
 q.rod(a+ex*.857,a+ex*.949,.009,'Steel',14,.0034)
 for i in range(3):
  p=V((12.4+.056*i,0,3.937-.006*i))
  q.rod(p,p+ez*(.082-.015*i),.0071,'Red oxide',12,.0053)
  q.rod(p-ez*.007,p+ez*.009,.011,'Titanium',12)
 for s in SIDES:
  p=a+ex*.721+ey*.039*s
  q.rod(p,p+ey*.012*s,.032,'Graphite',20)
  q.sphere(p+ey*.014*s,(.023,.006,.019),'Nav clear',16,8)
 q.finish('Fin cap • rear lamp & aerials','Antennas')
def build():
 burnercan();nozzle();tail_chute()
