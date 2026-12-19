import bpy,sys
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
here=Path(__file__).resolve().parent
mode=sys.argv[sys.argv.index('--')+1]
path=(here/'models'/(mode+'.blend') if mode!='final' else here.parent/'Persistent/Deliverables/J7FS.blend')
bpy.ops.wm.open_mainfile(filepath=str(path))
objs=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and not ob.name.startswith('Infinite')]
trees={o:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]) for o in objs}
def coords(o,idx):
 pts=np.array([o.matrix_world@o.data.polygons[i].center for i in idx])
 return ' : '.join(' '.join(['%.3f'%p for p in a]) for a in [pts.min(axis=0),pts.max(axis=0)])
def test(o,lst):
 for p in lst:
  if p==o:continue
  hits=trees[o].overlap(trees[p])
  if hits:print(f'{len(hits):6d}  {o.name[:19]:19} vs {p.name[:36]:36} ',coords(p,{j for i,j in hits}))
def gos(*names):
 return [o for o in objs if o.users_collection[0].name in names]
def like(*strings):
 return [o for o in objs if any(o.name.startswith(prefix) for prefix in strings)]
for o in like('01 | Pressure','02A | Aft','01A | Triplex','04 | Canopy run','06 | Aft cano'):
 test(o,gos('Cockpit','Canopy'))
for o in like('01 | Pressure','01 | Delta','02 | Outer wing','03 | Ventral keel','01 | Titanium tail','04 | Drag para'):
 test(o,[ob for ob in gos('Landing_Gear','Engine','Vertical_Tail','Horizontal_Tail','Exhaust') if not ob.name.endswith('.R')])
for o in like('Landing flap.L','Aileron.L','Rudder |','Stabilator.L','20 | Main wheel.L | Pneum','10 | Nose wheel | Pneum','26 | Inboard clam.L','14 | Nose door.L'):
 test(o,[ob for ob in objs if not ob.name.endswith('.R')])
for o in like('01 | Pressure','01 | Offset','01 | S-curved trunk.L','02A | Aft','01A | Triplex','01 | Delta','03 | Clipped','02 | Outer wing','01 | Swept fin','03 | Ventral keel'):
 m=o.data
 hits=trees[o].overlap(trees[o]);adj=[(i,j) for i,j in hits if not set(m.polygons[i].vertices).intersection(m.polygons[j].vertices)]
 if adj:print('SELF',o.name,len(adj)//2,coords(o,{i for i,j in adj}))
