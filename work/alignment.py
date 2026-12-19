import json,math
from math import sin,cos
from mathutils import Vector,Euler
d,az,el,roll,u,vco,f=json.load(open(here/'register.json'))
n=Vector((sin(az)*cos(el),cos(az)*cos(el),-sin(el)))
p=Vector((5.29,0.,1.715))
old=studio.setview
studio.views['align']=(p-d*n,p,0.,2000/560,f*36/2000.)
def setview(vname,w=2000):
 old(vname,w)
 ob=sc.camera
 ob.rotation_euler.rotate_axis('Z',-roll)
 ob.data.shift_x=(1000-u)/2000
 ob.data.shift_y=(vco-760)/2000
 bpy.data.objects['Infinite sweep'].hide_render=True
 bpy.context.view_layer.update()
studio.setview=setview
