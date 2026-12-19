import bpy,bmesh,sys,math,time
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
here=Path(__file__).resolve().parent
mode=sys.argv[sys.argv.index('--')+1]
path=(here/'models'/(mode+'.blend') if mode!='final' else here.parent/'Persistent/Deliverables/J7FS.blend')
bpy.ops.wm.open_mainfile(filepath=str(path))
objs=[ob for ob in bpy.data.collections['J7FS'].all_objects if ob.type=='MESH']
def get_components(o):
 m=o.data
 bm=bmesh.new();bm.from_mesh(m)
 bm.transform(o.matrix_world)
 for f in bm.faces:
  if f.tag:continue
  verts={};vv=[];ff=[];cols=Counter();stack=[f];f.tag=True
  while stack:
   g=stack.pop();verts_f=[];cols[g.material_index]+=1
   for v in g.verts:
    if v.index not in verts:
     verts[v.index]=len(vv)
     vv.append(tuple(v.co))
    verts_f.append(verts[v.index])
   ff.append(verts_f)
   for e in g.edges:
    for adj in e.link_faces:
     if not adj.tag:
      adj.tag=True;stack.append(adj)
  if vv and ff:
   vv=np.asarray(vv,dtype='f')
   yield (o.name,m.materials[cols.most_common(1)[0][0]].name,vv,ff)
 bm.free()
comps=sorted([c for o in objs for c in get_components(o)],key=lambda c:-len(c[3]))
n=len(comps);print('Islands',n,flush=True)
lo=np.asarray([v.min(axis=0) for a,b,v,f in comps])
hi=np.asarray([v.max(axis=0) for a,b,v,f in comps])
ext=hi-lo;loc=(hi+lo)*.5
trees=[BVHTree.FromPolygons(vv.tolist(),ff) for a,b,vv,ff in comps]
# Start with islands that touch or are embedded, then capture the clearance to the closest support.
par=list(range(n))
def root(i):
 while par[i]!=i:par[i]=par[par[i]];i=par[i]
 return i
def merge(i,j):
 x=root(i);y=root(j)
 if x!=y:par[max(x,y)]=min(x,y)
def candidates(i,d=.0):
 a=lo[i]-d;b=hi[i]+d
 return np.where((hi[:,0]>=a[0])&(lo[:,0]<=b[0])&(hi[:,1]>=a[1])&(lo[:,1]<=b[1])&(hi[:,2]>=a[2])&(lo[:,2]<=b[2]))[0]
for i in range(n):
 for j in candidates(i):
  if i<=j or root(i)==root(j):continue
  if trees[i].overlap(trees[j]):merge(i,j)
print('Separate',len(set(map(root,range(n)))),flush=True)
for lim in [.00015,.00045,.001,.0015,.002,.0025]:
 for i in range(n-1,0,-1):
  if root(i)==0:continue
  for j in candidates(i,lim):
   if root(i)==root(j):continue
   v=comps[i][2]
   a,b=(i,j) if len(v)<=len(comps[j][2]) else (j,i)
   v=comps[a][2]
   test=trees[b].find_nearest
   if any(test(v[k],lim)[0]!=None for k in range(0,len(v),max(1,len(v)//128))):
    merge(i,j)
    if root(i)==0:break
 print('Limit',lim,len(set(map(root,range(n)))),flush=True)
 if lim in [.001,.0015,.0025]:
  print('UNCONNECTED [.0025]')
  cnt=Counter(comps[i][0] for i in range(n) if root(i)==i);print(cnt)
for i in range(n):
 if root(i)!=i:continue
 a,b,v,f=comps[i]
 if loc[i,1]>.19 and a.endswith('.R'):continue
 print(f'{len(f):6d} {a:45s} {b:19s}',loc[i].round(4),ext[i].round(4))
