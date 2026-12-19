"""Export the visual review meshes. Run in a clean background process."""
import bpy,sys,os
from pathlib import Path
assert bpy.app.background
D=Path(__file__).resolve().parents[1]
def export(name,obs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in list(obs):
  o.hide_set(False);o.select_set(True)
  if o.type=='MESH' and any(len(f.vertices)>4 for f in o.data.polygons):
   mod=o.modifiers.new('glTF / N-gons','TRIANGULATE');mod.min_vertices=5;mod.ngon_method='CLIP';mod.keep_custom_normals=True
 bpy.context.view_layer.update()
 bpy.ops.export_scene.gltf(filepath=str(D/'Exports'/(name+'.glb')),export_format='GLB',use_selection=True,export_extras=False,export_apply=True,export_texcoords=True,export_normals=True,export_tangents=True,export_animations=False,export_skins=False,export_morph=False,export_cameras=False,export_lights=False)
def load(n):bpy.ops.wm.open_mainfile(filepath=str(D/'Modeling'/(n+'.blend')))
load('C1_Study')
export('C1_Study',bpy.data.collections['C1 | Exterior'].all_objects)
load('J7FS_139_R30')
export('J7FS_139_R30',bpy.data.collections['J7FS'].all_objects)
load('J7FS_139_R30')
c=bpy.data.collections['R30 | Wing root conversion']
# Detach from the stock parent in this throwaway process, then write only the reusable set.
for o in list(c.all_objects):
 mat=o.matrix_world.copy();o.parent=None;o.matrix_world=mat
bpy.context.view_layer.update()
export('R30_Components',c.all_objects)
kit=bpy.data.scenes.new('R30 | Parts')
kit.collection.children.link(c)
kit.unit_settings.system='METRIC'
kit.world=bpy.context.scene.world
for o in bpy.data.objects:
 if o.type in ('LIGHT','CAMERA'):
  kit.collection.objects.link(o)
  if o.type=='CAMERA':kit.camera=o
from mathutils import Vector
cam=kit.camera;cam.location=(.54,-3.36,-.87);cam.rotation_euler=(Vector((3.49,0,1.18))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=53;kit.render.engine='CYCLES';kit.cycles.samples=32
kit.render.filepath='//../Renders/Parts.png'
import tempfile
tmp=tempfile.TemporaryDirectory()
srcpath=Path(tmp.name)/'src.blend'
bpy.data.libraries.write(str(srcpath),{kit},fake_user=True,compress=True)
# Save a normal, openable work file as well as an asset collection.
part_file=D/'Modeling'/'R30_Components.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
old=bpy.context.scene
with bpy.data.libraries.load(str(srcpath),link=False) as (src,dst):
 dst.scenes=['R30 | Parts']
bpy.context.window.scene=dst.scenes[0]
bpy.data.scenes.remove(old)
bpy.data.orphans_purge(do_recursive=True)
for o in bpy.context.scene.objects:
 if o.type in ('CAMERA','LIGHT'):o.hide_set(True)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active
  v.region_3d.view_distance=3.5
  v.region_3d.view_location=Vector((3.49,0,1.18))
  v.region_3d.view_rotation=bpy.context.scene.camera.rotation_euler.to_quaternion()
  v.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(part_file),compress=True,relative_remap=False)


