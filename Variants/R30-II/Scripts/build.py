"""Rebuild the visual-only R30 revision from the packed J7FS delivery master."""
import sys,os,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import *
B=D/'Original'/'J7FS.blend';digest='8df9aef96808aeadb1883ee5172489c4c5799f63914de6ddd751fa54f42473fa'
assert hashlib.sha256(B.read_bytes()).hexdigest()==digest
assert bpy.app.background
bpy.ops.wm.open_mainfile(filepath=str(B))
S=bpy.context.scene;O=bpy.data.objects
body=next(o for o in O if 'Pressure shell' in o.name)
group=coll('R30 | Wing root conversion',bpy.data.collections['J7FS'])
root=O['Surface_Details']
report={}
def frame(s):return V((0,s*.515,1.178)),V((0,s*.674,.739)).normalized(),V((0,s*.739,-.674)).normalized()
def seat():
 # Re-form the parent skin on its existing UVs with zero slope at all four boundaries.
 W=body.matrix_world;I=W.inverted();nv=0
 for v in body.data.vertices:
  p=W@v.co;x=p.x
  if not 2.644<x<4.67:continue
  P,U,N=frame(1 if p.y>0 else -1);u=(p-P).dot(U)
  if abs(u)>.127 or (p-P).dot(N)<-.21:continue
  w=step(x,2.644,3.034)*(1-step(x,3.952,4.67))
  h=.011*w*(1-step(abs(u),.025,.127))
  if h>1e-7:v.co=I@(p+N*h);nv+=1
 body.data.update();bpy.context.view_layer.update()
 report['reformed_vertices']=nv;assert nv>100
 body['R30']='Recontoured port and starboard lower cheeks. Stock UVs and connectivity.'
