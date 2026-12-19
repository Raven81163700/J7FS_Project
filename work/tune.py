from portrait import *
import studio
def preview(sc,choice=0):
 lights(sc,6)
 if choice==1:
  # Wide low fill for the undercarriage, and a slim reflection on the glazing.
  studio.lamp('Bounce | apron',(-1.47,-6.601,1.67),(4.79,-.004,1.21),230,5.8,(.898,.943,1.),.354)
  sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.377
  sc.view_settings.exposure=-.481
 elif choice==2:
  studio.lamp('Bounce | apron',(-.47,-5.865,1.78),(4.79,-.004,1.21),204,6.8,(.923,.948,1.),.379)
  sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.358
  sc.view_settings.exposure=-.44
  sc.view_settings.look='AgX - Medium High Contrast'
  bs=bpy.data.materials['Sweep'].node_tree.nodes['Principled BSDF']
  bs.inputs['Base Color'].default_value=(*rgb('505c67'),1)
  bs.inputs['Roughness'].default_value=.549
  bpy.data.objects['Strip | tail'].data.energy=944
  bpy.data.objects['Key | north diffuser'].data.energy=1522
 elif choice==3:
  studio.lamp('Bounce | apron',(-1.884,-5.702,1.24),(3.79,-.004,1.11),141,4.8,(.92,.934,1.),.278)
  sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.393
  sc.view_settings.exposure=-.328
  sc.view_settings.look='AgX - Medium High Contrast'
  bs=bpy.data.materials['Sweep'].node_tree.nodes['Principled BSDF']
  bs.inputs['Base Color'].default_value=(*rgb('5a626b'),1)
  bs.inputs['Roughness'].default_value=.678
  bpy.data.objects['Strip | tail'].data.energy=1022
  bpy.data.objects['Key | north diffuser'].data.energy=1499
def cam(sc,a=(47.63,21.34,25.50,1.818182),w=5120):
 studio.views['hero']=orbit(*a)
 studio.setview('hero',w)
 fit(sc,positions(),.894,.812,.005,0.)
