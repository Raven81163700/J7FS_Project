import bpy
for fun in (bpy.ops.export_scene.fbx,bpy.ops.export_scene.gltf,bpy.ops.wm.obj_export,bpy.ops.wm.obj_import,bpy.ops.import_scene.fbx,bpy.ops.import_scene.gltf):
 print(fun.idname())
 print(' '.join(k.identifier+'='+str(k.default) for k in fun.get_rna_type().properties if hasattr(k,'default')))
