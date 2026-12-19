import bpy,sys,os
from pathlib import Path
from mathutils import Matrix
from combat import *
import mechanics,airbase
SCE=bpy.context.scene
def collection(label):
 c=bpy.data.collections.new(label); SCE.collection.children.link(c)
 return c
def add(name,data,c):
 o=bpy.data.objects.new(name,data);c.objects.link(o);return o
def animate(o,fn,frames,scale=True):
 if o.type=='MESH':o['set']=True
 o.rotation_mode='QUATERNION'
 last=None
 for f in frames:
  m=Matrix(fn((f-1)/24))
  l,q,s=m.decompose()
  if last and q.dot(last)<0:q.negate()
  last=q.copy();o.location=l;o.rotation_quaternion=q
  o.keyframe_insert('location',frame=f)
  o.keyframe_insert('rotation_quaternion',frame=f)
  if scale:o.scale=s;o.keyframe_insert('scale',frame=f)
def mesh_geo(name,fn,c,ground=False):
 points=[];colors=[]
 def tri(a,b,d,col):
  points.extend([a,b,d]);colors.append(col[:3]+(col[3] if len(col)>3 else 0.,) if isinstance(col,tuple) else (*col[:3],col[3] if len(col)>3 else 0.))
 res=fn(tri)
 if ground:
  for i in range(-10,10):
   for j in range(-10,10):
    x=i*1750;y=j*1750
    a,b,d,e=[(x+u*1750,y+w*1750,-.05) for u,w in ((0,0),(1,0),(1,1),(0,1))]
    tri(a,b,d,(73,67,58));tri(a,d,e,(73,67,58))
 N=len(points);mesh=bpy.data.meshes.new(name)
 mesh.vertices.add(N);mesh.vertices.foreach_set('co',np.array(points,'f').reshape(-1))
 mesh.loops.add(N);mesh.loops.foreach_set('vertex_index',np.arange(N,dtype='i'))
 mesh.polygons.add(N//3);mesh.polygons.foreach_set('loop_start',np.arange(0,N,3,dtype='i'))
 mesh.update(calc_edges=True)
 colors=np.array(colors,'f');colors[:,:3]=(colors[:,:3]/255.)**2.2
 colors[:,3]=colors[:,3]/32.
 col=mesh.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='CORNER')
 col.data.foreach_set('color',colors.repeat(3,axis=0).reshape(-1))
 m=bpy.data.materials.new(name+' / Patina');m.use_nodes=True
 nodes=m.node_tree.nodes;links=m.node_tree.links
 attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='Paint';attr.location=(-560,220)
 bs=nodes.get('Principled BSDF')
 mul=nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=32;mul.location=(-330,-80)
 links.new(attr.outputs[0],bs.inputs['Base Color']);links.new(attr.outputs[0],bs.inputs['Emission Color'])
 links.new(attr.outputs[1],mul.inputs[0]);links.new(mul.outputs[0],bs.inputs['Emission Strength'])
 mesh.materials.append(m);o=add(name,mesh,c);o['set']=True
 return o,res
def linear(ob):
 if ob.animation_data and ob.animation_data.action:
  for fc in ob.animation_data.action.fcurves:
   for p in fc.keyframe_points:p.interpolation='LINEAR'
