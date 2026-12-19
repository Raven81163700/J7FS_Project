from toolkit import *
HULL='Fuselage • enamel'
N0=.526; N1=2.01; NLIM=pi-.328
M0=5.395; M1=6.635; MT=1.778; MB=2.845
def hull():
 q=Mesh()
 um=[*seq(0,1,22)]
 # A single continuous shell around the cockpit, both wheel wells and wing carry-through.
 xs=partition(0,BODYEND,.053,[.02,.15,.26,.42,.65,.84,1.03,1.26,1.437,1.561,1.591,1.63,1.68,1.73,1.8,COCK0,COCK1,3.68,3.716,*seq(COCK1,4.79,46),N0,N1,M0,M1,10.983,11.248,11.285])
 def angle(x,i):
  a=canopy_w(x) if COCK0<=x<=COCK1 else mix(.644,.045,step(x,.08,COCK0)) if x<COCK0 else deck_angle(x)
  return [*seq(0,a,22),*seq(a,THROAT,35)[1:],*seq(THROAT,MT,4)[1:],*seq(MT,2.37,21)[1:],*seq(2.37,NLIM,17)[1:],MB,*seq(MB,pi,12)[1:]][i]
 for s in SIDES:
  rows=[]
  for x in xs:
   tt=[angle(x,j) for j in range(113)]
   rows.append([q.vert(deck(x,s*t/deck_angle(x)) if COCK1<=x<4.79 and i<=22 else body(x,s*t),fuse_uv(x,s*t)) for i,t in enumerate(tt)])
  for i in range(len(rows)-1):
   x=(xs[i]+xs[i+1])/2
   for j in range(len(rows[i])-1):
    if (COCK0<x<COCK1 and j<22) or (N0<x<N1 and j>=99) or (M0<x<M1 and 61<=j<100):continue
    q.face([rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]],HULL,True,s<0)
 q.finish('01 | Pressure shell • framed openings','Fuselage',merge=True)
 # Recessed wheel bay lips.
 for s in SIDES:
  q=Mesh()
  for a,b,c,d in [(M0,M1,MT,MB),(N0,N1,NLIM,pi)]:
   nose=(a==N0)
   r=seq(c,d,32 if not nose else 14)
   for xx in (a,b):
    q.grid(r,[0,1],lambda t,l:body(xx,s*t,-l*.036),'Duck egg',flip=(s<0)==(xx==a))
   for tt in ([c,d] if not nose else [c]):
    q.grid(seq(a,b,32),[0,1],lambda x,l:body(x,s*tt,-l*.036),'Duck egg',flip=(s<0)==(tt!=c))
   if not nose:
    def deep(x,t):
     X,Y,Z=body(x,t*s)
     return X,s*min(.222,abs(Y)*.53),1.348+(Z-1.348)*.88
    q.grid(seq(a,b,12),r,deep,'Well',flip=s<0)
    for xx in (a,b):q.grid(r,[0,1],lambda t,l:lerp3(body(xx,s*t,-.032),deep(xx,t),l),'Belly primer',flip=(xx==a)==(s<0))
    for tt in (c,d):q.grid(seq(a,b,24),[0,1],lambda x,l:lerp3(body(x,s*tt,-.032),deep(x,tt),l),'Belly primer',flip=(tt==d)==(s<0))
  q.finish('02 | Flanged wheel apertures'+side_name(s),'Fuselage')
 # Tapered wheel box forward of the cockpit
 q=Mesh()
 for s in SIDES:
  q.grid(seq(N0,N1,34),[0,1],lambda x,d:lerp3(body(x,s*NLIM,-.031),(body(x,s*NLIM,-.031)[0],s*.164,1.454),d),'Belly primer',flip=(s>0))
 for x in [N0,N1]:
  q.grid(seq(-1,1,32),[0,1],lambda a,d:lerp3(body(x,pi+a*(pi-NLIM),-.031),(body(x,s*NLIM,-.031)[0],-a*.164,1.454),d),'Cool grey',flip=x==N0)
 q.box(((N0+N1)/2-.105,0,1.464),(N1-N0+.23,.353,.026),'Well')
 q.finish('03 | Forward gear well','Landing_Gear')
