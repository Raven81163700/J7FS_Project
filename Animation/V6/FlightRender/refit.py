"""Build the flight mesh from the private J8F_Project exchange OBJ. For use on the V3 scene."""
import bpy,bmesh,sys,math,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage,patrol
def close(o):
 # Extract the exact rim after conversion to Z-up. Fit the belly curve to the opening.
 bm=bmesh.new();bm.from_mesh(o.data)
 front=o.name=='Forebody'
 E=[e for e in bm.edges if e.is_boundary and (not front or all(v.co.z<1.65 and v.co.x<-3.7 for v in e.verts))]
 assert len(E)==(78 if front else 54)
 vs=[E[0].verts[0]]
 while E:
  e=next(e for e in E if vs[-1] in e.verts)
  vs.append(e.other_vert(vs[-1]));E.remove(e)
 p=np.array([tuple(v.co) for v in vs[:-1]])
 bm.free()
 if np.cross(p,np.roll(p,-1,axis=0)).sum(axis=0)[2]>0:p=p[::-1]
 center=p.mean(0);center[2]-=.046 if front else .008
 points=[center];faces=[];n=len(p)
 for k in range(1,7):
  u=k/6; ring=center+(p-center)*u;ring[:,2]-=u*(1-u)*(.061 if front else .006)
  for i,q in enumerate(ring):
   a=1+(k-1)*n+i;b=1+(k-1)*n+(i+1)%n
   faces.append((0,a,b) if k==1 else (a-n,a,b,b-n));points.append(q)
 m=bpy.data.meshes.new('J8F / closed door');m.from_pydata(points,[],faces);m.update()
 for p in m.polygons:p.use_smooth=True
 m.materials.append(bpy.data.materials['J8F_Closure'])
 return stage.add('Sealed • '+o.name,m,bpy.context.scene.collection)
def adapt(path):
 scene=bpy.context.scene
 assert hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='fda0cb3ac58a5fd1b0048993ba12c9db6410d0d85e07f4e422cb7073e2442895'
 before=set(bpy.data.images)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.wm.obj_import(filepath=str(path.resolve()))
 parts=list(bpy.context.selected_objects);assert len(parts)==194
 bpy.data.materials.new('J8F_Closure')
 keep=[];off=Matrix.Translation((5.4,0,-2.326))
 for o in parts:
  if o.data.materials[0].name=='J8F_Gear' or o.name.startswith('Wing_well'):
   bpy.data.objects.remove(o,do_unlink=True);continue
  o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
  if o.name=='Forebody' or o.name.startswith('Mainplane.'):keep.append(close(o))
  if 'Folded' in o.name:
   for v in o.data.vertices:
    x,y,z=v.co;hinge=1.516+(x-4.75)*.065
    v.co=(x,(z-hinge)*.64,hinge-y-.098*y)
  keep.append(o)
 for o in keep:
  o.data.transform(off);o.select_set(True)
 bpy.context.view_layer.objects.active=bpy.data.objects['Forebody']
 bpy.ops.object.join()
 master=bpy.context.object;master.data.name='J8F | Flight'
 for m in master.data.materials:
  m.use_nodes=True;m.node_tree.nodes.clear()
  n=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled');out=m.node_tree.nodes.new('ShaderNodeOutputMaterial')
  out.location=(350,0);m.node_tree.links.new(n.outputs[0],out.inputs[0])
  c={'J8F_Cabin':.034,'J8F_Trim':.23,'J8F_Glass':.08,'J8F_Hotmetal':.085}.get(m.name,.44)
  n.inputs['Base Color'].default_value=(c*.92,c,c*1.05,1)
  if m.name=='J8F_Glass':n.inputs['Alpha'].default_value=.41
 for im in set(bpy.data.images)-before:bpy.data.images.remove(im)
 mesh=master.data
 print('Flight',master.dimensions[:],len(mesh.polygons),[m.name for m in mesh.materials])
 assert abs(master.dimensions.x-21.52)<.01 and abs(master.dimensions.y-9.34)<.01
 # Use the detailed shared mesh for near passes. A second shared mesh handles small silhouettes.
 mod=master.modifiers.new('Distant','DECIMATE');mod.ratio=.112;mod.use_collapse_triangulate=True
 ob=master.evaluated_get(bpy.context.evaluated_depsgraph_get())
 far=bpy.data.meshes.new_from_object(ob);far.name='J8F | Distance';far.use_fake_user=True
 print('LOD',len(far.polygons))
 bpy.data.objects.remove(master,do_unlink=True)
 c=stage.collection('07   /   歼-8F   •   SECTION')
 wing=stage.add('J8F | Cover',mesh,c)
 stage.animate(wing,patrol.pose,range(577,1756,3),False);stage.linear(wing)
 wing.hide_render=True;wing.hide_set(True)
 for o in scene.objects:
  if o==wing or patrol.choose(o):
   o.data=mesh;o['airframe']='J8F'
  elif o.name.startswith(('Interceptor ','High ')):o['airframe']='Delta'
 print('J8F',sum(o.get('airframe')=='J8F' for o in scene.objects))
 scene['J8F source']='https://github.com/Raven81163700/J8F_Project / 5a41459d0edf619580431098f05b5a07a13f84d9 / Exports/OBJ/J8F.obj'
def repack(folder):
 for p in folder.glob('*.png'):
  im=bpy.data.images[p.name];data=p.read_bytes()
  im.pack(data=data,data_len=len(data))
  assert im.packed_file.data==data
