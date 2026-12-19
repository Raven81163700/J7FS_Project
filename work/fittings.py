from toolkit import *
G='Surface_Details'
def B(x,t,o=0):return V(body(x,t,o))
def normal(x,t):
 return (B(x+.001,t)-B(x-.001,t)).cross(B(x,t+.001)-B(x,t-.001)).normalized()
def patch(q,func,edge,ma,flip=False,rows=4):
 # parametric fan over small projected patches
 A=[func(u,v) for u,v in edge]
 centre=tuple(sum(p[k] for p in edge)/len(edge) for k in [0,1])
 C=q.vert(func(*centre));loops=[]
 for f in seq(0,1,rows)[1:]:
  loops.append([q.vert(func(mix(centre[0],u,f),mix(centre[1],v,f))) for u,v in edge])
 for i,v in enumerate(loops[0]):q.face((C,loops[0][i-1],v),ma,True,flip)
 for a,b in zip(loops,loops[1:]):
  for i in range(len(a)):q.face([a[i-1],b[i-1],b[i],a[i]],ma,True,flip)
def rr(x,y,w,h,n=48,p=.56,rot=0):
 return [(x+(.5*w*pow_s(cos(a),p))*cos(rot)-(.5*h*pow_s(sin(a),p))*sin(rot), y+.5*h*pow_s(sin(a),p)*cos(rot)+.5*w*pow_s(cos(a),p)*sin(rot)) for a in seq(0,2*pi,n)[:-1]]
def do_fuselage_patch(q,x,t,l,w,ma,offset=.002,shape=.49):
 r=sect(x)[1]
 patch(q,lambda a,b:B(a,b,offset),rr(x,t,l,w/r,52,shape),ma)
def rivet(q,p,n,r=.0045,m='Titanium'):
 q.rod(p-.0008*n,p+.0014*n,r,m,10,.86*r)
 q.rod(p+.0014*n,p+.0016*n,r*.316,'Steel',6)
def access(q,x,t,l,w,shape=.48,ma='Off white',studs=8,rot=0):
 r=sect(x)[1];a=rr(x,t,l,w/r,48,shape,rot)
 patch(q,lambda u,v:B(u,v,.0021),a,ma if ma else 'Fairing')
 q.tube([B(u,v,.0021) for u,v in a],.0017,'Steel',6,True)
 if studs:
  for u,v in rr(x,t,l-.023,(w-.022)/r,studs,shape,rot):
   rivet(q,B(u,v,.002),normal(u,v))
