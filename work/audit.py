import bpy,bmesh,sys,os,math,time
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from shape import *
mode=sys.argv[sys.argv.index('--')+1]
path=(here/'models'/(mode+'.blend') if mode!='final' else here.parent/'Persistent/Deliverables/J7FS.blend')
bpy.ops.wm.open_mainfile(filepath=str(path))
objs=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and not ob.name.startswith('Infinite')]
print(len(objs))
S=Counter()
for ob in objs:
 me=ob.data
 bm=bmesh.new();bm.from_mesh(me)
 total=len(bm.faces)
 bd=sum(e.is_boundary for e in bm.edges)
 weird=sum(len(e.link_faces)>2 for e in bm.edges)
 bad=sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
 loose=sum(not bool(v.link_faces) for v in bm.verts)
 degen=sum(f.calc_area()<1e-12 for f in bm.faces)
 flip=0
 if ob.name.startswith(('01 | Pressure','01 | Offset','01 | Titanium tail','01 | Swept fin','Rudder |','01 | Delta','02 | Outer wing','03 | Clipped','Landing flap','Aileron','Stabilator.','02A','01A')):
  for f in bm.faces:
   if not f.smooth or ob.material_slots[f.material_index].name=='Well': continue
   x,y,z=tuple(ob.matrix_world@f.calc_center_median());x-=bpy.data.objects['J7FS'].location.x
   if ob.name.startswith('01 | Pressure'):vec=V((0,y,z-sect(x)[0]))
   elif ob.name.startswith('01 | Offset'):vec=V((0,y,z-(mix(1.889,RAD_C,clamp(x/1.488+1))+.01*sin(pi*clamp(x/1.488+1)))))
   elif ob.name.startswith('01 | Titanium'):vec=V((0,y,z-1.604))
   elif ob.name.startswith(('01 | Swept fin','Rudder |')):vec=V((0,y,0))
   elif ob.name.startswith(('02A','01A')):vec=V((0,y,z-2.221))
   elif ob.name.startswith('Stabilator'):vec=V((0,0,z-stab(y,x,0)[2]))
   else:vec=V((0,0,z-wing(y,x,0)[2]))
   if vec.dot(f.normal)<-.0003:flip+=1
 if weird or bad or loose or degen or flip or bd>0 and total>990:print(f'{ob.name:53} F{total:6} B{bd:4} nonmn {weird} inco {bad} loose{loose} deg{degen} rev{flip}')
 S.update({'V':len(bm.verts),'F':total,'boundaries':bd,'nonmn':weird,'flipped':flip,'incoherent':bad,'loose':loose,'degen':degen})
 bm.free()
print(S)
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def test(a,b,short=False):
 obj=next(o for o in objs if a in o.name);other=next(o for o in objs if b in o.name)
 x=tree(obj);y=tree(other);over=x.overlap(y)
 print('touches',a,b,len(over))
 if over and not short:
  marks=Counter([tuple(round(k,1) for k in obj.matrix_world@obj.data.polygons[i].center) for i,j in over]);print(marks.most_common(6))
for a,b in [('01 | Pressure','01 | S-curved trunk.L'),('01 | Pressure','01 | S-curved trunk.R'),('03 | Nozzle','Drag parachute'),('03 | Nozzle','Pack release'),('03 | Nozzle','01 | Swept fin'),('03 | Nozzle','Stabilator.L'),('03 | Nozzle','05B | Chute'),('01 | S-curved trunk.R','03 | Forward gear'),('01 | S-curved trunk.L','16 | Forward bay'),('01 | S-curved trunk.L','11 | Steering'),('01 | S-curved trunk.L','13 | Torque'),('01 | S-curved trunk.L','15 | Door frames'),('03 | Nozzle','03 | Ventral keel'),('03 | Nozzle','05 | Lower boat'),('01 | S-curved trunk.L','01 | Tub and'),('01 | S-curved trunk.L','03 | Forward gear'),('20 | Main wheel.L | Pneum','24 | Scarlet leg shield.L'),('20 | Main wheel.L | Pneum','21 | Oleo, axle and trunnion.L'),('02A | Aft','21 | Canopy breakers'),('02A | Aft','16 | Escape'),('02A | Aft','20 | Padded'),('21 | Canopy breakers','02B | Rear arch'),('01A | Triplex','09 | Optical'),('01A | Triplex','10 | Reflector'),('03 | Clipped wingtip.L','07 | Navigation lens'),('02A | Aft','06 | Aft canopy'),('14 | Nose door.L','10 | Nose wheel | Pneumatic')]:
 try:test(a,b)
 except Exception as e:print(e)
