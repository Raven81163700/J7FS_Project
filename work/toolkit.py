import bpy, bmesh, math, os, sys, time, random
from mathutils import Vector as V, Matrix, Euler
from collections import defaultdict,Counter
from pathlib import Path
from shape import *
HERE=Path(__file__).parent
groups='Fuselage Nose Air_Intake Canopy Cockpit Left_Wing Right_Wing Vertical_Tail Horizontal_Tail Engine Exhaust Landing_Gear Control_Surfaces Antennas Surface_Details Markings'.split()
collections={}; pivots={}; mats={}
scene=bpy.context.scene
ex=V((1,0,0));ey=V((0,1,0));ez=V((0,0,1))
def new_collection(name,parent=None):
 c=bpy.data.collections.new(name)
 (parent or scene.collection).children.link(c);return c
def link(ob,g,par=None):
 c=collections[g] if isinstance(g,str) else g
 c.objects.link(ob)
 if par is not None:ob.parent=par
 elif g in pivots:ob.parent=pivots[g]
 return ob
def empty(name,g,par=None,pos=(0,0,0)):
 ob=link(bpy.data.objects.new(name,None),g,par)
 ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.10;ob.location=pos
 return ob
def setup():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 global scene
 scene=bpy.context.scene
 scene.name='J-7FS  |  No. 139'
 scene.unit_settings.system='METRIC'
 scene.unit_settings.length_unit='METERS'
 scene.render.fps=24
 bpy.context.preferences.filepaths.save_version=0
 collections['J7FS']=new_collection('J7FS')
 pivots['J7FS']=empty('J7FS','J7FS')
 pivots['J7FS']['Aircraft']='Chengdu J-7FS · 139 · single delta demonstrator'
 pivots['J7FS']['Configuration']='Clean • parked • landing gear down'
 pivots['J7FS']['Reference']='Visual reconstruction from photographs. Inferred J-7II details, dimensions approximate.'
 for i,g in enumerate(groups):
  collections[g]=new_collection(g,collections['J7FS']);collections[g].color_tag='COLOR_0'+str(1+(i*3)%8)
  pivots[g]=empty(g,g,pivots['J7FS'])
 collections['Studio']=new_collection('Studio | Preview')
 random.seed(139)
