"""Small surface tools for the R30 display kit. Coordinates in the static master's space."""
import bpy, bmesh, math
from math import sin,cos,pi,sqrt,tau
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parents[1]
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def step(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def blend(x,y,t):return x*(1-t)+y*t
def coll(name,parent=None):
 c=bpy.data.collections.new(name);(parent or bpy.context.scene.collection).children.link(c);return c
def finish(name,c,parent,v,f,mats,uv,sm):
 me=bpy.data.meshes.new(name)
 o=bpy.data.objects.new(name,me);c.objects.link(o)
 if parent:o.parent=parent
 org=sum(v,V())/len(v);o.location=org;me.from_pydata([p-org for p in v],[],f)
 names=list(dict.fromkeys(mats))
 for m in names:me.materials.append(bpy.data.materials[m])
 me.polygons.foreach_set('material_index',[names.index(m) for m in mats])
 me.polygons.foreach_set('use_smooth',sm)
 lay=me.uv_layers.new(name='UVMap')
 me.update()
 tiles={'Steel':(0,2),'Titanium':(1,2),'Aluminum':(3,2),'Graphite':(4,2),'Satin alloy':(4,3),'Off white':(3,0),'Fairing':(4,0)}
 coords=[]
 for face,ma,poly in zip(f,mats,me.polygons):
  if ma not in tiles:
   coords.extend(p for j in face for p in uv[j]);continue
  axis=max(range(3),key=lambda i:abs(poly.normal[i]))
  axes=[j for j in range(3) if j!=axis]
  scale=.6
  origin=[math.floor(sum(v[j][k] for j in face)/len(face)/scale) for k in axes]
  for j in face:
   for k,off,tile in zip(axes,origin,tiles[ma]):
    a=.5+.74*(v[j][k]/scale-off-.5)
    coords.append((tile+min(.961,max(.039,a)))/5)
 lay.data.foreach_set('uv',coords)
 me.update();assert not me.validate(verbose=True)
 return o
class M:
 def __init__(self,rev=False):
  self.v=[];self.uv=[];self.f=[];self.m=[];self.sm=[];self.rev=rev
 def pt(self,p,u=0,v=0):
  self.v.append(V(p));self.uv.append((u,v));return len(self.v)-1
 def face(self,ids,m,flip=False,smooth=True):
  self.f.append(ids[::-1] if flip!=self.rev else ids);self.m.append(m);self.sm.append(smooth)
 def grid(self,aa,bb,fn,mat,flip=False,closed=False,uv=None,skip=None):
  rows=[]
  for i,a in enumerate(aa):
   rows.append([self.pt(fn(a,b),*(uv(a,b) if uv else (i/(len(aa)-1),j/len(bb)))) for j,b in enumerate(bb)])
  for i,(r,t) in enumerate(zip(rows,rows[1:])):
   for j in range(len(bb)-1+int(closed)):
    k=(j+1)%len(bb)
    if skip and skip(i,j):continue
    self.face([r[j],t[j],t[k],r[k]],mat(i,j) if callable(mat) else mat,flip)
  return rows
 def lathe(self,p,d,prof,mat,n=32,caps=False):
  d=d.normalized();u=d.orthogonal().normalized();v=d.cross(u)
  rows=self.grid(list(range(len(prof))),seq(0,tau,n)[:-1],lambda i,a:p+d*prof[i][0]+(u*cos(a)+v*sin(a))*prof[i][1],mat,not self.rev,True)
  if caps:
   self.face(rows[0],mat if isinstance(mat,str) else mat(0,0),not self.rev,False)
   self.face(rows[-1],mat if isinstance(mat,str) else mat(len(prof)-2,0),self.rev,False)
 def screw(self,p,d,r=.005):
  d=d.normalized()
  self.lathe(p,d,[(-.0011,r),(.0003,r),(.0007,.82*r),(.00081,.39*r),(.0005,.31*r)],lambda i,j:['Joint','Titanium','Satin alloy','Steel'][i],12,True)
 def line(self,pts,rad=.001,mat='Joint',n=7,loop=False):
  u=None;rows=[]
  for i,p in enumerate(pts):
   d=(pts[(i+1)%len(pts)] if loop or i<len(pts)-1 else p)-(pts[i-1] if loop or i else p);d.normalize()
   u=(d.orthogonal() if u is None else u-d*d.dot(u)).normalized();v=d.cross(u)
   rows.append([self.pt(p+rad*(u*cos(a)+v*sin(a)),i/20,a/tau) for a in seq(0,tau,n)[:-1]])
  for r,t in zip(rows,rows[1:]+(rows[:1] if loop else [])):
   for j in range(n):self.face([r[j-1],r[j],t[j],t[j-1]],mat,self.rev)
  if not loop:
   self.face(rows[0],mat,not self.rev,False);self.face(rows[-1],mat,self.rev,False)
 def done(self,name,c,parent=None):return finish(name,c,parent,self.v,self.f,self.m,self.uv,self.sm)
def rounded(x,y,w,h,r,n=6):
 return [(x+i*(w/2-r)+r*cos(a),y+j*(h/2-r)+r*sin(a)) for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for a in seq(k*pi/2,(k+1)*pi/2,n)]
def save(p):
 bpy.context.preferences.filepaths.save_version=0;bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
