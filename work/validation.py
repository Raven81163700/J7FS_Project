import bpy,bmesh,sys,os,json,time
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from collections import Counter
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import studio,framing,toolkit,exchange
a=sys.argv[sys.argv.index('--')+1:]
mode=a[0];ext=a[1]
out=here/'qa'/('export_'+mode)
if mode=='final':out=exchange.final_dir
if mode=='delivery':out=here.parent/'outputs'/'Persistent'/'Deliverables'
src=out/('J7FS.'+ext)
if ext=='blend':
 bpy.ops.wm.open_mainfile(filepath=str(src))
 objs=list(bpy.data.collections['J7FS'].all_objects)
else:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 if ext=='obj':bpy.ops.wm.obj_import(filepath=str(src),validate_meshes=True,use_split_objects=True)
 if ext=='fbx':bpy.ops.import_scene.fbx(filepath=str(src),use_manual_orientation=False,use_custom_normals=True,use_image_search=False,use_anim=False)
 if ext=='glb':bpy.ops.import_scene.gltf(filepath=str(src),import_pack_images=True,merge_vertices=False,import_shading='NORMALS')
 objs=list(bpy.context.scene.objects)
sc=bpy.context.scene
mesh=[o for o in objs if o.type=='MESH']
mat=set(m for o in mesh for m in o.data.materials if m)
im={node.image for m in mat if m.use_nodes for node in m.node_tree.nodes if node.type=='TEX_IMAGE' and node.image}
missing=[p.name for p in im if not (p.packed_file or os.path.isfile(bpy.path.abspath(p.filepath))) or not p.size[0]]
packed=sum(1 for p in im if p.packed_file)
loose=0;verts=0;faces=0;tris=0;uv=0;bad=0;invalid=0;bounds=[];clouds=[]
for o in mesh:
 me=o.data
 verts+=len(me.vertices);faces+=len(me.polygons);tris+=len(me.loop_triangles)
 if me.uv_layers:uv+=1
 xyz=np.empty(len(me.vertices)*3,'f')
 me.vertices.foreach_get('co',xyz)
 W=np.array(o.matrix_world,dtype='f')
 xyzw=xyz.reshape(-1,3)@W[:3,:3].T+W[:3,3]
 clouds.append(xyzw)
 if not np.all(np.isfinite(xyzw)):invalid+=1
 bounds+= [xyzw.min(axis=0),xyzw.max(axis=0)]
 if len(me.polygons)==0:loose+=1
 if not o.data.materials:bad+=1
np.save(here/'logs'/(mode+'_'+ext+'_world.npy'),np.concatenate(clouds))
par=sum(1 for o in mesh if o.parent)
extent=np.round(np.max(bounds,axis=0)-np.min(bounds,axis=0),6)
ma={m.name:len([n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']) for m in mat if m.use_nodes}
glass={m.name:m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value for m in mat if 'glass' in m.name.lower() and m.node_tree.nodes.get('Principled BSDF')}
summary=dict(name=src.name,filesize=src.stat().st_size,meshes=len(mesh),parents=par,vertices=verts,faces=faces,triangles=tris,uv=uv,mats=len(mat),images=len(im),packed=packed,unused=loose,nomat=bad,invalid=invalid,missing=missing,extents=[float(i) for i in extent],alpha=glass,textured={k:v for k,v in ma.items() if v})
print('VALIDATION',json.dumps(summary,ensure_ascii=False),flush=True)
json.dump(summary,open(here/'logs'/(mode+'_'+ext+'.json'),'w',encoding='utf-8'),indent=2,ensure_ascii=False)
if ext=='blend':
 print('Packed world',[(node.image.name, node.image.packed_file is not None) for node in sc.world.node_tree.nodes if node.type=='TEX_ENVIRONMENT'])
 print('Scene groups', [(c.name,len(c.objects)) for c in bpy.data.collections['J7FS'].children])
 assert all(p.packed_file for p in im)
if not len(mesh)>145 or missing or invalid or bad or loose or len(im)<10 or abs(extent[0]-15.45)>.3 or abs(extent[1]-7.17)>.03 or abs(extent[2]-3.94)>.15:
 raise RuntimeError('Investigate failed checks.')
if len(a)>=3:
 if ext!='blend':
  toolkit.scene=sc;toolkit.collections['Studio']=toolkit.new_collection('Preview')
  sc=studio.studio()
  import tune,finalize
  tune.preview(sc,finalize.STYLE)
  studio.views['valid']=framing.orbit(*finalize.SHOT)
  studio.setview('valid',int(a[2]))
  sc.camera.data.lens=63.00810623
  sc.camera.data.shift_x=-.02358646318
  sc.camera.data.shift_y=.02659157664
  sc.cycles.seed=139
  sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
  sc.cycles.filter_width=1.32
  sc.cycles.max_bounces=9
  sc.cycles.diffuse_bounces=4
  bpy.context.view_layer.update()
 else:
  sc.render.resolution_y=round(int(a[2])*sc.render.resolution_y/sc.render.resolution_x)
  sc.render.resolution_x=int(a[2])
 studio.gpu(sc)
 sc.cycles.samples=12;sc.cycles.adaptive_threshold=.021;sc.cycles.adaptive_min_samples=8;sc.render.filepath=str(here/'qa'/(mode+'_'+ext+'.png'))
 bpy.ops.render.render(write_still=True)