def rgb(h):
 if not isinstance(h,str):return tuple(h)
 v=bytes.fromhex(h.strip('#'))
 return tuple((x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in v)
def mat(name,h,metal=0,rough=.44,coat=0,alpha=1,emiss=0):
 m=bpy.data.materials.new(name)
 m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 m.diffuse_color=(*rgb(h),alpha)
 bs.inputs['Base Color'].default_value=m.diffuse_color
 bs.inputs['Metallic'].default_value=metal
 bs.inputs['Roughness'].default_value=rough
 bs.inputs['Coat Weight'].default_value=coat
 bs.inputs['Coat Roughness'].default_value=.225
 bs.inputs['Alpha'].default_value=alpha
 if alpha<1:
  m.surface_render_method='DITHERED'
  m.use_transparency_overlap=False
 if emiss:
  bs.inputs['Emission Color'].default_value=(*rgb(h),1)
  bs.inputs['Emission Strength'].default_value=emiss
 m.metallic=metal;m.roughness=rough
 bs.location=(125,205);m.node_tree.nodes.get('Material Output').location=(488,175)
 mats[name]=m;return m
def paint(name,c,rough=.395,metal=.12,coat=.19,atlas=None,bump=0):
 m=mat(name,c,metal,rough,coat)
 n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
 if atlas:
  def tex(ext,loc):
   f=HERE/'textures'/(atlas+ext+'.png')
   if not f.exists():return
   im=bpy.data.images.load(str(f),check_existing=True)
   if ext:im.colorspace_settings.name='Non-Color'
   tx=n.new('ShaderNodeTexImage');tx.location=loc;tx.image=im;tx.label=im.name
   tx.extension='EXTEND'
   return tx
  t=tex('',(-630,400));r=tex('_R',(-630,65));v=tex('_N',(-630,-275))
  if t:l.new(t.outputs['Color'],bs.inputs['Base Color'])
  if r:l.new(r.outputs['Color'],bs.inputs['Roughness'])
  if v:
   norm=n.new('ShaderNodeNormalMap'); norm.location=(-259,-218);norm.inputs['Strength'].default_value=.82
   l.new(v.outputs['Color'],norm.inputs['Color']);l.new(norm.outputs['Normal'],bs.inputs['Normal'])
 if bump:
  t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=82;t.inputs['Detail'].default_value=3.0;t.location=(-618,-422)
  co=n.new('ShaderNodeTexCoord');co.location=(-869,-384);l.new(co.outputs['Object'],t.inputs['Vector'])
  bn=n.new('ShaderNodeBump');bn.location=(-150,-368);bn.inputs['Distance'].default_value=bump;bn.inputs['Strength'].default_value=.30
  l.new(t.outputs['Fac'],bn.inputs['Height']);l.new(bn.outputs['Normal'],bs.inputs['Normal'])
 return m
def make_mats():
 for name,co in [('Porcelain','e5e5de'),('Off white','d9dcd7'),('Red','b41c20'),('Green','455832'),('Red oxide','8d201c'),('Scarlet','c72821'),('Olive','4b5d31'),('Radome','2f4b37'),('Fairing','d5d7d1'),('Lip enamel','f0efe6')]:
  paint(name,co,.34 if name in ['Radome','Red','Green'] else .398,.03 if name in ['Radome','Green','Olive'] else .13,.21,bump=.00023 if name=='Radome' else 0)
 for name,co,a in [('Fuselage • enamel','e5e5de','J7FS_Hull'),('Wings • lacquer','e5e5de','J7FS_Wings'),('Stabilators','e5e5de','J7FS_Stab'),('Fin port','e5e5de','J7FS_Fin_L'),('Fin starboard','e5e5de','J7FS_Fin_R'),('Radome laminate','44572f','J7FS_Radome'),('Thermal alloy','747270','J7FS_Alloy'),('Instruments','252629','J7FS_Instruments'),('Placards','a82c24','J7FS_Service'),('Petal plates','736863','J7FS_Nozzle')]:
  paint(name,co,.39,.86 if a.endswith(('Alloy','Nozzle')) else .025 if 'Radome' in a or 'Instruments' in a else .15,.15,atlas=a)
 for args in [
 ('Joint','383635',.2,.58),('Graphite','191e20',.32,.46),('Seal','22262a',.01,.56),('Black','0c0e0f',.05,.54),('Depth','060708',.0,.85),
 ('Duct','929c9e',.52,.48),('Cool grey','738185',.49,.45),('Duck egg','aab7b4',.28,.43),('Belly primer','849088',.20,.49),
 ('Machined','babdbd',.86,.27),('Titanium','888885',.78,.36),('Bright alloy','d5dbdc',.78,.24),('Aluminum','adb4b6',.72,.33),('Satin alloy','a7a7a1',.62,.46),
 ('Chrome','d4d6d6',.995,.16),('Hub','61704b',.41,.406),('Oxide','343b2d',.26,.53),('Steel','51575b',.80,.352),('Blued','313942',.73,.356),
 ('Hydraulic','aab6b5',.58,.329),('Brass','b39657',.70,.327),('Copper','976344',.72,.42),('Bakélite','6c3124',.17,.47),
 ('Rubber','252527',.016,.629),('Sidewall','2c2c2f',.018,.58),('Tread','19191a',.01,.71),('Well','505b58',.52,.49),
 ('Hot steel','5e5650',.86,.42),('Cobalt','3a424e',.79,.37),('Inconel','706962',.83,.38),('Oxidized','443d37',.69,.51),('Flame liner','343331',.67,.57),('Soot','171919',.44,.68),('Bronze','87745f',.8,.37),('Burnished','8f877b',.93,.31),
 ('Tub','486264',.23,.52),('Jade','506e6d',.27,.405),('Panel','242c30',.36,.432),('Dial','101618',.04,.62),('Gull gray','8c9692',.27,.39),
 ('Bakelite','272425',.18,.31),('Olive web','817a59',.03,.69),('Web edge','aaa181',.04,.617),('Khaki','857451',.014,.73),('Leather','3b3027',.035,.535),
 ('Olive drab','565842',.056,.678),('Head pad','282824',.055,.455),('Warning','d6a437',.15,.463),('Ivory','e8e4cb',.20,.396),('Wiring','a4a08c',.14,.62),
 ('Cyan','4a9caa',.22,.25),('Hose','303531',.05,.52),('Indicator','c34232',.21,.29),('Light reflector','eee7cf',.89,.175),
 ]:mat(*args)
 mat('Nav red','b81a14',.26,.19,.35,1,.25)
 mat('Nav green','139e82',.26,.195,.28,1,.19)
 mat('Nav clear','f0e0c2',.46,.135,.48,1,.12)
 mat('Lens','8ca6b1',.13,.118,.28,.28)
 mat('Crystal','56656a',.06,.136,.19,.061)
 mat('Sight glass','66959a',.23,.081,.42,.22)
 mat('Canopy glass','7996a0',.07,.083,.29,.159)
 mat('Armour glass','749296',.07,.104,.31,.217)
# Compact mesh writer. UV coordinates are held per vertex for textured shells.
class Mesh:
 def __init__(self):
  self.v=[];self.f=[];self.m=[];self.s=[];self.uv=[];self.tex=False
 def vert(self,p,uv=None):
  ix=len(self.v);self.v.append(tuple(p))
  if uv is not None:self.tex=True
  self.uv.append(uv or (0.,0.));return ix
 def face(self,f,m,s=True,rev=False):
  if len(f)<3:return
  self.f.append(tuple(reversed(f)) if rev else tuple(f));self.m.append(m);self.s.append(s)
 def grid(self,aa,bb,fun,m,uv=None,flip=False,smooth=True,skip=None,wrap=False):
  grid=[]
  for i,a in enumerate(aa):
   row=[]
   for j,b in enumerate(bb):
    row.append(self.vert(fun(a,b),uv(a,b) if uv else None))
   grid.append(row)
  for i in range(len(aa)-1):
   for j in range(len(bb) if wrap else len(bb)-1):
    k=(j+1)%len(bb)
    A=(aa[i]+aa[i+1])*.5;B=(bb[j]+bb[k])*.5
    if skip and skip(A,B):continue
    ma=m(A,B) if callable(m) else m
    if ma:self.face([grid[i][j],grid[i+1][j],grid[i+1][k],grid[i][k]],ma,smooth,flip)
  return grid
 def add(self,other):
  i=len(self.v)
  self.v.extend(other.v);self.uv.extend(other.uv);self.tex |= other.tex
  self.f.extend([tuple(k+i for k in f) for f in other.f])
  self.s.extend(other.s);self.m.extend(other.m)
 def finish(self,name,g,par=None,bevel=0,recalc=False,merge=False,origin=None):
  if not self.f:return
  me=bpy.data.meshes.new(name)
  ob=link(bpy.data.objects.new(name,me),g,par)
  if origin is not None:
   v=V(origin);self.v=[V(p)-v for p in self.v];ob.location=v
  me.from_pydata(self.v,[],self.f)
  slots=list(dict.fromkeys(self.m))
  for ma in slots:me.materials.append(mats[ma] if isinstance(ma,str) else ma)
  if len(slots)>1:
   ids={x:i for i,x in enumerate(slots)}
   me.polygons.foreach_set('material_index',[ids[m] for m in self.m])
  me.polygons.foreach_set('use_smooth',self.s)
  if self.tex:
   uv=me.uv_layers.new(name='UVMap')
   uv.data.foreach_set('uv',[c for f in self.f for i in f for c in self.uv[i]])
  if recalc or merge or bevel:
   bm=bmesh.new();bm.from_mesh(me)
   if merge:
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000006)
    loose=[v for v in bm.verts if not v.link_faces]
    if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
   if recalc:bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
   if bevel:
    edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.39]
    if edges:bmesh.ops.bevel(bm,geom=edges,offset=bevel,segments=3,profile=.5,affect='EDGES',clamp_overlap=True)
   bmesh.ops.dissolve_degenerate(bm,dist=.000002,edges=bm.edges[:])
   bm.normal_update();bm.to_mesh(me);bm.free()
  me.update()
  return ob
 def box(self,p,size,m,rot=None):
  c=V(p);sx,sy,sz=V(size)*.5
  mat=rotation(rot)
  idx=[self.vert(c+mat@V((a*sx,b*sy,d*sz))) for d in (-1,1) for b in (-1,1) for a in (-1,1)]
  for f in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]:self.face([idx[j] for j in f],m,False)
 def beam(self,a,b,w,h,m,up=None):
  z=(V(b)-V(a)).normalized();x,y=axes(z,up)
  self.box((V(a)+V(b))*.5,(w,h,length(a,b)),m,Matrix((x,y,z)).transposed())
 def lathe(self,a,axis,profile,m,n=32,caps=True,close=False,ref=None,start=0,smooth=True):
  d=V(axis).normalized();x,y=axes(d,ref);c=V(a)
  radial=[x*cos(start+2*pi*i/n)+y*sin(start+2*pi*i/n) for i in range(n)]
  rows=[[self.vert(c+d*t+v*r) for v in radial] for t,r,*rest in profile]
  for i in range(len(rows)-1+int(close)):
   u=rows[i];v=rows[(i+1)%len(rows)]
   ma=profile[i][2] if len(profile[i])>=3 else m
   for j in range(n):
    k=(j+1)%n
    self.face((u[j],u[k],v[k],v[j]),ma,smooth)
  if caps and not close:
   self.face(rows[0],m,False,True);self.face(rows[-1],m,False)
  return rows
 def rod(self,a,b,r,m,n=16,r2=None,caps=True,bevel=0,ref=None):
  a=V(a);b=V(b);d=b-a;ln=d.length
  if ln<1e-6:return
  if r2==None:r2=r
  bvl=min(r*.85,r2*.85,ln*.46,bevel)
  prof=[(0,r),(ln,r2)]
  if bvl:prof=[(0,r-bvl),(.293*bvl,r-.293*bvl),(bvl,r),(ln-bvl,r2),(ln-.293*bvl,r2-.293*bvl),(ln,r2-bvl)]
  self.lathe(a,d,prof,m,n,caps,ref=ref,smooth=n>8)
 def ring(self,a,ax,r,rad,m,n=36,k=8):
  self.lathe(a,ax,[(rad*sin(i*2*pi/k),r+rad*cos(i*2*pi/k)) for i in range(k)],m,n,False,True)
 def sphere(self,p,scale,m,n=24,k=12,rot=None):
  p=V(p);A=rotation(rot)
  if isinstance(scale,(float,int)):scale=(scale,scale,scale)
  rx,ry,rz=scale
  rows=self.grid(seq(-pi/2+.006,pi/2-.006,k),seq(0,2*pi,n)[:-1],lambda t,u:p+A@V((rx*cos(t)*cos(u),ry*cos(t)*sin(u),rz*sin(t))),m,flip=True,wrap=True)
  self.face(rows[0],m,False,True);self.face(rows[-1],m,False)
 def tube(self,pts,r,m,n=10,closed=False,caps=True):
  pts=[V(p) for p in pts]
  if closed and (pts[0]-pts[-1]).length<.00001:pts.pop()
  rows=[];x=None
  for i,p in enumerate(pts):
   d=(pts[(i+1)%len(pts)] if closed or i+1<len(pts) else p)-(pts[i-1] if closed or i>0 else p)
   x,y=axes(d.normalized(),x)
   rad=r[i] if isinstance(r,(list,tuple)) else r
   rows.append([self.vert(p+rad*(x*cos(2*pi*j/n)+y*sin(2*pi*j/n))) for j in range(n)])
  for i in range(len(rows)-1+int(closed)):
   a,b=rows[i],rows[(i+1)%len(rows)]
   for j in range(n):
    k=(j+1)%n;self.face([a[j],a[k],b[k],b[j]],m)
  if caps and not closed:
   self.face(rows[0],m,False,True);self.face(rows[-1],m,False)
 def prism(self,pts,delta,m,mside=None):
  d=V(delta);pts=[V(p) for p in pts]
  norm=sum(((q-p).cross(r-q) for p,q,r in zip(pts,pts[1:]+pts[:1],pts[2:]+pts[:2])),V())
  if norm.dot(d)<0:pts.reverse()
  a=[self.vert(p) for p in pts];b=[self.vert(p+d) for p in pts]
  self.face(a,m,False,True);self.face(b,m,False)
  for i in range(len(a)):self.face((a[i-1],a[i],b[i],b[i-1]),mside or m,False)
 def bolt(self,p,ax,r,m='Machined',slot=False):
  d=V(ax).normalized();p=V(p)
  self.rod(p-d*r*.1,p+d*r*.23,r*1.15,'Steel',12)
  self.rod(p+d*r*.2,p+d*r*.72,r,m,6,r*.91)
  if slot:self.rod(p+d*r*.724,p+d*r*.746,r*.43,'Graphite',6)
