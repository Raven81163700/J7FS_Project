import math
p=next(o for o in sc.objects if 'opening frame' in o.name)
p.rotation_euler[1]=math.radians(54)
studio.views['access']=((.678,-3.46,3.52),(2.856,0,2.856),0,1.38,45)
studio.views['pit']=((3.27,-.019,2.599),(2.46,0,2.211),0,1.48,24.7)
studio.views['open']=((-3.9,-8.1,3.85),(2.2,0,1.913),0.,1.8,45)
studio.views['look']=((2.005,-1.599,3.03),(3.184,0,2.234),0,1.4,45)
studio.views['scope']=((4.639,-3.418,3.738),(3.423,0,2.991),0.,1.3,65)
bpy.context.view_layer.update()
