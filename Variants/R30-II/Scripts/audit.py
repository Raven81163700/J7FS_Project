import bpy,hashlib,sys,json,math
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=Path(__file__).resolve().parents[1]
def arr(data,name,n=1,t='f'):
 a=np.empty(len(data)*n,dtype=t);data.foreach_get(name,a);return a.reshape(-1,n)
def snap(path):
 bpy.ops.wm.open_mainfile(filepath=str(path))
 objs={}
 for ob in bpy.data.collections['J7FS'].all_objects:
  h=hashlib.sha256();h.update(str((ob.parent.name if ob.parent else None,list(map(tuple,ob.matrix_world)),ob.hide_render)).encode())
  if ob.type=='MESH':
   me=ob.data
   h.update(str([m.name for m in me.materials]).encode())
   for a in [arr(me.vertices,'co',3),arr(me.loops,'vertex_index',1,'i'),arr(me.polygons,'material_index',1,'i'),arr(me.polygons,'loop_total',1,'i')]:h.update(a.tobytes())
   for uv in me.uv_layers:h.update(arr(uv.data,'uv',2).tobytes())
   if 'Pressure shell' in ob.name:
    skin=arr(me.vertices,'co',3);faces=arr(me.loops,'vertex_index',1,'i');uvs=arr(me.uv_layers.active.data,'uv',2)
  objs[ob.name]=h.hexdigest()
 imgs={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file}
 mats={m.name:[(n.name,n.type,[(p.name,str(tuple(p.default_value) if hasattr(p.default_value,'__len__') else p.default_value)) for p in n.inputs if hasattr(p,'default_value')]) for n in m.node_tree.nodes] for m in bpy.data.materials if m.use_nodes}
 return objs,imgs,mats,skin,faces,uvs
a,ia,ma,skin,f,u=snap(D/'Original'/'J7FS.blend')
b,ib,mb,skin2,f2,u2=snap(D/'Modeling'/'J7FS_139_R30.blend')
out=dict(version=bpy.app.version_string,stock=len(a),revision=len(b),unchanged=sum(a[k]==b.get(k) for k in a),changed=[k for k in a if a[k]!=b.get(k)],added=[k for k in b if k not in a],same_materials=ma==mb,packed_bitmaps=len(ia),same_bitmaps=ia==ib,skin_uv_equal=np.array_equal(u,u2),skin_topology_equal=np.array_equal(f,f2),changed_vertices=int(np.count_nonzero(np.linalg.norm(skin-skin2,axis=1)>0)),actions=len(bpy.data.actions),external_libraries=len(bpy.data.libraries))
c=bpy.data.collections['R30 | Wing root conversion']
dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
 m=o.data;return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons])
hits={};bad={};mirror={}
for o in c.all_objects:
 m=o.data;bad[o.name]=sum(p.area<1e-11 for p in m.polygons)
 if o.name.endswith('.L'):
  right=bpy.data.objects[o.name[:-1]+'R']
  mirror[o.name]=round(max(((o.matrix_world@v.co)*Vector((1,-1,1))-right.matrix_world@w.co).length for v,w in zip(m.vertices,right.data.vertices)),7)
 t=tree(o)
 for other in bpy.data.collections['J7FS'].all_objects:
  if other.type!='MESH' or other.name in c.all_objects or 'Pressure shell' in other.name:continue
  bb=np.array([list(other.matrix_world@Vector(pt)) for pt in other.bound_box])
  if bb[:,0].max()<2.31 or bb[:,0].min()>4.75 or bb[:,2].min()>1.35 or bb[:,2].max()<1:continue
  pairs=t.overlap(tree(other))
  if pairs:hits[o.name+' / '+other.name]=len(pairs)
out.update(unrelated_surface_intersections=hits,mirror_error_m=mirror,degenerate_faces=bad)
print(out,flush=True)
(D/'Documentation'/('Audit_'+str(bpy.app.version[1])+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
assert out['unchanged']==len(a)-3 and ia==ib and ma==mb and np.array_equal(f,f2) and np.array_equal(u,u2) and len(c.all_objects)==8
assert not hits and not any(bad.values()) and max(mirror.values())<1e-6