def axes(d,ref=None):
 if ref is None or abs(V(ref).dot(d))>.999:ref=ez if abs(d.z)<.86 else ex
 y=d.cross(V(ref)).normalized();x=y.cross(d).normalized();return x,y
def rotation(rot):
 if rot is None:return Matrix.Identity(3)
 return rot if isinstance(rot,Matrix) else Euler(rot).to_matrix()
def box(name,g,p,size,m,rot=None,bevel=.004,**kw):
 ob=Mesh();ob.box(p,size,m,rot);return ob.finish(name,g,bevel=bevel,**kw)
def rod(name,g,a,b,r,m,n=32,r2=None,bevel=0,**kw):
 q=Mesh();q.rod(a,b,r,m,n,r2,bevel=bevel);return q.finish(name,g,**kw)
def tube(name,g,pts,r,m,n=10,closed=False,**kw):
 q=Mesh();q.tube(pts,r,m,n,closed);return q.finish(name,g,**kw)
def prism(name,g,pts,d,m,bevel=0,**kw):
 q=Mesh();q.prism(pts,d,m);return q.finish(name,g,bevel=bevel,recalc=True,**kw)
def bridge(M,A,B,m,flip=False,smooth=False):
 for i in range(1,len(A)):M.face((A[i-1],A[i],B[i],B[i-1]),m,smooth,flip)
def pairgrid(M,u,v,f,ma,mb,edge,uv=None,flip=False,edges=(1,1,1,1),smooth=True):
 a=M.grid(u,v,lambda x,y:f(x,y,1),ma,uv and (lambda x,y:uv(x,y,1)),flip=flip,smooth=smooth)
 b=M.grid(u,v,lambda x,y:f(x,y,-1),mb,uv and (lambda x,y:uv(x,y,-1)),flip=not flip,smooth=smooth)
 if edges[0]:bridge(M,a[0],b[0],edge,flip)
 if edges[1]:bridge(M,a[-1],b[-1],edge,not flip)
 if edges[2]:bridge(M,[r[0] for r in a],[r[0] for r in b],edge,not flip)
 if edges[3]:bridge(M,[r[-1] for r in a],[r[-1] for r in b],edge,flip)
 return a,b
def smoothpath(pts,n=4):
 pts=list(map(V,pts));out=[]
 for i in range(len(pts)-1):
  a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
  for t in seq(0,1,n)[:-1]:
   out.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 return out+[pts[-1]]
def xyz(x):return tuple(round(z,4) for z in x)
def side_name(s):return '.L' if s<0 else '.R'
SIDES=(-1,1)
