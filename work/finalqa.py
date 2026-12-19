from framing import *
lc=bpy.context.view_layer.layer_collection.children['Studio | Preview']
lc.hide_viewport=False
bpy.context.view_layer.update()
pts=positions()
studio.views.update({
 'three':orbit(45.,19.5,24.3,1.735),
 'rear3':orbit(-135.,18.9,24.6,1.66),
 'under':orbit(47.,-23.,25.4,1.74),
 'mouth':((-3.287,-.94,1.291),(.06,0,1.514),0,1.56,60),
 'nose':((-3.019,-5.852,2.87),(.599,0,1.739),0,1.844,37),
 'seat':((3.386,-1.746,3.972),(3.181,0,2.124),0,1.22,49),
 'end':((15.925,-.487,2.126),(11.93,0,1.746),0,1.51,67)
})
bg=sc.world.node_tree.nodes['Background']
for link in tuple(bg.inputs['Color'].links):sc.world.node_tree.links.remove(link)
bg.inputs['Color'].default_value=(.468,.564,.7,1)
old=studio.setview
def setview(n,w):
 sc.camera.data.shift_x=0;sc.camera.data.shift_y=0
 old(n,w)
 bpy.data.objects['Infinite sweep'].hide_render=True
 sc.cycles.adaptive_threshold=.024;sc.cycles.adaptive_min_samples=5
 sc.view_settings.exposure=-.32
 bg.inputs['Strength'].default_value=.56
 if n in ['side','right','top','bottom','front','rear','three','rear3','under']:
  fit(sc,pts,.913,.891)
 if n in ['bottom','under','interior','main','undercarriage','nozzle','end','seat','chair','mouth']:
  bg.inputs['Strength'].default_value=.79
  sc.view_settings.exposure=.045
 if n in ['interior','chair','seat']:
  for o in bpy.data.collections['Canopy'].objects:
   if o.name.startswith(('02A','02C')):o.hide_render=True
  sc.view_settings.exposure=.56
 bpy.context.view_layer.update()
studio.setview=setview
