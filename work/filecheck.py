from pathlib import Path
import sys,os,json,struct,hashlib,collections,io
from PIL import Image
import numpy as np
here=Path(__file__).resolve().parent
d=here.parent/'Persistent'/'Deliverables'
if 'outputs' in sys.argv:d=here.parent/'outputs'/'Persistent'/'Deliverables'
def sig(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def glb():
 path=d/'J7FS.glb';js=path.read_bytes()
 magic,version,size,jsize,tag=struct.unpack_from('<4sIIII',js)
 assert magic==b'glTF' and version==2 and size==len(js) and tag==0x4e4f534a
 g=json.loads(js[20:20+jsize])
 n,tag=struct.unpack_from('<II',js,20+jsize)
 blob=memoryview(js)[28+jsize:]
 assert tag==0x004e4942 and len(blob)==n and n%4==0
 assert len(g['buffers'])==1 and 0<=n-g['buffers'][0]['byteLength']<4 and 'uri' not in g['buffers'][0]
 assert len(g['meshes'])==177 and len(g['images'])==29 and len(g['materials'])==76
 assert not any('camera' in a for a in g['nodes'])
 views=g['bufferViews']
 def block(i):
  v=views[i]
  assert v['buffer']==0
  off=v.get('byteOffset',0);end=off+v['byteLength'];assert end<=n
  return blob[off:end]
 symbols=set()
 for im in g['images']:
  assert not im.get('uri')
  pic=Image.open(io.BytesIO(block(im['bufferView'])))
  if im['name'].endswith('_R'):
   print('Packed ORM',im['name'],pic.mode,pic.size,pic.getpixel((20,20)))
  pic=Image.open(io.BytesIO(block(im['bufferView'])));pic.verify()
  symbols.add(im['name'])
 print('Textures',len(symbols),'nodes',len(g['nodes']))
 def get(ix):
  a=g['accessors'][ix]
  dim={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
  tp={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
  assert not views[a['bufferView']].get('byteStride')
  arr=np.frombuffer(block(a['bufferView']),dtype=tp,count=a['count']*dim,offset=a.get('byteOffset',0)).reshape(-1,dim)
  assert np.isfinite(arr).all()
  if 'min' in a:assert np.allclose(arr.min(axis=0),a['min'])
  if 'max' in a:assert np.allclose(arr.max(axis=0),a['max'])
  return arr
 stats=collections.Counter()
 for me in g['meshes']:
  for prim in me['primitives']:
   assert prim.get('mode',4)==4
   stats['primitives']+=1
   att=prim['attributes']
   pos=get(att['POSITION']);nr=get(att['NORMAL'])
   tc=get(att['TEXCOORD_0']);ix=get(prim['indices']).reshape(-1,3)
   assert len(tc)==len(pos)==len(nr) and ix.max()<len(pos)
   stats['vertices']+=len(pos);stats['triangles']+=len(ix)
   stats['nonunit_normals']+=int(np.sum(np.abs(np.linalg.norm(nr,axis=1)-1)>.0005))
   stats['index_degeneracy']+=int(((ix[:,0]==ix[:,1])|(ix[:,1]==ix[:,2])|(ix[:,2]==ix[:,0])).sum())
   co=pos[ix].astype(float);v0=co[:,1]-co[:,0];v1=co[:,2]-co[:,0]
   stats['degenerate_triangles']+=int((np.linalg.norm(np.cross(v0,v1),axis=1)<1.e-13).sum())
   if 'TANGENT' in att:
    tg=get(att['TANGENT']);assert len(pos)==len(tg)
    stats['nonunit_tangents']+=int((np.abs(np.linalg.norm(tg[:,:3],axis=1)-1)>.0005).sum())
    stats['invalid_handedness']+=int((np.abs(tg[:,3])!=1.).sum())
    stats['nonorthogonal']+=int((np.abs((tg[:,:3]*nr).sum(axis=1))>.001).sum())
   else:stats['no_tangent']+=1
 print('GLB stats',stats)
 print('GLB alpha',[(ma['name'],ma['alphaMode']) for ma in g['materials'] if 'alphaMode' in ma])
 print('GLB normal maps',sum('normalTexture' in m for m in g['materials']))
 return stats
def fbx():
 f=(d/'J7FS.fbx').read_bytes()
 assert f.startswith(b'Kaydara FBX Binary')
 count=f.count(b'\x89PNG\r\n\x1a\n');print('FBX embedded PNGs',count);assert count==29
 for path in (here/'textures').glob('*.png'):
  buf=path.read_bytes()
  assert f.find(buf[:2048])>=0,path.name
def obj():
 mt=(d/'J7FS.mtl').read_text(encoding='utf8')
 names={l.split()[-1] for l in mt.splitlines() if l.startswith('newmtl ')}
 assert len(names)==76
 refs={l.split()[-1] for l in mt.splitlines() if l.startswith(('map_','norm ','disp ','bump '))}
 found={q.relative_to(d).as_posix() for q in (d/'Textures').glob('*')}
 assert refs==found and len(refs)==20,(found-refs,refs-found)
 for nm in refs:
  assert sig(d/nm)==sig(here/'textures'/Path(nm).name)
  Image.open(d/nm).verify()
 oc=collections.Counter()
 with (d/'J7FS.obj').open('rb') as f:
  for line in f:
   name=line.split(b' ',1)[0];oc[name]+=1
   if name==b'mtllib':assert line.rstrip()==b'mtllib J7FS.mtl'
   elif name==b'usemtl':assert line.split()[-1].decode() in names
 print('OBJ',oc,'MTL',len(names),len(refs));assert oc[b'o']==177 and oc[b'f']>600000 and oc[b'mtllib']==1
def preview():
 p=Image.open(d/'J7FS_Preview.png')
 print('PNG',p.size,p.mode)
 assert p.size==(5120,2816) and p.mode=='RGB'
 p.verify()
for f in [glb,fbx,obj,preview]:
 if len(sys.argv)==1 or f.__name__ in sys.argv or 'all' in sys.argv:f()
print('Ready')
