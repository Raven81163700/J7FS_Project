"""Independent review renders, never save lighting into the original scene."""
import bpy,os,sys,math
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parents[1]
C=Path(os.environ.get('R30_CACHE',D/'ReviewCache'))
C.mkdir(exist_ok=True,parents=True)
S=bpy.context.scene
r=S.render
def aim(o,p,t):
 o.location=V(p);o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
def setup():
 global cam
 cam=S.camera
 if not cam:
  cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'));S.collection.objects.link(cam);S.camera=cam
 cam.data.type='PERSP';cam.data.sensor_width=36;cam.data.clip_start=.01;cam.data.clip_end=500
 r.engine='CYCLES';r.resolution_percentage=100;r.use_persistent_data=True;r.film_transparent=False
 S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=12;S.cycles.sample_clamp_indirect=4
 S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.026
 try:
  pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.refresh_devices()
  for d in pref.devices:d.use=d.type=='OPTIX'
  if any(d.use for d in pref.devices):
   S.cycles.device='GPU';S.cycles.denoiser='OPTIX'
 except Exception as ex:print(ex)
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.05
 if not S.world:S.world=bpy.data.worlds.new('Skylight')
 S.world.use_nodes=True;nt=S.world.node_tree;bg=nt.nodes.get('Background')
 bg.inputs[0].default_value=(.46,.58,.78,1);bg.inputs[1].default_value=.49
 lp=nt.nodes.new('ShaderNodeLightPath');mx=nt.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.46,.58,.78,1);mx.inputs[2].default_value=(.048,.075,.118,1)
 nt.links.new(lp.outputs[0],mx.inputs[0]);nt.links.new(mx.outputs[0],bg.inputs[0])
 for o in S.objects:
  if o.type=='LIGHT':o.hide_render=True
  if o.name.startswith('Infinite sweep'):o.hide_render=True
 for name,p,t,w,h,power,col in [
  ('Silk',(-1,-6,10),(3,0,1),8,5,1450,(1,.944,.86)),
  ('Edge',(8,4,7),(5,0,1),10,2,2150,(.78,.89,1)),
  ('Long',(5,-3,-2.3),(4,0,1),7,.85,290,(.86,.925,1)),
  ('Low',(-1.2,2,-1.7),(3,.1,1.1),5,2.5,370,(1,.94,.84)),
  ('Face',(-5,0,3),(1,0,1),4,2,460,(.95,.97,1)),
  ('Aft',(14,-4,4),(9,0,1),5,3,920,(1,.89,.8))]:
  a=bpy.data.lights.new(name,'AREA');a.shape='RECTANGLE';a.size=w;a.size_y=h;a.energy=power;a.color=col
  o=bpy.data.objects.new(name,a);S.collection.objects.link(o);aim(o,p,t)
def view(p,t,lens):
 aim(cam,p,t);cam.data.lens=lens
def shot(path,pts,width=1600,samples=12):
 view(*pts);r.resolution_x=width;r.resolution_y=round(width*9/16);S.cycles.samples=samples
 r.image_settings.file_format='PNG' if str(path).endswith('png') else 'JPEG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.quality=97
 r.filepath=str(path);bpy.ops.render.render(write_still=True)
views={
 'Overall':((-12,-18,5.35),(4.87,0,1.67),59),
 'Below':((-9,-14,-5.4),(4.92,0,1.48),46),
 'Port':((1.06,-3.15,.12),(3.48,-.52,1.24),60),
 'Fairing':((3.27,-3.92,-1.15),(3.58,-.52,1.16),57),
 'Mouth':((1.49,-1.28,.74),(2.99,-.53,1.18),78),
 'Pair':((2.13,-.03,-1.60),(3.29,0,1.17),34),
 'Starboard':((1.22,3.64,-.44),(3.62,.55,1.22),60),
 'Profile':((1.65,-8.6,1.49),(2.97,0,1.77),51),
 'Inner':((2.025,.14,.68),(2.81,-.53,1.16),52),
 'Rear':((5.12,-2.34,.52),(3.73,-.54,1.14),56),
 'Forward':((-.13,-1.68,.76),(3.25,-.53,1.24),101),
 'Belly':((3.62,-.1,-4.52),(3.62,0,1.20),48)}
if __name__=='__main__':
 setup()
 for k in sys.argv[sys.argv.index('--')+1:]:
  test=os.getenv('R30_TEST');shot((C/(k+'.jpg') if test else D/'Renders'/(k+'.png')),views[k],int(test or 3200),6 if test else 40)