def forebody():
 q=Mesh()
 q.grid(arc(.0,1,57),seq(-pi,pi,144),lambda d,t:radome(d,t),'Radome laminate',lambda d,t:(.005+.99*d,.5-t/(2*pi)*.99))
 q.finish('01 | Offset dielectric ogive','Nose',merge=True)
 q=Mesh()
 q.grid([.995,.998,1.0],seq(-pi,pi,144),lambda d,t:radome(d,t,.0018),'Joint')
 q.grid([.979,.982],seq(-pi,pi,144),lambda d,t:radome(d,t,.0009),'Olive')
 q.grid(seq(0,.011,2),seq(-THROAT,THROAT,122),lambda x,t:body(x,t,.0012),'Titanium')
 q.finish('02 | Radome seat & bonding strip','Nose')
 # Segmented flight-test boom
 q=Mesh();tip=V(radome(0,0));tip.z=1.889
 axis=V((-1,0,.047)).normalized()
 q.lathe(tip-axis*.008,axis,[(0,.018),(.016,.019),(.045,.019,'Titanium'),(.048,.017,'Scarlet'),(.056,.014,'Scarlet'),(.102,.014,'Ivory'),(.128,.014,'Scarlet'),(.408,.0113,'Scarlet'),(.43,.011,'Ivory'),(.474,.0104,'Bright alloy'),(.49,.0092,'Machined'),(.696,.006,'Steel'),(.715,.006,'Bright alloy'),(.748,.0048,'Titanium'),(.766,.003)],'Machined',32)
 q.rod(tip+axis*.7581,tip+axis*.7587,.002,'Depth')
 for t in [.023,.077,.139,.478,.666]:q.ring(tip+axis*t,axis,.019 if t<.03 else .014 if t<.4 else .009 if t<.5 else .006,.0008,'Steel',24,6)
 q.finish('03 | Air data probe • red and natural bands','Nose')
