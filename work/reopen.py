import bpy,sys,os,numpy as np
from mathutils import Vector as V
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import framing
out=here.parent/'outputs'/'Persistent'/'Deliverables'
bpy.ops.wm.open_mainfile(filepath=str(out/'J7FS.blend'),load_ui=True)
sc=bpy.context.scene
bpy.context.view_layer.update()
print('Open workspace',bpy.context.workspace.name)
for a in bpy.context.screen.areas:
 if a.type!='VIEW_3D':continue
 sp=a.spaces.active
 print('Viewport',sp.shading.type,sp.shading.studio_light,sp.region_3d.view_perspective,sp.region_3d.view_rotation[:],sp.region_3d.view_location[:],sp.region_3d.view_distance,sp.overlay.show_overlays)
 print('Opening dimensions',a.width,a.height)
pts=framing.positions()
print('Aircraft bounds',pts.min(0),pts.max(0),pts.max(0)-pts.min(0))
v=bpy.context.view_layer
print('Stage',v.layer_collection.children['Studio | Preview'].hide_viewport)
print('Camera',tuple(sc.camera.location),sc.camera.data.shift_x,sc.camera.data.shift_y)
R=np.array(sc.camera.matrix_world,dtype=float)
q=(pts-R[:3,3])@R[:3,:3]
q=q[:,:2]/(-q[:,2:])*float(sc.camera.data.lens)/36.
q=(q-[sc.camera.data.shift_x,sc.camera.data.shift_y])*[1,sc.render.resolution_x/sc.render.resolution_y]+.5
print('Projected bounds',q.min(0),q.max(0))
assert q.min()>.049 and q.max()<.951
assert not [o for o in bpy.data.collections['J7FS'].all_objects if o.hide_render or o.hide_get() or not o.visible_get()]
print('Images',[(im.name,im.size[:],im.filepath_raw,im.packed_file.size) for im in bpy.data.images if im.source=='FILE'])
for e in bpy.data.collections['J7FS'].children:
 print('Child',e.name,len(e.objects),len(e.all_objects))
for n in ['Canopy • opening frame','Landing flap.L','Aileron.L','Stabilator.L']:
 o=bpy.data.objects[n]
 print('Local axes',n,tuple(o.location),o.get('Hinge'),[c.name for c in o.children])
 assert len(o.children)>0
assert not bpy.data.libraries
print('Result OK')