def intake_panels(s):
 tag=side_name(s)
 q=Mesh()
 # auxiliary intake cheek immediately aft of the number
 x=3.097;t=s*theta(x,1.493)
 def cheek(u,v,h=0):
  return B(u,v,h)
 r=sect(x)[1]
 def lip(a,b):
  k=(.334-.114*b)*.5
  ax=pow_s(cos(a),.625);az=pow_s(sin(a),.583)
  return (x+k*ax-s*.038*az,t+az*(.371-.075*b)*.5/r)
 for b,rad,m in [(0,.004,'Joint'),(.085,.004,'Red oxide'),(.73,.003,'Steel'),(.95,.004,'Black')]:
  q.tube([cheek(*lip(a,b),.003+.008*sin(pi*b)) for a in seq(0,2*pi,56)[:-1]],rad,m,7,True)
 def edge(j,a):
  return cheek(*lip(a,j),.0035+.013*sin(pi*j))
 q.grid(seq(0,1,9),seq(0,2*pi,64)[:-1],edge,lambda j,a:'Red oxide' if j<.36 else 'Red' if j<.72 else 'Joint',wrap=True,flip=True)
 patch(q,lambda a,b:cheek(a,b,.0028),[lip(a,.98) for a in seq(0,2*pi,56)[:-1]],'Graphite',False,8)
 for k in SIDES:
  def flap(a,b):
   z=1.494+b*.209
   xx=x+k*a*.077+b*.042
   return V(body_side(xx,z,s,.005+.014*(1-a)))
  q.grid(seq(.12,1,8),seq(-.5,.5,12),flap,'Cool grey' if k>0 else 'Satin alloy',flip=(s>0)==(k>0))
 for a in seq(0,2*pi,13)[:-1]:
  u,v=lip(a,.258);rivet(q,B(u,v,.0144),normal(u,v),.0055,'Red oxide')
 q.finish('01 | Auxiliary inlet & flapper leaves'+tag,G)
 # Slim lower blister visible below intake
 q=Mesh()
 def fairing(x,a):
  width=.099*(.53+.47*step(x,3.105,3.356))*(1-.57*step(x,4.325,4.765))
  k=step(x,3.009,3.41)*(1-step(x,4.139,4.793))
  t=(2.302+width*sin(a)/.643+.006*(x-3.104))*s
  return body(x,t,(.106*k+.0023)*cos(a)-.001)
 q.grid(partition(3.013,4.795,.032),seq(-pi/2,pi/2,28),fairing,'Fairing',flip=s<0)
 for a in [-pi/2,pi/2]:
  q.tube([V(fairing(x,a))+normal(x,2.29*s)*.0015 for x in seq(3.054,4.74,39)],.0019,'Titanium',7)
 for x in (3.376,3.99,4.479):
  q.tube([fairing(x,a) for a in seq(-1.55,1.55,24)],.0016,'Titanium',6)
  for a in [-1.19,1.19]:rivet(q,V(fairing(x,a)),normal(x,2.302*s))
 x=4.864;t=2.266*s
 do_fuselage_patch(q,x,t,.207,.133,'Joint',.0025,.253)
 do_fuselage_patch(q,x,t,.178,.118,'Depth',.004,.244)
 for u in seq(x-.074,x+.074,6):
  q.tube([B(u,t+a,.005) for a in seq(-.081,.081,6)],.0021,'Steel',6)
 q.finish('02 | Lower fillet and spill grille'+tag,G)
def scoop(q,x,t,L,w,h,m='Porcelain'):
 # Half-round cooling intakes tangent to the aluminium skin.
 def path(u,v):
  a=x+L*(u+.052*sin(v)**2*(1-u))
  b=t+(w/sect(a)[1])*.5*sin(v)*(1-.81*step(u,.26,1))
  bulge=(1-step(u,.02,.995))**1.14
  return B(a,b,.0011+h*bulge*max(0,cos(v))**.827)
 xs=seq(0,1,28);vs=seq(-pi/2,pi/2,26)
 q.grid(xs,vs,path,m)
 q.grid(seq(0,1,5),vs,lambda k,v:lerp3(path(0,v),B(x+.017,t+sin(v)*w*.42/sect(x)[1],.0021),k),'Graphite',flip=True)
 q.tube([path(0,v) for v in vs],.0037,'Titanium',8)
 for k in (-pi/2,pi/2):q.tube([path(u,k) for u in xs],.0016,'Titanium',6)
 for a in [-.88,.88]:
  for u in [.114,.63]:rivet(q,path(u,a),normal(x,t),.0038,'Fairing')