def create():
 for o in list(bpy.data.collections['Studio | Preview'].objects):bpy.data.objects.remove(o,do_unlink=True)
 SCE.frame_start=1;SCE.frame_end=1152
 R=SCE.render;R.fps=24;R.fps_base=1.;R.resolution_x=1920;R.resolution_y=1080;R.resolution_percentage=100
 R.engine='CYCLES';SCE.cycles.samples=5;SCE.cycles.use_denoising=True
 R.image_settings.file_format='PNG';R.filepath='//frames/139_'
 SCE.render.use_motion_blur=True;SCE.render.motion_blur_shutter=.32
 mechanics.rig()
 plane=bpy.data.objects['J7FS'];animate(plane,aircraft,range(1,1154,2),False);linear(plane)
 env=collection('01   /   AIR STATION      •      机场')
 fleet=collection('02   /   INTERCEPTION      •      编队')
 alien=collection('03   /   INCURSION      •      入侵舰群')
 cams=collection('04   /   DIRECTOR      •      主摄影机')
 ap,fires=mesh_geo('Hardened airfield',airbase.build,env,True)
 SCE['fires']=np.array(fires,dtype=float).reshape(-1).tolist()
 fighter,_=mesh_geo('Interceptor 01',wingman,fleet)
 for i in range(44):
  o=fighter if not i else add('Interceptor %02d'%(i+1),fighter.data,fleet)
  animate(o,lambda t:escort(i,t),sorted(set(range(1,1154,4))|{711,712,713,714,715,716,923,924,925,926,927,928}))
  linear(o)
 import formation
 formation.attach_gear(mesh_geo,add,animate,linear,fleet)
 flak=collection('02B  /   BATTERIES      •      拦截弹与发射阵位')
 for i,path in enumerate(sams):
  a,b,p,q,k,j=path
  rack,_=mesh_geo('Rail %02d'%(i+1),lambda tri:build_launcher(tri,path),flak)
  missile,_=mesh_geo('SAM %02d'%(i+1),lambda tri:build_missile(tri,k),flak)
  missile['ignition']=a;missile['burst']=a+b
  animate(missile,lambda t:missile_matrix(path,t),[1,*range(int(a*24),int((a+b)*24)+6),1153])
  linear(missile)
 try:
  import vessel as invasion
  base,_=mesh_geo('Harvester 01',invasion.build,alien)
  for i in range(len(ships)):
   o=base if i==0 else add('Harvester %02d'%(i+1),base.data,alien)
   animate(o,lambda t:vessel(i,t),range(1,1154,48))
 except ImportError:pass
 camera=add('139  |  Flight unit',bpy.data.cameras.new('Anamorphic • 36 mm gate'),cams)
 SCE.camera=camera;camera.data.clip_start=.26;camera.data.clip_end=30000
 camera.data.sensor_width=36;camera.data.sensor_fit='HORIZONTAL'
 animate(camera,lambda t:lens(t)[0],range(1,1153),False);linear(camera)
 for f in range(1,1153):
  camera.data.lens=lens((f-1)/24)[1];camera.data.keyframe_insert('lens',frame=f)
 linear(camera.data)
 SCE.timeline_markers.clear()
 for t,label in sorted(cuts+[(.83,'首发'),(6.10,'拦截'),(12.88,'开加力'),(21.9,'离地'),(22.32,'近掠'),(25.4,'抛离'),(29.6,'僚机受击'),(44.8,'云顶')]):
  SCE.timeline_markers.new(label,frame=round(1+t*24))
 for ob in (camera,camera.data):
  for fc in ob.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    if int(k.co.x) in [round(a*24) for a,b in cuts]:k.interpolation='CONSTANT'
 SCE.frame_set(1)
 SCE.frame_set(515)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    a=area.spaces.active;a.clip_end=32000;a.clip_start=.22;a.region_3d.view_perspective='CAMERA';a.overlay.show_overlays=False
    a.shading.color_type='MATERIAL'
 print('Built flight',len(bpy.data.objects),len(fires),flush=True)


def camera_wing(tri):
 # A separate unmarked wing, sampled from original topology. Hero is untouched.
 for o in bpy.data.objects['Right_Wing'].children_recursive:
  if o.type!='MESH' or not o.name.startswith(('02 |','03 |','05 |','06 |')):continue
  geo=o.data
  geo.calc_loop_triangles()
  pts=[o.matrix_world@x.co for x in geo.vertices]
  for face in geo.loop_triangles:
   a,b,c=[pts[i] for i in face.vertices]
   p=(a+b+c)/3
   k=(107,118,119)
   if p.y>3.46:k=(94,43,34)
   elif p.y>3.35:k=(207,177,136)
   elif p.z<1.52:k=(82,92,93)
   if o.name.startswith('06 |'):k=(67,73,77)
   tri(a,b,c,k)
