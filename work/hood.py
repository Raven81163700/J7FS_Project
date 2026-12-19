from toolkit import *
G='Canopy'
# Front bow leans forward, back bow aft.
def bow(v):return 2.626-.187*cos(abs(v)*pi*.5)**.9
def rear(v):return 3.545+.191*cos(abs(v)*pi*.5)**.87
def side(v):return 1 if v>0 else -1
def head(v):return 1.566+.26*abs(v)**2
def outward(v):
 return V((0,sin(v*pi*.5),cos(v*pi*.5))).normalized()
def build():
 # Single outward glass sheet with curved shoulders, two separately editable panes.
 q=Mesh()
 def wind(x,v):return mix(head(v),bow(v)-.016,x)
 q.grid(seq(0,1,34),seq(-.983,.983,90),lambda x,v:hood(wind(x,v),v),lambda x,v:'Armour glass' if abs(v)<.366 else 'Canopy glass',lambda x,v:(x,.5-v*.5))
 q.finish('01A | Triplex windscreen',G)
 q=Mesh()
 q.grid(seq(0,1,57),seq(-.987,.987,88),lambda x,v:hood(mix(bow(v)+.068,rear(v)-.050,x),v),'Canopy glass',lambda x,v:(x,.5-v*.5))
 q.finish('02A | Aft-opening blown hood',G,origin=(3.545,0,2.28))
 q=Mesh()
 # Perimeter of the lift panel. Keep the fixed windscreen and rear deck separate.
 for fn,loc,sign in [(bow,.071,1),(rear,-.055,-1)]:
  def edge(v,t,b):
   x=fn(v)+loc+sign*.015*t
   return V(hood(x,v))+outward(v)*(.0038 if b>0 else -.013)
  pairgrid(q,seq(-.987,.987,94),[0,1],edge,'Seal','Tub','Graphite',flip=sign>0)
  q.tube([edge(v,.99,1) for v in seq(-.987,.987,88)],.0021,'Steel',8)
  for v in seq(-.94,.94,16):
   p=edge(v,.55,-1)
   q.bolt(p,-outward(v),.0033,'Titanium')
 for s in SIDES:
  def bottom(x,v,b):
   f=s*(.927+.06*v)
   a=mix(bow(f)+.071,rear(f)-.055,x)
   return V(hood(a,f))+outward(f)*(.003 if b>0 else -.013)
  pairgrid(q,seq(0,1,44),seq(0,1,5),bottom,'Seal','Tub','Graphite',flip=s<0)
  for t in [.06,.936]:
   q.tube([bottom(x,t,1) for x in seq(0,1,45)],.0027,'Seal',8)
  for x in seq(.03,.97,13):
   p=bottom(x,.5,-1);q.bolt(p,-s*ey,.0034,'Steel')
  for x in [.14,.81]:
   p=bottom(x,.74,-1)
   q.box(p-ey*s*.007,(.027,.015,.023),'Titanium')
   q.rod(p+ey*s*.001,p-ey*s*.022,.0046,'Graphite',10)
 q.finish('02C | Moving canopy surround & latches',G)
 # Red cap frames with black rubber beads, lighter interior rail and steel hinge pins.
 for func,label,width in [(bow,'01B | Windshield bow',.118),(rear,'02B | Rear arch',.084)]:
  q=Mesh()
  def frame(v,u,b):
   x=func(v)+u*width
   if func==rear:x=min(COCK1,x)
   return V(hood(x,v))+outward(v)*(.014-(.006*(u*2)**4) if b==1 else -.032)
  pairgrid(q,seq(-1,1,82),seq(-.5,.5,10),frame,'Red','Tub','Red oxide',flip=True)
  q.finish(label,G,merge=True)
  q=Mesh()
  for d in [-.5,.5]:
   pts=[frame(v,d,1) for v in seq(-1,1,72)]
   q.tube(pts,.0065 if func==bow else .005,'Seal' if d<0 else 'Red oxide',10)
   q.tube([frame(v,d,-1) for v in seq(-1,1,72)],.009,'Graphite',10)
  for v in seq(-.94,.94,22):
   for d in (-.351,.351):
    p=frame(v,d,1);n=outward(v)
    q.rod(p-n*.001,p+n*.0019,.0047,'Red oxide',12,.0041)
    q.rod(p+n*.0017,p+n*.0021,.002,'Steel',6)
   q.bolt(frame(v,.28,-1),-outward(v),.006,'Aluminum')
  if func==bow:
   q.tube([V(hood(bow(v)+.063,v))-outward(v)*.010 for v in seq(-.99,.99,86)],.008,'Seal',10)
  else:
   q.tube([V(hood(rear(v)-.043,v))-outward(v)*.008 for v in seq(-.987,.987,72)],.0086,'Seal',10)
  q.finish(label+' • fasteners & glazing beads',G)
 q=Mesh()
 def nose(x,v):return hood(mix(COCK0,head(v)+.012,x),v,.005)
 q.grid(arc(0,1,20),seq(-1,1,60),nose,'Red')
 q.tube([nose(1,v) for v in seq(-1,1,60)],.007,'Seal')
 q.finish('01C | Windscreen boot',G)
 for s in SIDES:
  tag=side_name(s)
  q=Mesh()
  # narrow wedge rails between the two quarter lights and centre pane
  def strake(t,v,b):
   f=mix(.452,.337,t)+v*mix(.082,.041,t)
   X=mix(head(f),bow(f)-.047,t)
   return V(hood(X,s*f))+outward(s*f)*(.007 if b>0 else -.017)
  pairgrid(q,seq(0,1,32),seq(-.5,.5,6),strake,'Red','Tub','Red oxide',flip=s<0)
  for a in (-.5,.5):
   q.tube([strake(t,a,1) for t in seq(0,1,28)],.0046,'Seal',9)
  for t in seq(.11,.95,11):
   p=strake(t,0,1);q.rod(p,p+outward(.4*s)*.0019,.0043,'Red oxide',10)
  q.finish('01D | Armoured pane retainer'+tag,G)
  q=Mesh()
  xs=partition(COCK0,COCK1,.022,[1.6,1.86,2.51,2.62,3.527,3.602,3.642,3.711])
  def pocket(x,l,b):
   # rail bridges the hood sill, gap seal, and fuselage
   p=V(rail(x,s))
   if l>=0:
    p=V(hood(x,s*(1-l*.049*step(x,COCK0,1.91))))
    p.z+=.002+l*.002*(1-step(x,COCK0,1.75))
   else:p=V(body(x,s*(canopy_w(x)-l*.069)))
   p.y+=s*(.011 if b>0 else -.016);return p
  pairgrid(q,xs,seq(-1,1,10),pocket,'Red','Jade','Red oxide',flip=s>0)
  q.finish('03 | Cockpit coaming'+tag,G)
  q=Mesh()
  for d,r,m in [(1,.006,'Seal'),(-.78,.0033,'Red oxide'),(.26,.0025,'Joint')]:
   q.tube([pocket(x,d,1) for x in xs],r,m,8)
  q.tube([pocket(x,.21,-1) for x in xs],.012,'Seal')
  for x in seq(1.694,3.69,38):
   p=pocket(x,-.38,1)
   q.rod(p,p+ey*s*.002,.005,'Red oxide',10)
   q.rod(p+ey*s*.002,p+ey*s*.0025,.0025,'Aluminum',8)
  for x in [2.673,3.284]:
   p=pocket(x,-.58,1)
   q.beam(p-ex*.054,p+ex*.054,.026,.006,'Red oxide',ez)
   q.beam(p-ex*.046+ey*s*.004,p+ex*.037+ey*s*.004,.014,.008,'Red',ez)
  q.finish('04 | Jettison sill latches'+tag,G)
  q=Mesh()
  p=V(rail(3.545,s));q.rod(p-ex*.033,p+ex*.096,.021,'Red oxide',20,bevel=.003)
  q.rod(p+ey*.035*s,p-ey*.048*s,.011,'Titanium',18,bevel=.002)
  q.finish('05 | Hinge'+tag,G)
 # Close the rear frame with upper deck and rear blanking.
 q=Mesh()
 q.grid(seq(0,1,9),seq(-1,1,75),lambda u,v:hood(mix(rear(v),COCK1,u),v,.004),'Red')
 q.grid(seq(-1,1,74),seq(0,1,16),lambda v,u:lerp3((3.753,v*.331,2.163),hood(COCK1,v),u),'Panel',flip=True)
 q.finish('06 | Aft canopy closure',G)
 # Enclosed cockpit tub, no glass floor.
 q=Mesh()
 for s in SIDES:
  def wall(x,v):
   top=V(rail(x,s))
   return lerp3((x,s*(.349-.20*(1-step(x,COCK0,2.08))),1.479),top,v)
  q.grid(seq(COCK0,COCK1,64),seq(0,1,4),wall,'Tub',flip=s<0)
  q.grid(seq(COCK0,COCK1,70),[0,1],lambda x,u:V(wall(x,1))+V((0,-s*.030*u,-.031*u)),'Jade',flip=s>0)
 q.box((2.722,0,1.458),(2.141,.739,.05),'Panel')
 q.box((3.747,0,1.91),(.043,.661,.749),'Panel')
 q.box((1.99,0,1.846),(.043,.528,.732),'Panel')
 for s in SIDES:q.box((1.993,s*.187,2.214),(.034,.029,.075),'Tub')
 q.finish('01 | Tub and bulkheads','Cockpit')
 # Blade on fairing with recess, boot, and terminal.
 q=Mesh()
 a=V((4.314,0,2.47));b=V((4.692,0,3.019))
 d=(b-a).normalized();n=V((d.z,0,-d.x))
 def blade(t,v):
  c=a.lerp(b,t)
  return c+n*(.052-.031*t)*cos(v)+ey*(.012-.006*t)*sin(v)
 row=q.grid(seq(0,1,13),seq(0,2*pi,24)[:-1],blade,'Off white',flip=True,wrap=True)
 q.face(row[-1],'Aluminum')
 q.sphere(a+V((.041,0,.054)),(.09,.0265,.019),'Seal',36,12,(0,.165,0))
 q.sphere(a+V((.044,0,.063)),(.079,.0205,.0155),'Fairing',36,12,(0,.165,0))
 q.finish('Dorsal swept blade','Antennas')