def sensors():
 for s in SIDES:
  tag=side_name(s)
  q=Mesh()
  # port and starboard skin cooling ports on the upper nose, black mouths
  scoop(q,1.143,s*1.065,.352,.074,.042,'Fairing')
  x=.341;t=1.306*s;n=normal(x,t);o=B(x,t,.003)
  q.rod(o-n*.003,o+n*.006,.023,'Titanium',20)
  q.rod(o+n*.005,o+n*.017,.009,'Steel',16)
  q.rod(o+n*.016,o+n*.023,.006,'Machined',10)
  q.beam(o+n*.017-ex*.035,o+n*.017+ex*.094,.008,.006,'Titanium',ez)
  q.beam(o+n*.014-ex*.002-ez*.042,o+n*.014+ez*.041,.005,.012,'Steel',ex)
  for z in [-.036,.036]:
   q.rod(o+n*.016+ez*z,o+n*.022+ez*z,.0031,'Aluminum',8)
  q.finish('01 | Static heads & nose ducts'+tag,'Antennas')
  q=Mesh()
  for x,t,L,w,h in [(9.676,.922,.493,.072,.042),(10.534,1.166,.475,.108,.045),(10.211,1.978,.489,.079,.033)]:
   scoop(q,x,t*s,L,w,h)
  x=9.023;t=s*1.32
  do_fuselage_patch(q,x,t,.084,.084,'Joint',.002,1)
  n=normal(x,t);p=B(x,t,.004)
  q.ring(p,n,.031,.0048,'Satin alloy',24,7);q.rod(p,p+n*.0027,.024,'Graphite',20)
  for i in range(3):
   u=8.291+i*.125
   do_fuselage_patch(q,u,2.46*s,.063,.033,'Graphite',.0014,.85)
   q.tube([B(x,2.46*s,.0015) for x in seq(u-.028,u+.028,6)],.002,'Depth',6)
   q.tube([B(x,2.43*s,.0013) for x in seq(u-.035,u+.036,4)],.002,'Satin alloy',6)
  q.finish('03 | Engine bay air scoops'+tag,'Engine')
  q=Mesh()
  # pressings on fin and filleted tailplane pivots
  for x,z,w,h,d in [(10.802,3.046,.26,.055,.022)]:
   # leave serial field clear
   x+=.63;z+=.238
   def pt(u,v):
    xx=x+u*w;zz=z+v*h*.5
    return V(fin(xx,zz,s,.001))+ey*s*d*pow(max(.0,sin(u*pi)),.56)*max(0,cos(v*pi/2))**.48
   q.grid(seq(0,1,21),seq(-1,1,10),pt,'Fairing',flip=s>0)
  # Recessed turn fasteners on the lower fin maintenance cover.
  for x in [9.603,9.793]:
   p=V(fin(x,2.505,s,.0009))
   q.rod(p-ey*.0016*s,p+ey*.001*s,.0048,'Titanium',14,.0045)
   q.rod(p+ey*.001*s,p+ey*.0013*s,.0021,'Steel',8)
  q.finish('06 | Root pressings'+tag,'Vertical_Tail')
 # Belly aerials in front of the gear doors
 q=Mesh()
 for j,x in enumerate((.361,.473)):
  p=B(x,pi,.001)
  q.rod(p+ez*.002,p-ez*.062,.013,'Steel',16,.011)
  q.rod(p-ez*.062,p-ez*.087,.009,'Bakelite',12,.008)
  q.rod(p,p-ez*.009,.022,'Fairing',18)
 q.finish('02 | Forward underbody probes','Antennas')
def gear_trim():
 # Fixed lips and ribbed inserts around the open wells
 from airframe import M0,M1,MT,MB,N0,N1,NLIM
 for s in SIDES:
  q=Mesh()
  for x in [M0,M1]:q.tube([B(x,t*s,.0006) for t in seq(MT,MB,29)],.0065,'Fairing',8)
  q.tube([B(x,MB*s,.0008) for x in seq(M0,M1,26)],.005,'Off white',8)
  for x in seq(M0+.031,M1-.032,19):
   rivet(q,B(x,(MB+.022)*s,.001),normal(x,(MB+.022)*s),.0046,'Titanium')
  q.tube([B(x,NLIM*s,.002) for x in seq(N0,N1,26)],.0041,'Off white',7)
  for x in seq(N0+.041,N1-.051,16):rivet(q,B(x,(NLIM-.024)*s,.0015),normal(x,NLIM*s),.0038)
  q.finish('03 | Gear aperture fastener strips'+side_name(s),G)
