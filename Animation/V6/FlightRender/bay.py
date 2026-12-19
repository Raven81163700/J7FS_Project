"""V3 retraction pass. Apply once to the saved V2.1 rig, in aircraft coordinates."""
import bpy,numpy as np
from mechanics import _keys,V
def refit():
 s=bpy.context.scene
 s.frame_set(1)
 db=bpy.data.objects
 gear=db['Landing_Gear']
 def part(n,suffix=''):
  return next(k for k in gear.children_recursive if k.type=='MESH' and k.name.startswith(str(n)+' |') and suffix in k.name)
 def coords(o,fn):
  M=np.array(db['J7FS'].matrix_world.inverted()@o.matrix_world)
  a=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',a.ravel())
  p=a@M[:3,:3].T+M[:3,3]
  fn(*p.T)
  a[:]=(p-M[:3,3])@np.linalg.inv(M[:3,:3]).T
  o.data.vertices.foreach_set('co',a.ravel());o.data.update()
 def reset(o,path,idx,vals):
  a=o.animation_data.action
  for fc in list(a.fcurves):
   if fc.data_path==path and fc.array_index==idx:a.fcurves.remove(fc)
  _keys(o,path,vals,idx)
 # Deepen forward gear recess. Shorten steering jack attachment on the nose beam.
 def ceiling(x,y,z):
  z[:]+=.219*np.clip((z-1.2)/.25,0,1)
 for k in ['03',16]:coords(part(k),ceiling)
 def steer(x,y,z):
  x[:]=np.where(x<1.76,1.76+(x-1.76)*.187,x)
 coords(part(13),steer)
 for sign,side in [(1,'.R'),(-1,'.L')]:
  def spar(x,y,z):
   z[:]-=.026*np.clip((z-1.46)/.23,0,1)
   y[:]+=sign*.111*np.clip((.45-abs(y))/.095,0,1)*np.clip((z-1.16)/.035,0,1)
   z[:]+= .045*np.clip((1.22-z)/.19,0,1)
  coords(part(28,side),spar)
  # Crank the top lug inboard below the upper skin. Route hoses down the outer face.
  def brace(x,y,z):
   z[:]-=.168*np.clip((z-1.32)/.36,0,1)
  coords(part(22,side),brace)
  def hose(x,y,z):
   y[:]+=sign*np.maximum(0,1.446-abs(y))*np.clip((z-.94)/.36,0,1)
  coords(part(23,side),hose)
  def oleo(x,y,z):
   t=np.clip((z-.4)/.9,0,1)
   y[:]=sign*(np.where(abs(y)>1.54,1.54+(abs(y)-1.54)*.69,abs(y))+np.maximum(0,1.46-abs(y))*t)
  for k in [21,23]:coords(part(k,side),oleo)
  ram=db['Main drag link • collapse'+side]
  reset(ram,'scale',1,[(22.64,1),(22.88,.68),(23.12,.30),(23.36,.14),(23.92,.085),(24.92,.071)])
  # Allow the leg to seat higher in the bay while rotating the shield on its own pivot.
  m=db['Main undercarriage • fold'+side]
  reset(m,'location',2,[(22.76,1.548),(23.85,1.538),(24.94,1.584)])
  sh=db['Trailing shield • stow'+side]
  from mechanics import _empty
  mount=_empty('Shield guide'+side,m,sh.users_collection[0],(0,0,0))
  sh.parent=mount
  reset(sh,'rotation_euler',2,[(22.91,0),(23.65,.36*sign),(24.6,.50*sign),(25.02,.51*sign)])
  _keys(mount,'scale',[(22.91,1),(23.87,.63),(24.95,.273)],1)
  _keys(mount,'location',[(22.91,0),(23.86,.038*sign),(24.99,-.026*sign)],1)
  # Shorter reach on the inner actuator, keeping the hinge on the clamshell.
  hinge=db['Door actuator'+side]
  reset(hinge,'scale',1,[(24.05,1),(24.61,.37),(25.07,.088),(25.75,.075)])
  door=db['Inboard fairing'+side]
  reset(door,'location',2,[(24.30,1.439),(25.78,1.59)])
  reset(door,'rotation_euler',0,[(22.62,0),(22.9,sign*.096),(24.43,sign*.096),(25.37,-sign*.75),(25.84,-sign*1.127)])
  reset(db['Nose petal'+side],'location',1,[(24.02,sign*.224),(24.97,sign*.239)])
 s.frame_set(1)