def inlet():
 # D-section bifurcation around the taper of the forward wheel bay.
 # The two half ducts share the splitter edges. A rolled metal nose covers the joint.
 def rim(s,t):
  if t<=1:
   a=mix(pi,JUNC,t);return V(radome(1,s*a))
  x,y,z=cowling(mix(THROAT,pi,t-1));return V((x,s*y,z))
 def arch(s,t):
  # Local inward vector around the intake edge
  v=rim(s,t)
  w=V((0,v.y,.96*(v.z-1.323))).normalized()
  return V((0,-v.y*.60,1)).normalized().lerp(w,step(t,.89,1.12)).normalized()
 def lip(s,t,a):
  r=.012+.0016*step(t,.92,1.08)
  p=rim(s,t)-arch(s,t)*r*(1-cos(a))-ex*r*sin(a)
  p.y+=s*.009*(1-step(t,0,.24)+step(t,1.82,2))*(1-cos(a))*.5
  return p
 def path(s,t,d):
  p=lip(s,t,pi)
  u=step(d,.024,.425)
  v=step(d,.45,1.46)
  zhi=1.773+.045*v
  zlo=1.179+.027*v
  b=(t*.5)**1.51*pi
  f=(1-cos(b))*.5
  y=mix(.193,.302,f)-v*.034*f+(.131+.108*v)*sin(b)
  z=mix(zhi,zlo,f)
  return V(lerp3(p+ex*d,(d,s*y,z),u))
 tt=seq(0,1,42)+seq(1,2,79)[1:]
 dd=partition(.0,1.488,.026,[.022,.072,.12,.235,.324,.425,.61,.876,1.229,1.387])
 def sidewall(s,t,d):
  a=path(s,0,d);b=path(s,2,d)
  p=a.lerp(b,t)
  p.y-=s*sin(pi*t)*(.009*step(d,.29,1))
  return p
 for s in SIDES:
  q=Mesh()
  q.grid(seq(0,pi,12),tt,lambda a,t:lip(s,t,a),'Satin alloy',flip=s>0)
  q.grid(dd,tt,lambda d,t:path(s,t,d),lambda d,t:'Duct' if d<.61 else 'Cool grey' if d<.876 else 'Steel' if d<1.229 else 'Graphite',flip=s>0)
  q.grid(dd,seq(0,1,21),lambda d,t:sidewall(s,t,d),lambda d,t:'Cool grey' if d<.61 else 'Steel' if d<1.229 else 'Graphite',flip=s<0)
  # Curved light stop beyond direct line of sight.
  edge=[q.vert(path(s,t,dd[-1])) for t in tt]+[q.vert(sidewall(s,b,dd[-1])) for b in seq(1,0,21)[1:-1]]
  core=q.vert((dd[-1]+.042,s*.367,1.516))
  for a,b in zip(edge,edge[1:]+edge[:1]):q.face([a,b,core],'Depth',True,s<0)
  q.finish('01 | S-curved trunk'+side_name(s),'Air_Intake',merge=True)
  q=Mesh()
  q.grid([0,.004,.012,.027,.036],seq(THROAT,pi,74),lambda x,t:body(x,s*t,.0014),lambda x,t:'Satin alloy' if x<.005 else 'Red',flip=s<0)
  q.finish('02 | Red intake piping'+side_name(s),'Air_Intake')
  q=Mesh()
  for d in [.12,.324,.61,.876,1.229]:
   q.tube([path(s,t,d) for t in tt],.00175,'Cool grey' if d<.6 else 'Steel',7)
  q.finish('03 | Duct seams'+side_name(s),'Air_Intake')
 # Roll the centre strut into the ceiling and floor of the duct
 q=Mesh()
 def cap(t,a):
  p=sidewall(1,t,0);p.y=0
  p+=V((-.017*sin(a),.009*cos(a),.006*sin(a)))
  return p
 row=q.grid(seq(0,1,40),seq(0,pi,18),cap,'Satin alloy',flip=False)
 q.face(row[0],'Titanium',False);q.face(row[-1],'Titanium',False,True)
 for tip in [0,2]:
  q.grid(seq(.0001,pi,12),[-1,1],lambda a,s:lip(s,tip,a),'Satin alloy',flip=tip==0)
  p=sidewall(1,tip/2,0);p.y=0
  q.sphere(p+V((-.004,0,.004 if tip==0 else -.004)),(.015,.013,.010),'Satin alloy',24,12)
 q.finish('04 | Central splitter • rolled nose','Air_Intake',merge=True)
def deck_angle(x):
 return mix(.545,.59,step(x,COCK1,4.79))
def deck(x,v):
 # One continuous skin from the rear hood bow back to the dorsal fairing.
 t=clamp((x-COCK1)/1.018)
 p=V(body(x,v*deck_angle(x)))
 a=V(hood(COCK1,v))
 z0=body(COCK1,abs(v)*.545)[2]
 # Blend out the vertical edge of the bow towards the tangent of the skin.
 shoulder=1-step(abs(v),.763,1)*step(t,0,.46)
 p.y=mix(p.y,a.y,shoulder*(1-step(t)))
 p.z+=max(0,a.z-z0)*(1-t)**2*(1-.38*t)*shoulder
 return p