def brakes():
 for s in SIDES:
  q=Mesh()
  # Fairing seams and hinge blocks for the two forward speed brakes
  def point(u,v,h=.0035):
   x=4.164+.98*u+.17*v
   t=(2.531+.412*v-.063*u)*s
   return B(x,t,h+.009*sin(pi*u)*sin(pi*v))
  q.grid(seq(0,1,23),seq(0,1,13),point,'Off white',flip=s<0)
  for i in [0,1]:
   q.tube([point(u,i) for u in seq(0,1,26)],.0031,'Steel',7)
   q.tube([point(i,v) for v in seq(0,1,13)],.0031,'Steel',7)
   for u in seq(.046,.954,11):rivet(q,point(u,.054+i*.89),normal(4.91,2.72*s))
  for v in [.147,.822]:
   q.rod(point(.043,v-.06,.012),point(.043,v+.054,.012),.012,'Titanium',12)
   q.tube([point(u,v,.019-.009*u) for u in seq(.041,.213,8)],.011,'Fairing')
  q.finish('04 | Closed lateral airbrake'+side_name(s),G)
 q=Mesh()
 def pt(x,a):
  t=pi+a*(.423-.099*step(x,8.16,8.45))
  return B(x,t,.0055+.068*step(x,7.303,7.93)*(1-step(x,7.93,8.452))*cos(a*pi*.5))
 q.grid(seq(7.303,8.452,38),seq(-1,1,24),pt,'Off white')
 for k in SIDES:
  q.tube([pt(x,k) for x in seq(7.303,8.452,30)],.003,'Steel',7)
  q.tube([pt(x,k*.67) for x in seq(7.43,8.227,24)],.0054,'Fairing')
  for x in seq(7.344,8.41,11):rivet(q,pt(x,k*.932),normal(x,pi+k*.392))
 for x in [7.303,8.452]:q.tube([pt(x,v) for v in seq(-1,1,26)],.003,'Joint',7)
 q.finish('05 | Aft speed brake, closed',G)
def wing_fittings(s):
 tag=side_name(s); g='Left_Wing' if s<0 else 'Right_Wing'
 q=Mesh()
 # The short blisters follow the flap and aileron hinge stations.
 for y in [.915,1.756,2.146,3.105]:
  a=wing_hinge(y,y>1.98)
  for up in (-1,1):
   scale=1 if up==-1 else .66
   def point(u,v):
    xx=a+mix(-.36,.26,u)*(1 if y<2 else .69)
    yy=y+.033*scale*sin(v)
    h=.0015+.039*scale*sin(pi*u)**.65*max(0,cos(v))**.63
    return wing(s*yy,xx,up,h)
   q.grid(seq(0,1,24),seq(-pi/2,pi/2,12),point,'Fairing',flip=(s*up<0))
   q.tube([point(.59,v) for v in seq(-pi/2,pi/2,14)],.0017,'Titanium',7)
   if up==-1:
    v=V(point(.574,0));q.rod(v-ey*.047,v+ey*.047,.009,'Titanium',12)
    for b in SIDES:q.bolt(v+ey*b*.047,ey*b,.006)
    q.beam(V(point(.61,0)),V(point(.825,0)),.022,.014,'Aluminum',ey)
 # return at the leading edge of the single fence
 y=1.975;a=wing_bounds(y)[0]
 q.prism([(a-.003,s*y-.0025,1.57),(a+.081,s*y-.0025,wing(s*y,a+.081)[2]+.05),(a+.12,s*y-.0025,1.563),(a+.078,s*y-.0025,wing(s*y,a+.078,-1)[2]-.003),(a-.008,s*y-.0025,1.56)],ey*.005,'Off white')
 for x in seq(a+.08,8.231,25):
  for v in (-.012,.012):
   rivet(q,V(wing(y*s+v,x,1,.0009)),ez,.0036,'Titanium')
 q.finish('06 | Hinge fairings and fence foot'+tag,g)
 q=Mesh()
 # Tip navigation lamp, base and static drains
 y=s*3.574
 c=V(wing(y,8.73,0))
 q.sphere(c,(.102,.0065,.0165),'Satin alloy',36,16,(0,.039,0))
 q.sphere(c+ey*s*.005,(.072,.004,.013),'Joint',36,16,(0,.039,0))
 q.sphere(c+ey*s*.006,(.069,.016,.0125),'Nav red' if s<0 else 'Nav green',36,16,(0,.039,0))
 for dx in [-.084,.084]:
  pt=c+ex*dx-ez*dx*.039+ey*s*.0035
  q.rod(pt-ey*s*.005,pt+ey*s*.0015,.0043,'Steel',12)
  q.rod(pt+ey*s*.0015,pt+ey*s*.0019,.0034,'Aluminum',8)
 for y,x,a in [(3.502,9.022,.124),(STEND-.018,stab_bounds(STEND-.018)[1]-.01,.172)]:
  if y<3:
   q.finish('07 | Navigation lens and discharge whiskers'+tag,'Antennas')
   q=Mesh()
  base=V(wing(s*y,x,1,-.0003) if y>3 else stab(s*y,x,1,-.001))
  q.rod(base-ex*.028,base+ex*.043,.0042,'Satin alloy',10,.0036)
  q.rod(base+ex*.039,base+ex*a,.0022,'Steel',8,.0014)
 q.finish('08 | Stabilator static wick'+tag,'Antennas')
 q=Mesh()
 # round underside landing light, flush and unlit
 y=s*.966;x=5.098
 c=V(wing(y,x,-1,.003))
 q.rod(c+ez*.01,c-ez*.006,.077,'Titanium',36)
 q.rod(c-ez*.006,c-ez*.007,.066,'Graphite',36)
 q.rod(c-ez*.007,c-ez*.009,.057,'Light reflector',36)
 q.ring(c-ez*.009,ez,.059,.003,'Machined')
 q.sphere(c-ez*.009,(.056,.056,.009),'Lens')
 for t in seq(0,2*pi,10)[:-1]:
  rivet(q,c+V((.071*cos(t),.071*sin(t),-.006)), -ez,.0032)
 q.finish('08 | Flush landing light'+tag,g)
