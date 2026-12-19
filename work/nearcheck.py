from framing import *
bpy.context.view_layer.layer_collection.children['Studio | Preview'].hide_viewport=False
bpy.context.view_layer.update()
studio.views.update({
'windpan':((1.371,-1.049,2.922),(1.992,-.024,2.412),0,1.72,51),
'pedals':((3.018,.001,1.976),(2.325,0,1.667),0,1.51,28),
'hoodup':((1.98,-.12,3.54),(2.014,0,2.347),0,1.302,50),
'package':((12.765,-.891,2.807),(11.806,-.061,2.239),0,1.68,49),
'yaw':((7.17,-1.804,3.401),(8.894,-.087,2.373),0,1.75,61),
'strake':((8.584,-.56,4.01),(8.719,0,2.35),0,1.78,39),
'foot':((2.07,-1.267,1.208),(1.201,-.236,1.172),0,1.78,41),
'column':((2.608,-.055,2.702),(2.791,.003,1.764),0,1.35,33)
})
old=studio.setview
def setview(n,w):
 sc.camera.data.shift_x=0;sc.camera.data.shift_y=0
 old(n,w)
 sc.cycles.adaptive_threshold=.021;sc.cycles.adaptive_min_samples=6
 sc.view_settings.exposure=-.36
 if n in ['pedals','column','hoodup']:
  sc.view_settings.exposure=.13
  if n in ['pedals','column']:
   for o in bpy.data.collections['Canopy'].objects:
    if o.name.startswith(('02A','02C')):o.hide_render=True
  if n=='hoodup':sc.camera.rotation_euler.rotate_axis('Z',1.57)
 bpy.context.view_layer.update()
studio.setview=setview
