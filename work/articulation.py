import bpy,sys
from toolkit import *
def realign(o,pivot,rotation=None):
 W=o.matrix_world.copy()
 N=Matrix.Translation(V(pivot))
 if rotation is not None:N=N@rotation.to_matrix().to_4x4()
 o.data.transform(N.inverted()@W);o.matrix_world=N;o.data.update()
def frame(name,g,xyz):
 p=empty(name,g,pivots[g],xyz)
 p.empty_display_type='PLAIN_AXES';p.empty_display_size=.096
 p['Display']='Editable origin, resting pose'
 return p
def attach(o,p):
 W=o.matrix_world.copy();o.parent=p;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=p.matrix_world.inverted()@W
def build():
 bpy.context.view_layer.update()
 # Module origins, geared to the photographed parked attitude
 for g in groups:
  for o in collections[g].objects:
   if o.type=='MESH' and o.location.length<.26:
    centre=sum((V(p) for p in o.bound_box),V())/8
    realign(o,o.matrix_world@centre)
 bpy.context.view_layer.update()
 for s in SIDES:
  for name,a,y in [('Landing flap',False,.72),('Aileron',True,1.98)]:
   def pt(y):return V(wing(s*y,wing_hinge(y,a),0))
   start=pt(y);ax=s*(pt(y+.9)-start).normalized()
   ob=bpy.data.objects[name+side_name(s)]
   realign(ob,start,ey.rotation_difference(ax));ob['Hinge']='Local Y • spanwise'
  ob=bpy.data.objects['Stabilator'+side_name(s)]
  ob['Hinge']='Local Y • all moving stabilator'
  bpy.context.view_layer.update()
  for label,parent in [('04 | Flap stencil','Landing flap'),('05 | Aileron stencil','Aileron'),('06 | Stabilator stencil','Stabilator'),('08 | Stabilator static wick','Stabilator')]:
   attach(bpy.data.objects[label+side_name(s)],bpy.data.objects[parent+side_name(s)])
 # Accurate local rudder axis even on the swept leading edge
 from polish import lift
 def rpt(z):
  x=rudder(z)
  return V((x,0,z+float(lift(x,z))))
 ob=next(o for o in collections['Control_Surfaces'].objects if o.name.startswith('Rudder'))
 realign(ob,rpt(2.392),ez.rotation_difference((rpt(3.814)-rpt(2.392)).normalized()))
 ob['Hinge']='Local Z • swept hinge line'
 bpy.context.view_layer.update()
 for lab,xyz in [('10 | Nose wheel',(2.004,0,.241)),('20 | Main wheel.L',(6.987,-1.353,.329)),('20 | Main wheel.R',(6.987,1.353,.329))]:
  p=frame(lab+' • axle','Landing_Gear',xyz)
  bpy.context.view_layer.update()
  for o in collections['Landing_Gear'].objects:
   if o.type=='MESH' and o.name.startswith(lab):attach(o,p)
 p=frame('Canopy • opening frame','Canopy',(3.692,0,2.804))
 p['Hinge']='Local Y • positive to raise the glazed hood for inspection'
 p.lock_rotation[0]=True;p.lock_rotation[2]=True
 bpy.context.view_layer.update()
 for o in collections['Canopy'].objects:
  if o.type=='MESH' and o.name.startswith(('02A','02C')):attach(o,p)
 bpy.context.view_layer.update()
