import bpy,sys
import numpy as np
from mathutils import Vector as V
from math import sin,cos,pi,radians
from pathlib import Path
def positions():
 arr=[]
 for ob in bpy.data.collections['J7FS'].all_objects:
  if ob.type!='MESH':continue
  xyz=np.empty(len(ob.data.vertices)*3,'f')
  ob.data.vertices.foreach_get('co',xyz)
  W=np.array(ob.matrix_world,dtype='f')
  arr.append(xyz.reshape(-1,3)@W[:3,:3].T+W[:3,3])
 return np.concatenate(arr)
def fit(sc,pts=None,fa=.90,fy=.81,rise=.0,offset=.0):
 cam=sc.camera
 if pts is None:pts=positions()
 R=np.array(cam.matrix_world,dtype='f')
 v=(pts-R[:3,3])@R[:3,:3]
 ratio=sc.render.resolution_y/sc.render.resolution_x
 if cam.data.type=='PERSP':
  vv=v[:,:2]/(-v[:,2:])
  mi=vv.min(axis=0);ma=vv.max(axis=0)
  lens=float(min(36*fa/(ma[0]-mi[0]),36*ratio*fy/(ma[1]-mi[1])))
  cam.data.lens=lens
  fc=lens/36.
 else:
  vv=v[:,:2];mi=vv.min(axis=0);ma=vv.max(axis=0)
  cam.data.ortho_scale=float(max((ma[0]-mi[0])/fa,(ma[1]-mi[1])/(fy*ratio)))
  fc=1/cam.data.ortho_scale
 mid=(ma+mi)*.5*fc
 cam.data.shift_x=float(mid[0])-offset
 cam.data.shift_y=float(mid[1])-rise*ratio
 print('Framing',np.round((ma-mi)*fc/[1,ratio],4),'shift',cam.data.shift_x,cam.data.shift_y)
 bpy.context.view_layer.update()
def orbit(az,el,dist=24.,aspect=1.79,ct=(5.28,0.,1.67)):
 a=radians(az);b=radians(el)
 p=V(ct)+dist*V((-cos(a)*cos(b),-sin(a)*cos(b),sin(b)))
 return tuple(p),ct,0.,aspect,60.
def hdri(sc,which='studio',energy=.47,turn=0):
 world=sc.world;N=world.node_tree.nodes;L=world.node_tree.links
 bg=N['Background']
 hdr=N.get('Softbox') or N.new('ShaderNodeTexEnvironment');hdr.name='Softbox';hdr.label='Reflectors';hdr.location=(-337,285)
 path=Path(bpy.utils.system_resource('DATAFILES'))/'studiolights/world'/(which+'.exr')
 im=bpy.data.images.load(str(path),check_existing=True)
 hdr.image=im
 L.new(hdr.outputs['Color'],bg.inputs['Color'])
 bg.inputs['Strength'].default_value=energy
 co=N.get('Environment Direction') or N.new('ShaderNodeTexCoord')
 co.name='Environment Direction';co.location=(-973,215)
 m=N.get('Hangar direction') or N.new('ShaderNodeMapping')
 m.name='Hangar direction';m.location=(-715,225)
 m.inputs['Rotation'].default_value[2]=radians(turn)
 L.new(co.outputs['Generated'],m.inputs['Vector']);L.new(m.outputs['Vector'],hdr.inputs['Vector'])
 return im
def target(o,loc,at):
 o.location=loc;o.rotation_euler=(V(at)-o.location).to_track_quat('-Z','Y').to_euler()
def lighting(sc,style=0):
 from toolkit import rgb
 def setting(name,w,size,factor,col,p,t):
  o=bpy.data.objects[name];target(o,p,t)
  o.data.energy=w;o.data.size=size;o.data.size_y=size*factor;o.data.color=col
 if style==0:return
 if style in [1,2,3,4]:
  setting('Key | north diffuser',1500,8.2,.49,(1.,.946,.85),(-3.3,-5.98,8.4),(3.27,0,1.64))
  setting('Rim | back strip',1810,11.4,.16,(.78,.885,1.),(6.1,6,6.72),(5.8,0,1.61))
  setting('Fill | leading edge',430,3.67,.61,(.92,.96,1.),(-6.5,2.26,3.47),(1.1,0,1.62))
  setting('Roof | wash',425,6.8,.76,(1.,.945,.85),(8.5,-2.7,10.),(8.,0,1.65))
  setting('Strip | tail',1300,7.5,.27,(.98,.924,.898),(11.56,-5.84,5.918),(8.2,0,1.58))
  ground='4b5765';rg=.55
  if style==1:hdri(sc,'studio',.46,97);exp=-.33
  if style==2:hdri(sc,'courtyard',.645,24);exp=-.335;ground='444950';rg=.66
  if style==3:hdri(sc,'forest',.58,237);exp=-.265;ground='585d64';rg=.72
  if style==4:hdri(sc,'interior',.38,213);exp=-.295;ground='414950';rg=.51
  sc.view_settings.exposure=exp
  bs=bpy.data.materials['Sweep'].node_tree.nodes['Principled BSDF']
  bs.inputs['Roughness'].default_value=rg
  bs.inputs['Base Color'].default_value=(*rgb(ground),1)
