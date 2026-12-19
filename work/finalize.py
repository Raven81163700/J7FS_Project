import bpy,numpy as np
from pathlib import Path
from mathutils import Vector as V
import toolkit,framing,tune,studio
from exchange import final_dir
SHOT=(47.63,21.34,25.50,1.818182)
STYLE=1
def workspace(sc):
 # Use the three-quarter view in the main workspace, independent of F12.
 ca=sc.camera
 R=np.array(ca.matrix_world.to_3x3(),dtype=float)
 local=framing.positions()@R
 mid=R@((local.min(axis=0)+local.max(axis=0))*.5)
 view=bpy.context.view_layer
 preview=view.layer_collection.children.get('Studio | Preview')
 if preview:
  preview.hide_viewport=True
  preview.collection.color_tag='COLOR_08'
 view.active_layer_collection=view.layer_collection.children['J7FS']
 bpy.ops.object.select_all(action='DESELECT')
 view.objects.active=None
 sc.cursor.location=(0,0,0)
 for scr in bpy.data.screens:
  if not scr.name.startswith(('Layout','Modeling','Shading','UV Editing','Texture Paint')):continue
  for area in scr.areas:
   if area.type=='VIEW_3D':
    space=area.spaces.active
    rv=space.region_3d
    rv.view_perspective='ORTHO'
    space.lens=50.
    space.clip_start=.004;space.clip_end=450.
    rv.view_rotation=ca.matrix_world.to_quaternion()
    rv.view_location=V(mid);rv.view_distance=11.25
    space.shading.color_type='MATERIAL'
    if scr.name.startswith(('Layout','Shading')):
     space.overlay.show_overlays=False
     space.shading.type='MATERIAL'
     space.shading.use_scene_world=False
     space.shading.use_scene_lights=False
     try:
      space.shading.studio_light='studio.exr'
      space.shading.studiolight_rotate_z=1.08
      space.shading.studiolight_background_alpha=0.
      space.shading.studiolight_intensity=1.31
     except Exception as e:print('Studio viewport setting',e)
    else:
     space.shading.type='SOLID'
     space.overlay.show_extras=False
 view.update()
def prepare():
 sc=bpy.context.scene
 final_dir.mkdir(exist_ok=True,parents=True)
 tune.preview(sc,STYLE)
 tune.cam(sc,SHOT,5120)
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGB'
 sc.render.image_settings.color_depth='8'
 sc.render.image_settings.compression=38
 sc.render.filepath='//J7FS_Preview.png'
 sc.render.use_stamp=False
 sc.render.film_transparent=False
 sc.render.use_file_extension=True
 sc.render.use_persistent_data=False
 sc.cycles.use_denoising=True
 sc.cycles.denoiser='OPENIMAGEDENOISE'
 sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
 sc.cycles.denoising_prefilter='ACCURATE'
 sc.cycles.samples=192
 sc.cycles.preview_samples=16
 sc.cycles.use_adaptive_sampling=True
 sc.cycles.adaptive_min_samples=24
 sc.cycles.adaptive_threshold=.0075
 sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
 sc.cycles.filter_width=1.32
 sc.cycles.max_bounces=9
 sc.cycles.transparent_max_bounces=16
 sc.cycles.diffuse_bounces=4
 sc.cycles.glossy_bounces=4
 sc.cycles.seed=139
 sc.cycles.device='CPU'
 sc.frame_start=1;sc.frame_end=120;sc.frame_set(1)
 bpy.context.view_layer.update()
 print('Camera',tuple(sc.camera.location),sc.camera.data.lens,sc.camera.data.shift_x,sc.camera.data.shift_y,flush=True)
 workspace(sc)
 imgs=[im for im in bpy.data.images if im.source=='FILE' and im.users>0]
 for img in imgs:
  filename=Path(bpy.path.abspath(img.filepath)).name
  if not img.packed_file:img.pack()
  img.filepath_raw='//Textures/'+filename
  for entry in img.packed_files:entry.filepath=img.filepath_raw
  assert img.packed_file and img.packed_file.size>64 and img.size[0]>0,img.name
 bpy.ops.file.pack_all()
 print('Packed',len(imgs),'bitmaps',sum(i.packed_file.size for i in imgs),flush=True)
 sc['Airframe']='J-7FS 139 · 试验机'
 sc['Source']='Photographic reconstruction. J-7 family references inform the cockpit, services and unphotographed surfaces.'
 sc['Configuration']='Static, gear extended. Canopy opening frame rotates about local Y.'
 sc['Stage']='The preview lamps and floor are in a separate collection, hidden in the working view.'
 bpy.context.preferences.filepaths.save_version=0
 # Remove unused orphan material recipes from the modelling process.
 for m in list(bpy.data.materials):
  if not m.users:bpy.data.materials.remove(m)
 bpy.ops.wm.save_as_mainfile(filepath=str(final_dir/'J7FS.blend'),check_existing=False,compress=True,relative_remap=False)
