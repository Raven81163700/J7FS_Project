import sys,bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
from math import radians
from collections import Counter
args=sys.argv[sys.argv.index('--')+1:]
here=Path(__file__).parent
path=here/'models'/(args[0]+'.blend') if args[0]!='final' else here.parent/'Persistent/Deliverables/J7FS.blend'
bpy.ops.wm.open_mainfile(filepath=str(path))
from mathutils.kdtree import KDTree
objs=list(bpy.data.collections['J7FS'].all_objects)
p=next(o for o in objs if 'opening frame' in o.name)
mov=[o for o in p.children if o.type=='MESH']
stat=[o for o in objs if o.type=='MESH' and o not in mov and o.users_collection[0].name in {'Canopy','Fuselage','Antennas','Cockpit'}]
def tree(o,mtx=None):
 T=mtx if mtx is not None else o.matrix_world
 return BVHTree.FromPolygons([T@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
tests={o:tree(o) for o in stat}
verts=[(o,[o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons]) for o in mov]
def evaluate(loc,a):
 m=Matrix.Translation(loc)@Matrix.Rotation(radians(a),4,'Y')@Matrix.Translation(-loc)
 d={}
 for o,x,y in verts:
  current=BVHTree.FromPolygons([m@v for v in x],y)
  for obj,t in tests.items():
   h=current.overlap(t)
   if h:
    hits=[m@o.matrix_world@o.data.polygons[i].center for i,j in h]
    d[(o.name[:3],obj.name[:14])]=(len(h),tuple(round(float(min(pt[k] for pt in hits)),3) for k in [0,2]),tuple(round(float(max(pt[k] for pt in hits)),3) for k in [0,2]))
 return d
for pos in ([p.location[:]] if len(args)<2 else [(float(n.split(',')[0]),0,float(n.split(',')[1])) for n in args[1:]]):
 for a in [0,2,6,10,17,24,32,40,46,52,58,65]:
  print('POS',round(pos[0],3),round(pos[2],3),a,evaluate(V(pos),a),flush=True)
