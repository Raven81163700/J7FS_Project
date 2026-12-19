import bpy,sys,os,time
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import toolkit as kit,studio
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];path=here/'models'/(mode+'.blend')
if mode=='final':path=here.parent/'Persistent'/'Deliverables'/'J7FS.blend'
bpy.ops.wm.open_mainfile(filepath=str(path))
sc=bpy.context.scene
studio.gpu(sc)
if len(args)>4:
 exec((here/args[4]).read_text(encoding='utf8'))
for v in args[1].split(','):
 studio.render(v,here/'qa'/(mode+'_'+v+'.png'),int(args[2]) if len(args)>2 else 1280,int(args[3]) if len(args)>3 else 5)
