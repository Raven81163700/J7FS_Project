import json,os,hashlib
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import numpy as np
here=Path(__file__).resolve().parent;src=here.parent/'Persistent'/'Deliverables';dst=here.parent/'outputs'/'Persistent'/'Deliverables'
logs=here/'logs'
read=lambda name:json.loads((logs/(name+'.json')).read_text('utf8'))
manifest=read('deliveryhash')
for f in [dst,src]:
 files={p.relative_to(f).as_posix() for p in f.rglob('*') if p.is_file()}
 assert files==set(manifest)
 for x in sorted(files):
  path=f/x
  assert path.stat().st_size==manifest[x]['size'] and hashlib.sha256(path.read_bytes()).hexdigest()==manifest[x]['sha256'],path
print('Exact copy',len(files),sum(entry['size'] for entry in manifest.values()))
ref=Image.open(here/'qa/delivery_blend.png').convert('RGB')
for ext in ['blend','glb','fbx','obj']:
 dat=read('delivery_'+ext)
 im=Image.open(here/('qa/delivery_'+ext+'.png')).convert('RGB')
 pix=np.asarray(ImageChops.difference(ref,im))
 print(ext,{k:dat[k] for k in ['filesize','meshes','parents','vertices','faces','triangles','uv','mats','images','packed','extents','missing']})
 print(ext,'image MAE %.4f, 99th percentile %.4f, high delta pixels %.5f%%'%(pix.mean(),np.quantile(pix,.99),np.mean(pix.max(2)>48)*100))
 assert pix.mean()<10
 assert dat['meshes']==dat['uv']==177 and dat['missing']==[]
for nm in ['finalbuild','finalsupport','finalaudit','finalinspectshape','finalcontact','finalexport','finalpreview','assetsverified','finalcopy','reopen','delivery_blend','delivery_fbx','delivery_glb','delivery_obj']:
 s=(logs/(nm+'.txt')).read_text('utf8')
 assert 'Traceback (most recent call last)' not in s,nm
 if nm=='finalcontact':assert 'SELF ' not in s
 if nm=='finalinspectshape':assert 'INVERSE' not in s and 'degenerate' not in s
 if nm=='finalaudit':assert all("'"+n+"': 0" in s for n in ['flipped','nonmn','incoherent','loose','degen'])
 if nm=='finalpreview':assert 'Saved:' in s
 if nm=='assetsverified':assert 'Ready' in s
 if nm=='reopen':assert 'Result OK' in s
print('All final checks passed.')