def service_panels(s):
 q=Mesh();tag=side_name(s)
 # Port and starboard removable covers and flush fuel caps.
 for x,t,l,w,p,ma,n in [
 (1.57,.928,.215,.104,.626,'Porcelain',6),
 (2.186,2.264,.097,.097,1,'Off white',4),
 (3.584,.978,.131,.09,.764,'Fairing',6),
 (4.014,.959,.11,.095,.891,'Porcelain',6),
 (4.549,1.106,.084,.084,1,'Fairing',4),
 (5.302,1.15,.296,.119,.891,'Off white',8),
 (7.554,.928,.192,.123,.512,'Porcelain',8),
 (8.346,1.097,.203,.163,.396,'Fairing',10),
 (8.433,2.072,.103,.103,1,'Fairing',6),
 (9.235,.928,.138,.111,.428,'Porcelain',6),
 (9.862,2.213,.148,.078,.459,'Fairing',6),
 (10.174,1.37,.143,.111,.787,'Off white',8),
 (10.743,.843,.118,.081,.542,'Porcelain',6)]:
  access(q,x,s*t,l,w,p,ma,n)
 # Circular inspection plugs and drains
 for x,t,r in [(1.938,.74,.016),(3.535,1.843,.019),(4.515,2.479,.031),(7.381,2.27,.022),(7.844,1.100,.018),(8.728,1.838,.017),(9.568,2.187,.032),(10.405,.601,.014)]:
  a=B(x,s*t,.0022);n=normal(x,s*t)
  q.rod(a-n*.001,a+n*.001,r,'Joint',19)
  q.rod(a+n*.001,a+n*.002,r*.883,'Off white',19)
  rivet(q,a+n*.002,n,r*.245)
 q.finish('06 | Removable access covers'+tag,G)
 q=Mesh()
 for x in [5.223,6.869,7.866]:
  t=.612*s;p=B(x,t,.004);n=normal(x,t)
  q.rod(p-.006*n,p+.001*n,.062,'Joint',42)
  q.rod(p,p+.002*n,.057,'Off white',42)
  q.ring(p+.002*n,n,.045,.0016,'Titanium',28,6)
  q.beam(p+.003*n-ex*.023,p+.003*n+ex*.023,.009,.002,'Steel',V((0,cos(t),-sin(t))))
 q.finish('07 | Servicing sockets'+tag,G)
def build():
 sensors();gear_trim();brakes()
 for s in SIDES:intake_panels(s);wing_fittings(s);service_panels(s)