def clear(s,tag):
 o=O['02 | Lower fillet and spill grille'+tag]
 bm=bmesh.new();bm.from_mesh(o.data);seen=set();remove=[]
 for v in bm.verts:
  if v in seen:continue
  stack=[v];isl=set([v])
  while stack:
   a=stack.pop()
   for e in a.link_edges:
    b=e.other_vert(a)
    if b not in isl:isl.add(b);stack.append(b)
  seen.update(isl)
  if min((o.matrix_world@p.co).x for p in isl)<4.74:remove.extend(isl)
 bmesh.ops.delete(bm,geom=remove,context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
 assert len(o.data.vertices)>65
 o.name='02 | Original spill grille'+tag;o.data.name=o.name
 report['grille'+tag]=len(o.data.vertices)
def build(s):
 tag='.L' if s<0 else '.R'
 clear(s,tag)
 c=coll('R30 | Port' if s<0 else 'R30 | Starboard',group)
 P,U,N=frame(s);W=body.matrix_world;I=W.inverted()
 def shift(x):return .022*step(x,3.82,4.54)
 def at(x,u=0,h=0):return P+x*X+U*(u+shift(x))+N*h
 def skin(x,u):
  hit,p,n,i=body.ray_cast(I@at(x,u,.24),I.to_3x3()@(-N),distance=.56)
  assert hit,(x,u)
  return (W@p-P).dot(N)
 def pad(x,u,h=.0014):return at(x,u,skin(x,u)+h)
 def mesh():return M(s>0)
 def end(m,name):
  o=m.done('R30 | '+name+tag,c,root);o['Side']=tag[-1];o['State']='Fictional exterior / sealed'
 # The dark pressed skin follows the planform seen in the 71169 and 81194 photos.
 m=mesh()
 def guard(x,t):
  w=.119+.012*step(x,2.28,2.58)-.021*step(x,2.78,3.00)
  u=t*w-.009-.018*step(x,2.805,3.04)
  a=abs(t)
  xl=x+(.058*(1-sqrt(max(0.,1-a*a)))+.024*t)*(1-step(x,2.261,2.48))
  xl-=.024*a*a*step(x,3.04,3.33)
  return pad(xl,u,.0022)
 xs=seq(2.267,3.345,60);ts=seq(-1,1,38)
 m.grid(xs,ts,guard,'Graphite')
 for i in [-1,1]:
  m.line([guard(x,i) for x in xs],.0011,'Steel')
  m.line([guard(xs[0 if i<0 else -1],a) for a in ts],.0011,'Steel')
  for x in (2.30,2.455,2.59,2.73,2.87,3.035,3.20,3.295):
   p=guard(x,.91*i)
   m.lathe(p,N,[(-.00055,.0037),(.0005,.0037),(.00075,.0028)],'Steel',10,True)
 end(m,'01 Dark cheek')
 # Thin rolled edge around a deep, plain, black display recess.
 m=mesh()
 profile=[(2.893,.044),(2.856,.0455),(2.791,.046),(2.768,.0464),(2.765,.0468),(2.764,.0474),(2.764,.049),(2.765,.0502),(2.767,.0509),(2.771,.0535),(2.780,.0588),(2.798,.0656),(2.819,.0698),(2.842,.072),(2.865,.0728),(2.888,.073)]
 mats=['Depth','Depth','Graphite','Steel','Steel','Steel','Titanium','Titanium']+['Steel']+['Fairing']*6
 m.lathe(P,X,profile,lambda i,j:mats[i],80)
 m.lathe(at(2.853),X,[(0,.047),(.009,.047)],'Depth',64,True)
 end(m,'02 Plain opening')
 # Cross sections change from circular to a shallow D. The upper saddle closes onto the parent skin.
 m=mesh()
 def fair(x,q,delta=0):
  a=abs(q);sg=-1 if q<0 else 1
  k=step(x,2.888,3.245)
  join=step(x,2.888,3.03)
  aft=step(x,3.74,4.425)
  tail=step(x,4.29,4.755)
  width=.073+.022*k+.005*aft-.045*tail
  u=sg*blend(.073*sin(a),width*sin(min(a,pi/2))+.022*max(0,a-pi/2),join)
  base=skin(x,u)
  h=blend(.073*cos(a),base+(.147-.03*aft-.121*tail)*max(0,cos(min(a,pi/2)))**.81,k)
  if a>1.24:h=blend(h,base-.008,join*step(a,1.24,1.97))
  return at(x,u,h)+delta*(U*sin(q)+N*cos(q))
 ang=seq(-2.,2.,80)
 def section(x,q):
  return fair(x,q)
 xx=[2.888,2.892,2.899,2.905,2.915,2.925,2.935,2.939,2.943,2.948]
 xx+=seq(2.958,3.215,18)+seq(3.226,4.37,64)+seq(4.38,4.755,32)
 def skip(i,j):return 2.899<=xx[i]<2.939 and 21<=j<59
 def tone(i,j):
  a=xx[i]
  if a<2.948:return 'Fairing'
  if a<3.226:return 'Off white'
  if a<4.38:return 'Fairing'
  return 'Off white'
 m.grid(xx,ang,section,tone,skip=skip)
 # Narrow slot bounded by return surfaces and dark backing.
 m.grid(seq(2.894,2.946,6),ang[20:61],lambda x,q:fair(x,q,-.009),'Depth')
 for x,flip in [(2.899,False),(2.939,True)]:
  m.grid([0,-.010],ang[21:60],lambda d,q:fair(x,q,d),'Steel',flip)
 for a in [ang[21],ang[59]]:
  m.grid(seq(2.899,2.939,5),[0,-.010],lambda x,d:fair(x,a,d),'Steel',a<0)
 def back(x,q):
  k=step(x,2.888,3.03)
  u=blend(.073*sin(q),(.073+.022*step(x,2.888,3.245)+.022*(2.-pi/2))*sin(q)/sin(2.),k)
  return at(x,u,blend(.073*cos(q),skin(x,u)-.008,k))
 m.grid([x for x in xx if x<3.06],seq(2.,tau-2.,30),back,'Fairing')
 end(m,'03 Long enamel shroud')
 m=mesh()
 # Enamel wings of the saddle wrap round the outside of the mouth.
 for i in [-1,1]:
  def saddle(x,t):
   ang=i*blend(1.21,1.38,step(x,2.812,2.902))
   rad=.0685+.0045*step(x,2.812,2.888)
   start=at(x,rad*sin(ang),rad*cos(ang))
   if x>=2.888:start=fair(x,ang,.00095)
   u0=(start-P).dot(U)
   u1=(.057+.044*step(x,2.84,3.075))*i
   u=blend(u0,u1,1-(1-t)**1.5)
   h=blend((start-P).dot(N),skin(x,u)+.003,step(t,0,.98))-.024*(1-step(x,2.846,2.91))*(1-t)
   v=at(x,u,h)
   return v
  def sweep(x,t):return saddle(x+.056*t*t*(1-step(x,2.855,3.09)),t)
  sx=seq(2.846,3.15,48)
  m.grid(sx,seq(0,1,18),sweep,'Fairing',i<0)
  m.grid(seq(0,1,18),seq(0,1,5),lambda t,a:sweep(sx[0],t).lerp(at(2.884,i*.052,-.016),a*.97),'Fairing',i>0)
  m.line([sweep(x,1) for x in sx],.00115,'Steel')
  m.line([sweep(sx[0],t) for t in seq(0,1,18)],.0009,'Titanium')
  m.line([sweep(x,0) for x in sx[11:23]],.0007,'Steel')
  for x in (2.886,2.98,3.102):m.screw(sweep(x,.94),N,.0033)
  for x in (3.26,3.45,3.63,3.82,4.02,4.218,4.355):
   a=i*1.13;d=(fair(x+.0005,a)-fair(x-.0005,a)).cross(fair(x,a+.001)-fair(x,a-.001))*(-s)
   m.screw(fair(x,a),d,.0037)
  m.line([pad(x,i*(.103+.006*step(x,3.74,4.365)-.049*step(x,4.29,4.755)),.0016) for x in seq(3.15,4.686,75)],.0013,'Titanium')
 m.line([pad(4.686+.054*cos(a),.0645*sin(a),.0016) for a in seq(-pi/2,pi/2,24)],.0013,'Titanium')
 for x in (2.95,3.226,4.025,4.38):
  m.line([fair(x,q,.00012) for q in seq(-1.5,1.5,54)],.0011,'Joint')
 def panel(x,a,w,h,solid=False):
  rr=rounded(x,a*.1,w,h,.009)
  r=[(blend(j,j2,t),blend(k,k2,t)) for (j,k),(j2,k2) in zip(rr,rr[1:]+rr[:1]) for t in seq(0,1,max(1,math.ceil(math.hypot(j2-j,k2-k)/.006)))[:-1]]
  m.line([fair(j,k*10,.00075) for j,k in r],.00105,'Steel',8,True)
  if solid:
   m.grid(seq(x-w*.485,x+w*.485,12),seq(a-h*4.85,a+h*4.85,12),lambda u,v:fair(u,v,.00097),'Graphite')
  else:
   for z in seq(x-w/2+.013,x+w/2-.013,4):
    for f in [-1,1]:
     q=a+f*(h/2-.011)*10;m.screw(fair(z,q,.0004),N*cos(q)+U*sin(q),.0034)
 panel(3.609,.758,.528,.071)
 panel(3.695,-.277,.281,.078)
 panel(4.241,-.05,.131,.056,True)
 end(m,'04 Saddle and access panels')

seat()
for side in [-1,1]:build(side)
# Use the same angular samples and fastener clocking either side, with separate editable mesh data.
for left in list(group.all_objects):
 if not left.name.endswith('.L'):continue
 right=O[left.name[:-1]+'R']
 old=right.data
 right.data=left.data.copy();right.location=left.location*V((1,-1,1))
 for v in right.data.vertices:v.co.y=-v.co.y
 right.data.flip_normals();right.data.update()
 bpy.data.meshes.remove(old);right.data.name=right.name
S['R30']='139 / R30 II • fictional twin 30-2 exterior, static review'
S.render.filepath='//../Renders/Studio.png'
group.asset_mark();group.asset_data.description='139 • R30 paired exterior detail, use with R30 fuselage and saved grilles'
bpy.context.view_layer.update()
report['components']={o.name:len(o.data.polygons) for o in group.all_objects}
(D/'Documentation'/'Changes.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
save(D/'Modeling'/'J7FS_139_R30.blend')
