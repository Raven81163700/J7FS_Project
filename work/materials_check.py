import bpy,sys,os
from pathlib import Path
here=Path(__file__).parent
for fmt in ['obj','fbx','glb']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path=str(here/'qa/export_joints'/('J7FS.'+fmt))
 if fmt=='obj':bpy.ops.wm.obj_import(filepath=path)
 if fmt=='fbx':bpy.ops.import_scene.fbx(filepath=path,use_image_search=False)
 if fmt=='glb':bpy.ops.import_scene.gltf(filepath=path)
 for m in bpy.data.materials:
  if m.name.startswith(('Fuselage','Radome','Canopy','Red')) and m.use_nodes:
   bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   print('Mcheck',fmt,m.name,[(x.name,x.default_value if not x.is_linked else x.links[0].from_node.name) for x in bs.inputs if x.name in ['Roughness','Metallic','Coat Weight','Coat Roughness','Normal','Alpha']])
   print('Mcheck',[(n.image.name,n.image.colorspace_settings.name) for n in m.node_tree.nodes if n.type=='TEX_IMAGE'])