def backdeck():
 q=Mesh()
 def d(x,v,o=0):
  a=deck(x,v)
  n=(deck(x+.0002,v)-deck(x-.0002,v)).cross(deck(x,v+.0004)-deck(x,v-.0004)).normalized()
  return a+o*n,n
 for s in SIDES:
  for x in [3.815,3.884,3.962,4.041,4.123,4.201,4.282]:
   t=clamp((x-COCK1)/1.018)
   p,n=d(x,s*(.949-.27*t),.0008)
   q.rod(p-n*.001,p+n*.0018,.0042,'Red oxide',12,.0039)
   q.rod(p+n*.0018,p+n*.002,.0018,'Titanium',8)
 # Footprint of the VHF blade, conforming to both curvatures of the deck.
 def foot(u,v,k=0):
  x=4.355+u*.123
  p,n=d(x,v*.095)
  return p+n*k
 def ringxy(t):
  return pow_s(cos(t),.74),pow_s(sin(t),.74)
 def pad(t,r,h):
  a,b=ringxy(t);return foot(a*r,b*r,h)
 aa=seq(0,2*pi,60)[:-1]
 for z1,z2,r1,r2,ma in [(-.004,.0025,1.,1.,'Joint'),(.0025,.004,1.,.987,'Seal'),(.004,.009,.987,.958,'Fairing'),(.009,.012,.958,.914,'Porcelain'),(.012,.0127,.914,.65,'Porcelain'),(.0127,.013,.65,.36,'Porcelain'),(.013,.0131,.36,.089,'Porcelain')]:
  ring=q.grid(aa,[0,1],lambda t,k:pad(t,mix(r1,r2,k),mix(z1,z2,k)),ma)
  q.face((ring[-1][0],ring[0][0],ring[0][1],ring[-1][1]),ma,True)
 q.face([row[-1] for row in ring],'Porcelain',True)
 for t in seq(0,2*pi,10)[:-1]:
  a,b=ringxy(t)
  p,n=d(4.355+.123*a*.806,b*.095*.799,.0122)
  q.rod(p-n*.0013,p+n*.0015,.0041,'Titanium',12,.0037)
  q.beam(p+n*.0015-ex*.0026,p+n*.0015+ex*.0026,.0013,.0004,'Joint',ey)
 q.finish('04 | Turtledeck fasteners and aerial shoe','Fuselage')
def fins():
 q=Mesh()
 # Matching cut lines, a recessed hinge and a closed box for the swept
 # dorsal fillet. Upper and lower hinge lips use the same station loops.
 z0,z1=2.382,3.822
 def xle(z):return fin_bounds(z)[0]
 def xte(z):return fin_bounds(z)[1]
 def hinge(z):
  a,b,h=fin_bounds(z)
  return mix(a,b,clamp((rudder(z)-.005-a)/(b-a),.218,.902))
 def tailplane(q,zz,fn,fb,n=44):
  for s in SIDES:
   def p(z,t):return fin(mix(fn(z),fb(z),t),z,s)
   def uv(z,t):return fin_uv(mix(fn(z),fb(z),t),z,s)
   q.grid(zz,arc(0,1,n),p,'Fin port' if s<0 else 'Fin starboard',uv,flip=s<0)
 def close_x(q,zz,X,m,rev):
  q.grid(zz,[-1,1],lambda z,v:fin(X(z),z,v),m,flip=rev,smooth=False)
 def close_z(q,z,xa,xb,m,rev,n=44):
  q.grid(arc(xa,xb,n),[-1,1],lambda x,v:fin(x,z,v),m,flip=rev,smooth=False)
 l0=partition(2.095,z0,.016,[2.118,2.16,2.342])
 l1=partition(z0,z1,.017,[2.454,2.529,2.637,3.78])
 l2=partition(z1,ZFIN,.006,[3.878,3.926,3.954])
 tailplane(q,l0+l1[1:]+l2[1:],xle,hinge)
 for zz in [l0,l2]:
  tailplane(q,zz,hinge,xte,16)
  close_x(q,zz,xte,'Fairing',True)
 close_x(q,l1,hinge,'Joint',True)
 for z,rev in [(z0,False),(z1,True)]:close_z(q,z,hinge(z),xte(z),'Cool grey',rev,16)
 for z,rev in [(2.095,True),(ZFIN,False)]:
  close_z(q,z,xle(z),hinge(z),'Porcelain',rev)
  close_z(q,z,hinge(z),xte(z),'Porcelain',rev,16)
 q.finish('01 | Swept fin and dorsal fillet','Vertical_Tail',merge=True)
 q=Mesh()
 z0+=.008;z1-=.008
 def xrd(z):return rudder(z)+.007
 zz=seq(z0,z1,68)
 tailplane(q,zz,xrd,xte,24)
 close_x(q,zz,xrd,'Satin alloy',False)
 close_x(q,zz,xte,'Fairing',True)
 for z,rev in [(z0,True),(z1,False)]:close_z(q,z,xrd(z),xte(z),'Fairing',rev,24)
 q.finish('Rudder | fabric seals and aft shell','Control_Surfaces',origin=(rudder(z0),0,z0),merge=True)
 q=Mesh()
 for z in (2.53,3.1,3.69):
  a=(rudder(z-.047),0,z-.047);b=(rudder(z+.047),0,z+.047)
  q.rod(a,b,.031,'Steel',16);q.rod(V(a).lerp(V(b),.27),V(a).lerp(V(b),.73),.034,'Aluminum',16)
 q.finish('02 | Rudder gudgeons','Vertical_Tail')
 # gently rounded ventral keel, with dark dielectric leading cap
 q=Mesh()
 rows=[(8.46,1.063,1.025,.014),(8.51,1.085,.897,.034),(8.63,1.091,.77,.049),(8.83,1.103,.678,.066),(9.13,1.11,.635,.067),(9.47,1.116,.63,.062),(9.84,1.135,.662,.054),(10.33,1.15,.746,.042),(10.98,1.173,.883,.03),(11.37,1.19,.978,.015)]
 def kp(x,t):
  z0,z1,r=curve(x,rows)
  z0=min(z0,1.092)
  return x,r*pow_s(sin(t),.68),mix(z1,z0,.5+.5*pow_s(cos(t),.42))
 def station(x,t):
  return x+(.117-.102*pow_s(cos(t),.42))*(1-step(abs(x-9.469),0,.928))
 rowsv=q.grid(partition(8.46,11.37,.029,[9.469,10.98]),seq(-pi,pi,64),lambda x,t:kp(station(x,t),t),lambda x,t:'Green' if x<9.469 else 'Porcelain' if x<10.98 else 'Titanium')
 q.face(rowsv[0][:-1],'Green',False)
 q.face(rowsv[-1][:-1],'Titanium',False,True)
 q.finish('03 | Ventral keel • green dielectric cap','Vertical_Tail',merge=True)
