import bpy,bmesh,sys,math
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
here=Path(__file__).parent
mode=sys.argv[sys.argv.index('--')+1]
path=(here/'models'/(mode+'.blend') if mode!='final' else here.parent/'Persistent/Deliverables/J7FS.blend')
bpy.ops.wm.open_mainfile(filepath=str(path))
for ob in bpy.context.scene.objects:
 if ob.type!='MESH' or ob.name.startswith('Infinite'):continue
 me=ob.data
 bm=bmesh.new();bm.from_mesh(me)
 for i,f in enumerate(bm.faces):
  if f.calc_area()<1.e-12:print('degenerate',ob.name,i,[tuple(round(j,6) for j in v.co) for v in f.verts][:5])
 # signed volumes for closed components.
 for f in bm.faces:f.tag=False
 pos=neg=0;negatives=[]
 for f in bm.faces:
  if f.tag:continue
  f.tag=True;st=[f];vol=0.;opened=False;cnt=0
  base=f.verts[0].co.copy()
  while st:
   ff=st.pop();cnt+=1
   vol+=ff.calc_area()*(ff.calc_center_median()-base).dot(ff.normal)/3
   for e in ff.edges:
    if len(e.link_faces)!=2:opened=True
    for adj in e.link_faces:
     if not adj.tag:st.append(adj);adj.tag=True
  if not opened:
   if vol<0:
    neg+=1;negatives.append((round(vol,9),cnt,tuple(round(j,3) for j in base)))
   else:pos+=1
 if neg:print('INVERSE',ob.name,pos,neg,sorted(negatives)[:2])
 bm.free()
