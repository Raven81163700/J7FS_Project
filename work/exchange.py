import bpy,sys,os,json,shutil,time,struct,re
from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import numpy as np
final_dir=here.parent/'Persistent'/'Deliverables'
def run_export(out,which=('obj','fbx','glb')):
 out.mkdir(parents=True,exist_ok=True)
 rows=list(bpy.data.collections['J7FS'].all_objects)
 layer=bpy.context.view_layer
 bpy.ops.object.select_all(action='DESELECT')
 for o in rows:
  o.hide_set(False)
  o.select_set(True)
 layer.objects.active=bpy.data.objects['J7FS'];layer.update()
 mats=set(ma for ob in rows if ob.type=='MESH' for ma in ob.data.materials)
 images={node.image for m in mats for node in m.node_tree.nodes if node.type=='TEX_IMAGE' and node.image}
 # Keep exchange names portable for CAD, DCC and game-engine importers.
 def portable(v):
  v=v.replace('Bakélite','Bakelite Brown').replace('•','-').replace('|','-').replace('&','and')
  return re.sub('[^a-zA-Z0-9 _.-]+','',v).strip()
 for o in rows:
  o.name=portable(o.name)
  if o.type=='MESH':o.data.name=o.name
 for m in mats:m.name=portable(m.name)
 print('Export',len(rows),'objects',len(mats),'materials',len(images),'bitmaps',flush=True)
 def asset(ext):return str(out/('J7FS.'+ext))
 if 'obj' in which:
  start=time.time()
  bpy.ops.wm.obj_export(filepath=asset('obj'),check_existing=False,export_selected_objects=True,export_pbr_extensions=True,export_colors=False,export_uv=True,export_normals=True,export_materials=True,path_mode='RELATIVE',export_smooth_groups=False)
  sub=out/'Textures';sub.mkdir(exist_ok=True)
  mtl=Path(asset('mtl')).read_text(encoding='utf8')
  # Keep all references portable and independent of the working folder.
  def fix(line):
   value=line.strip().replace(chr(92),'/')
   if (value.lower().startswith(('map_','bump ','norm ','disp ','refl ')) and '.png' in value.lower()):
    nm=value.split('/')[-1].split()[-1]
    flag=value.split()[0]
    if flag=='map_Pr':return 'Pr %.6f'%ref
    if nm.endswith('_N.png'):flag='norm'
    return flag+' Textures/'+nm
   return line
  prop={m.name.replace(' ','_'):m.node_tree.nodes.get('Principled BSDF') for m in mats}
  fixed=[];ref=.41
  for line in mtl.splitlines():
   if line.startswith('newmtl '):
    node=prop[line.split()[-1]]
    ref=node.inputs['Roughness'].default_value
    fixed.append(line)
    fixed.append('Ns %.6f'%(1000*(1-ref)**2))
    if node.inputs['Base Color'].is_linked:fixed.append('Kd 1.000000 1.000000 1.000000')
   else:fixed.append(fix(line))
  mtl='\n'.join(fixed)+'\n'
  for img in images:
   nm=Path(bpy.path.abspath(img.filepath)).name
   if nm not in mtl:
    assert nm.endswith('_R.png'),nm
    continue
   if img.packed_file:
    (sub/nm).write_bytes(img.packed_file.data)
   else:shutil.copy2(bpy.path.abspath(img.filepath),str(sub/nm))
  Path(asset('mtl')).write_text(mtl,encoding='utf8')
  print('Wavefront done',time.time()-start,flush=True)
 if 'fbx' in which:
  start=time.time()
  bpy.ops.export_scene.fbx(filepath=asset('fbx'),check_existing=False,use_selection=True,object_types={'MESH','EMPTY'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',global_scale=1,axis_forward='-Z',axis_up='Y',mesh_smooth_type='FACE',use_mesh_modifiers=True,use_tspace=False,add_leaf_bones=False,bake_anim=False,use_custom_props=True,path_mode='COPY',embed_textures=True)
  print('Autodesk done',time.time()-start,flush=True)
 if 'glb' in which:
  start=time.time()
  # The glTF exporter evaluates the modifiers on temporary copies so that
  # MikkTSpace tangents can be generated on the many round end caps.
  for ob in rows:
   if ob.type=='MESH' and any(len(f.vertices)>4 for f in ob.data.polygons):
    mod=ob.modifiers.new('glTF • N-gons only','TRIANGULATE')
    mod.min_vertices=5;mod.ngon_method='CLIP';mod.keep_custom_normals=True
  layer.update()
  bpy.ops.export_scene.gltf(filepath=asset('glb'),check_existing=False,export_format='GLB',export_image_format='AUTO',use_selection=True,export_extras=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True,export_vertex_color='NONE',export_animations=False,export_skins=False,export_morph=False,export_cameras=False,export_lights=False,export_materials='EXPORT',export_apply=True)
  print('glTF done',time.time()-start,flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for ext in which:
  print(ext,os.path.getsize(asset(ext)),flush=True)
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 mode=a[0]
 path=here/'models'/(mode+'.blend')
 out=here/'qa'/('export_'+mode)
 if mode=='final':out=final_dir;path=out/'J7FS.blend'
 bpy.ops.wm.open_mainfile(filepath=str(path))
 run_export(out,a[1:] or ('obj','fbx','glb'))
