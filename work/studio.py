from toolkit import *
import numpy as np
def aim(ob,target):
 ob.rotation_euler=(V(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,p,target,w,size,color,ratio=.78):
 data=bpy.data.lights.new(name,'AREA')
 data.energy=w;data.shape='RECTANGLE';data.size=size;data.size_y=size*ratio;data.color=color
 ob=link(bpy.data.objects.new(name,data),'Studio')
 ob.location=p;aim(ob,target);return ob
def studio():
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.render.film_transparent=False
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGB'
 sc.render.image_settings.color_depth='8'
 sc.render.image_settings.compression=20
 sc.cycles.samples=40
 sc.cycles.use_denoising=True
 sc.cycles.use_adaptive_sampling=True
 sc.cycles.adaptive_threshold=.026
 sc.cycles.max_bounces=8
 sc.cycles.transparent_max_bounces=16
 sc.cycles.diffuse_bounces=3
 sc.cycles.glossy_bounces=4
 sc.cycles.sample_clamp_indirect=5
 sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
 sc.view_settings.view_transform='AgX'
 sc.view_settings.look='AgX - Medium High Contrast'
 sc.view_settings.exposure=-.12
 w=bpy.data.worlds.new('Hangar skylight');sc.world=w
 w.use_nodes=True
 bg=w.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.52,.64,.81,1)
 bg.inputs['Strength'].default_value=.47
 mat('Sweep','596575',.04,.55)
 q=Mesh();q.grid([-180,180],[-180,180],lambda x,y:(x,y,-.004),'Sweep')
 ob=q.finish('Infinite sweep','Studio')
 lamp('Key | north diffuser',(-2.6,-6.5,10.1),(3.4,0,1.4),1600,8.0,(1,.938,.833),.58)
 lamp('Rim | back strip',(8.5,5,7.6),(6,0,1.46),2250,9,(.81,.902,1),.27)
 lamp('Fill | leading edge',(-5,2,4.65),(0,0,1.6),550,4.3,(.9,.94,1),.42)
 lamp('Roof | wash',(7.8,-2.4,11.75),(7.8,0,0),975,7.2,(1,.996,.95),.57)
 lamp('Strip | tail',(14.3,-4.2,5.2),(9.6,0,1.5),650,4.4,(1,.895,.793),.5)
 dat=bpy.data.cameras.new('Studio camera');ca=link(bpy.data.objects.new('Studio camera',dat),'Studio');sc.camera=ca
 dat.clip_start=.015;dat.clip_end=350;dat.sensor_width=36
 return sc
def gpu(sc):
 try:
  pref=bpy.context.preferences.addons['cycles'].preferences
  pref.compute_device_type='OPTIX'
  pref.refresh_devices()
  for d in pref.devices:d.use=(d.type=='OPTIX')
  if any(d.use for d in pref.devices):sc.cycles.device='GPU';print('Using Optix')
  else:sc.cycles.device='CPU'
 except Exception as e:print('CPU',e);sc.cycles.device='CPU'
# angle seen from aircraft, target, horizontal frame width, image aspect ratio or physical focal length
views={
 'side':((5.4,-45,1.925),(5.4,0,1.925),16.82,2.78,0),
 'right':((5.4,45,1.925),(5.4,0,1.925),16.82,2.78,0),
 'top':((5.4,0,46),(5.4,0,1.65),16.82,2.04,0),
 'bottom':((5.4,0,-46),(5.4,0,1.65),16.82,2.04,0),
 'front':((-40,0,1.917),(2,0,1.917),8.27,1.74,0),
 'rear':((48,0,1.917),(2,0,1.917),8.27,1.74,0),
 'three':((-12,-17,7.35),(4.92,0,1.61),0,1.84,63),
 'rear3':((20,17,8.2),(5.7,0,1.56),0,1.84,61),
 'under':((-5,-13,-5.1),(5,0,1.45),0,1.85,39),
 'nose':((-4.55,-5.4,3.17),(1.34,0,1.621),0,1.67,43),
 'mouth':((-3.16,-1.31,1.055),(.06,0,1.59),0,1.42,61),
 'canopy':((1.56,-3.8,3.5),(2.92,0,2.347),0,1.84,47),
 'interior':((3.182,-.029,2.497),(2.459,0,2.125),0,1.3,28.5),
 'chair':((1.943,-1.68,3.665),(3.04,0,2.151),0,1.24,43),
 'undercarriage':((.02,-2.51,.94),(1.839,0,.68),0,1.37,55),
 'main':((4.52,-3.99,1.18),(6.45,-1.15,.76),0,1.42,56),
 'nozzle':((15.32,-1.35,2.485),(11.733,0,1.684),0,1.45,56),
 'tail':((14.6,-7.47,3.214),(10.76,0,2.186),0,1.48,47),
 'match':((-2.55,-16.1,1.58),(5.21,0,1.94),0,2.23,41),
 'hero':((-10.86,-18.94,7.12),(4.977,0,1.49),0,1.88,59)
}
def setview(v,w=1280,sc=None):
 sc=sc or bpy.context.scene
 ca=sc.camera
 p,t,l,aspect,lens=views[v] if isinstance(v,str) else v
 ca.location=p;aim(ca,t)
 if v=='top':ca.rotation_euler=(0,0,0)
 if v=='bottom':ca.rotation_euler=(pi,0,0)
 ca.data.type='ORTHO' if lens==0 else 'PERSP'
 if lens==0:ca.data.ortho_scale=l
 else:ca.data.lens=lens
 sc.render.resolution_x=w;sc.render.resolution_y=int(round(w/aspect/2.))*2;sc.render.resolution_percentage=100
 bpy.data.objects['Infinite sweep'].hide_render=v in ['bottom','under','rear','front','side','right','interior','chair']
 panes=bpy.data.collections.get('Canopy')
 for ob in (panes.objects if panes else []):
  ob.hide_render=v in ('interior','chair') and ob.name.startswith(('02A','02C'))
 bpy.context.view_layer.update()
def render(v,f,w=1200,s=8):
 sc=bpy.context.scene;setview(v,w)
 sc.cycles.samples=s
 sc.render.filepath=str(f)
 print('Rendering',v,f,flush=True)
 bpy.ops.render.render(write_still=True)
