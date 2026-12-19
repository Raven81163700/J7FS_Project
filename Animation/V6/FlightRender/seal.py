"""Contour the door skins to the existing flanges and coordinate the slide rails."""
import bpy,numpy as np
from mechanics import _keys
def upgrade():
 db=bpy.data.objects;s=bpy.context.scene
 s.frame_set(1)
 root=db['J7FS'];gear=db['Landing_Gear']
 def edit(o,func):
  mat=np.array(root.matrix_world.inverted()@o.matrix_world)
  x=np.empty((len(o.data.vertices),3),'f')
  o.data.vertices.foreach_get('co',x.ravel())
  p=x@mat[:3,:3].T+mat[:3,3]
  func(*p.T)
  x[:]=(p-mat[:3,3])@np.linalg.inv(mat[:3,:3]).T
  o.data.vertices.foreach_set('co',x.ravel());o.data.update()
 for sign,side in [(1,'.R'),(-1,'.L')]:
  def part(k):return next(o for o in gear.children_recursive if o.type=='MESH' and o.name.startswith(str(k)+' |') and side in o.name)
  def nose(x,y,z,shell):
   # Reconstruct both sheet layers in the flush position, then undo the hinge angle.
   t=np.clip((x-.35)/1.672,0,1)
   w=.213+.089*(1-t)**1.72
   u=np.arange(len(x))%13/12 if shell else np.clip((1.074-z)/.165,.08,.94)
   h=.003+(w-.003)*(1-u)
   thick=np.where(np.arange(len(x))<520,0,.009) if shell else .024+.23*(abs(y)-w-.081)
   if not shell:thick=np.clip(thick,.017,.042)+np.clip(z-1.06,0,.087)*.75
   height=1.022-.024*t+(.061+.011*t)*(1-u)**1.97+thick
   a=np.deg2rad(128.)
   y[:]=sign*(.224+np.cos(a)*(h-.239)-np.sin(a)*(height-1.074))
   z[:]=1.074+np.sin(a)*(h-.239)+np.cos(a)*(height-1.074)
  edit(part(14),lambda x,y,z:nose(x,y,z,True));edit(part(15),lambda x,y,z:nose(x,y,z,False))
  def pipe(x,y,z):
   # Replace centre-crossing pipe runs with an inner keel-side manifold.
   k=(abs(y)<.5)&(x>5.389)&(x<6.65)&(z<1.57)
   y[k]=sign*(.067+.139*abs(y[k]))
  edit(part(28),pipe)
  def anchors(x,y,z):
   y[:]+=sign*np.clip((.81-abs(y)),0,.165)*np.clip((z-1.11)/.24,0,1)
  edit(part(22),anchors)
  guide=db['Shield guide'+side]
  _keys(guide,'location',[(23.68,0),(24.31,.089),(24.81,0)],2)
  # Lead the inboard motion with carriage travel, leaving the aft lip clear.
  ctrl=db['Main undercarriage • fold'+side]
  ctrl.animation_data.action.fcurves.remove(ctrl.animation_data.action.fcurves.find('location',index=0))
  _keys(ctrl,'location',[(22.76,6.91),(23.19,6.855),(23.92,6.57),(24.23,6.55),(24.64,6.65),(25.03,6.65)],0)
  plate=db['Bay | sliding lower skin'+side]
  outer=part(26);inside=part(27)
  # Both reinforcements move with the same panel, keeping their stand-off through the full sweep.
  for o in [outer,inside]:
   a=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',a.ravel())
   m=np.array(root.matrix_world.inverted()@o.matrix_world)
   x,y,z=(a@m[:3,:3].T+m[:3,3]).T
   y=abs(y);f=np.clip((z-.60)/.84,0,1)
   ang=np.deg2rad(20+50*f)
   offset=.016+(1.08-y)*.026 if o==outer else .033+(1.08-y)*.038
   a[:]=np.stack([x-6,sign*((.66-offset)*np.sin(ang)-1.136),.164-(.66-offset)*np.cos(ang)],1)
   o.parent=plate;o.matrix_parent_inverse.identity()
   o.location=(0,0,0);o.rotation_euler=(0,0,0);o.scale=(1,1,1)
   o.data.vertices.foreach_set('co',a.ravel());o.data.update()
  for key in ['Inboard fairing','Door actuator']:
   ctrl=db[key+side]
   if not ctrl.children:db.remove(ctrl,do_unlink=True)
  plate.animation_data_clear()
  _keys(plate,'location',[(22.51,(6,sign*.969,1.626)),(23.41,(5.127,sign*.997,1.608)),(24.91,(5.127,sign*.997,1.608)),(25.56,(6,sign*1.124,1.456)),(25.94,(6,sign*1.136,1.45))])
  _keys(plate,'rotation_euler',[(22.5,sign*1.021),(23.06,sign*1.13),(24.93,sign*1.13),(25.55,sign*.179),(25.94,0)],0)
  # A stepped extension at the front of the leg slot admits the brace and trunnion.
  import bmesh
  wing=next(o for o in root.children_recursive if o.name.startswith('01 | Delta') and side in o.name)
  bm=bmesh.new();bm.from_mesh(wing.data)
  M=root.matrix_world.inverted()@wing.matrix_world
  cut=[]
  for face in bm.faces:
   x,y,z=M@face.calc_center_median()
   y=abs(y)
   if z<1.565 and ((6.00<x<6.616 and 1.131<y<1.704) or (5.37<x<6.68 and y<.55)):
    cut.append(face)
  bmesh.ops.delete(bm,geom=cut,context='FACES')
  bm.to_mesh(wing.data);bm.free();wing.data.update()
  rail=db['Bay | shutter'+side]
  from mechanics import _Batch
  hatch=_Batch((6.939,1.166*sign,1.464))
  hatch.box('ivory',(6.295,1.416*sign,1.463),(.666,.598,.015))
  hatch.finish(rail.users_collection[0],rail,{'ivory':db['Bay | leg shutter'+side+' • white'].data.materials[0]},'Bay | trunnion panel'+side)
  for panel in rail.children:
   if 'trunnion' in panel.name:continue
   for vert in panel.data.vertices:
    vert.co.y=sign*(abs(vert.co.y+1.166*sign)*.892+.182-1.166)
   panel.data.update()
  rail.animation_data_clear()
  _keys(rail,'location',[(25.03,(8.261,1.166*sign,1.474)),(25.38,(7.692,1.166*sign,1.466)),(25.68,(6.981,1.166*sign,1.459)),(25.84,(6.939,1.166*sign,1.462)),(25.94,(6.939,1.166*sign,1.464))])
 s.frame_set(1)
