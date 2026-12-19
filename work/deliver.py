import sys,os,hashlib,json,shutil
from pathlib import Path
from PIL import Image
here=Path(__file__).resolve().parent
src=here.parent/'Persistent'/'Deliverables'
dst=here.parent/'outputs'/'Persistent'/'Deliverables'
files={'J7FS.blend','J7FS.fbx','J7FS.glb','J7FS.obj','J7FS.mtl','J7FS_Preview.png'}
refs={l.split()[-1] for l in (src/'J7FS.mtl').read_text().splitlines() if l.startswith(('map_','norm '))}
assert len(refs)==20
assert all('/' in f and f.startswith('Textures/J7FS_') and f.endswith('.png') for f in refs)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as fd:
  while b:=fd.read(1024*1024):h.update(b)
 return h.hexdigest()
def inventory(d):return {f.relative_to(d).as_posix() for f in d.rglob('*') if f.is_file()}
assert inventory(src)==files|refs,inventory(src)^(files|refs)
p=Image.open(src/'J7FS_Preview.png')
assert p.size==(5120,2816)
p.verify()
imgdata=Image.open(src/'J7FS_Preview.png')
imgdata.thumbnail((2064,1135),Image.Resampling.LANCZOS)
imgdata.save(here/'qa'/'showcase.png')
dst.mkdir(exist_ok=True,parents=True)
(dst/'Textures').mkdir(exist_ok=True)
log={}
for rel in sorted(files|refs):
 a=src/rel;b=dst/rel
 assert a.is_file()
 sh=sha(a)
 if not b.is_file() or sha(b)!=sh:
  shutil.copy2(a,b)
 assert sha(b)==sh
 log[rel]=dict(size=a.stat().st_size,sha256=sh)
assert inventory(dst)==files|refs
json.dump(log,open(here/'logs'/'deliveryhash.json','w'),indent=2)
print(len(log),'verified files',sum(z['size'] for z in log.values()),'bytes')
for name in sorted(files):print(name,log[name])