def wingpair():
 for s in SIDES:
  g='Left_Wing' if s<0 else 'Right_Wing'
  tag=side_name(s)
  y0=.71;y1=1.971;y2=3.225
  def piece(aa,xa,xb,name,ctrl=False,edges=(1,1,1,1),gap=False,org=None):
   q=Mesh();ts=arc(0,1,58 if not ctrl else 29)
   def wx(y,t):return mix(xa(y),xb(y),t)
   def p(y,t,k):return wing(s*y,wx(y,t),k)
   def uv(y,t,k):return wing_uv(y,wx(y,t),k)
   m='Wings • lacquer'
   if gap:
    # The inner wing belly is cut away for the doors, gear pivot & drag link.
    def well(y,x):
     return (.515<y<1.131 and 5.37<x<6.684) or (.75<y<1.704 and 6.615<x<7.248)
    # Break the chord at well stations for a clean rectangular cutout.
    def params(y):return [xa(y),max(5.37,mix(xa(y),6.615,.23) if y>1.131 else 5.37),6.615,6.684,7.248,xb(y)]
    for idx,count in enumerate([23,18,2,12,24]):
     def wx(y,t):return mix(params(y)[idx],params(y)[idx+1],t)
     ts=arc(0,1,count) if idx==0 else seq(0,1,count)
     top=q.grid(aa,ts,lambda y,t:p(y,t,1),m,lambda y,t:uv(y,t,1),flip=s>0)
     bot=q.grid(aa,ts,lambda y,t:p(y,t,-1),m,lambda y,t:uv(y,t,-1),flip=s<0,skip=lambda y,t:well(y,wx(y,t)))
     if idx==4:bridge(q,[r[-1] for r in top],[r[-1] for r in bot],'Joint' if ctrl or edges[3] else 'Off white',s>0)
    # local well roof lining
    for a,b,c,d in [(.515,1.131,5.37,6.684),(1.131,1.704,6.615,7.248),(.75,1.131,6.684,7.248)]:
     q.grid(seq(a,b,20),seq(c,d,24),lambda y,x:wing(y*s,x,1,-.013),'Well',flip=s<0)
   else:
    pairgrid(q,aa,ts,p,m,m,'Off white' if not ctrl else 'Satin alloy',uv,s>0,edges=edges)
   q.finish(name+tag,'Control_Surfaces' if ctrl else g,merge=True,origin=org)
  le=lambda a:wing_bounds(a)[0];te=lambda a:wing_bounds(a)[1]
  hf=lambda y:wing_hinge(y,False);ha=lambda y:wing_hinge(y,True)
  piece(partition(ROOT,y1,.034,[.515,.615,.75,1.131,1.265,1.704,1.80]),le,lambda y:hf(y)-.004,'01 | Delta • root and carry through',edges=(0,0,0,1),gap=True)
  piece(seq(y1,y2,50),le,lambda y:ha(y)-.004,'02 | Outer wing • fixed leading edge',edges=(0,0,0,1))
  piece(partition(y2,WEND,.019,[3.46,3.50,3.515,3.54,3.55,3.563]),le,te,'03 | Clipped wingtip',edges=(1,1,0,1))
  piece(seq(ROOT,y0,12),lambda y:hf(y)-.004,te,'04 | Trailing root fillet')
  for a,b,f,label in [(y0+.005,y1-.006,hf,'Landing flap'),(y1+.006,y2-.005,ha,'Aileron')]:
   piece(seq(a,b,42),lambda y:f(y)+.006,te,label,True,org=wing(s*a,f(a),1))
  # tapering upper-surface boundary-layer fence
  q=Mesh()
  y=1.974;xa=le(y)+.004;xb=8.38
  def fence(x,v):
   X,Y,Z=wing(s*y,x,1)
   u=clamp((x-xa)/(xb-xa))
   return X,Y,Z+v*(.088-.019*u)*(.23+.77*step(u,0,.029))*(1-.64*step(u,.934,1))
  pairgrid(q,partition(xa,xb,.019,[xa+.004,xa+.013,xa+.025]),[0,1],lambda x,v,b:V(fence(x,v))+ey*b*.0026,'Off white','Porcelain','Fairing',flip=True)
  q.finish('05 | Wing fence'+tag,g)
  q=Mesh()
  # all-moving stabilator
  def end_y(t):
   return curve(t,[(0,.618),(.19,.605),(.42,.579),(.607,.556),(.712,.536),(.94,.503),(1,.497)])[0]
  def stpoint(u,t,k):
   y=mix(end_y(t),STEND,u)
   a,b=stab_bounds(y)
   return stab(s*y,mix(a,b,t),k)
  def stuv(u,t,k):
   x,y,z=stpoint(u,t,k);return stab_uv(y,x,k)
  pairgrid(q,partition(0,1,.020,[.011,.948,.979,.994]),arc(0,1,64),stpoint,'Stabilators','Stabilators','Satin alloy',stuv,s>0,edges=(1,1,0,1))
  q.finish('Stabilator'+tag,'Horizontal_Tail',merge=True,origin=(11.14,s*.57,1.575))
  q=Mesh()
  def seat(t,k):
   p=V(stpoint(0,t,k))
   p.y-=s*.009
   return p
  def ferrule(t,v,k):
   p=seat(t,k);r=seat(t,0)
   h=(p.z-r.z)*(.77+.41*v)
   return (p.x,p.y-s*(.001+v*.039),r.z+h)
  pairgrid(q,seq(.008,.962,68),seq(0,1,5),ferrule,'Off white','Off white','Joint',flip=s>0)
  q.tube([seat(t,1) for t in seq(.018,.955,36)],.0023,'Steel',7)
  q.finish('Root fillet and perimeter seal'+tag,'Horizontal_Tail')
  q=Mesh()
  q.rod((11.14,s*.504,1.575),(11.14,s*.630,1.573),.051,'Titanium',28,bevel=.009)
  q.finish('Trunnion'+tag,'Horizontal_Tail')
def initial():
 hull();forebody();inlet();backdeck();fins();wingpair()
