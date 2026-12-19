import bpy,sys,os,time
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import toolkit as kit,studio,airframe
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'test'
start=time.time()
kit.setup();kit.make_mats()
def stage(name,fun):
 t=time.time();fun();print(name,round(time.time()-t,2),len(bpy.data.objects),flush=True)
stage('Primary skin',airframe.initial)
for name in ('hood','propulsion','landing','flightdeck','fittings','graphics','systems','polish','surface','articulation'):
 if (here/(name+'.py')).is_file():stage(name,__import__(name).build)
sc=studio.studio();studio.gpu(sc);studio.setview('hero',3600)
print('Stats',sum(len(m.vertices) for m in bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
if mode!='final':
 bpy.ops.wm.save_as_mainfile(filepath=str(here/'models'/(mode+'.blend')),compress=True)
else:
 import finalize
 finalize.prepare()
if len(args)>1:
 for v in args[1].split(','):
  studio.render(v,here/'qa'/(mode+'_'+v+'.png'),int(args[2]) if len(args)>2 else 1280,int(args[3]) if len(args)>3 else 5)
print('Elapsed',time.time()-start)
