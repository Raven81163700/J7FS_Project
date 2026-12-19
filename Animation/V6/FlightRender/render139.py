"""Render the saved .blend from a background instance of Blender. Windows, Blender 4.3 / Python 3.11."""
import sys,os,time
from pathlib import Path
import bpy
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home))
sys.dont_write_bytecode=True
from math import ceil
out,first,last,width,mode=sys.argv[sys.argv.index('--')+1:]
folder=Path(out);folder.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
for o in sc.objects:
 if o.get('set'):
  o.hide_set(False);o.hide_render=False
if mode=='PLATE':os.environ['J7_PLATE']='1'
import cinema
from PIL import Image
w=int(width);h=w*9//16
cinema.setup(w,h)
before=time.time()
for frame in range(int(first),int(last)+1):
 rgb=cinema.render((frame-1)/24.)
 im=Image.frombytes('RGB',(w,h),rgb).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 im.save(folder/f'139_{frame:04d}.png',compress_level=2)
 print(frame,round(time.time()-before,1),flush=True)

