import numpy as np
import json,sys,os
from pathlib import Path
from mathutils import Vector as V
from mathutils.kdtree import KDTree
root=Path(__file__).resolve().parent/'logs'
def load(name):
 return np.load(root/('delivery_'+name+'_world.npy')),json.loads((root/('delivery_'+name+'.json')).read_text('utf8'))
def index(v):
 k=KDTree(len(v))
 for i,p in enumerate(v.tolist()):k.insert(p,i)
 k.balance()
 return k
def nearest(k,pts):
 return np.array([k.find(p)[2] for p in pts.tolist()],dtype=float)
native,base=load('blend');tree=index(native)
assert not base['missing'] and base['packed']==29 and base['meshes']==177
summary={}
for name in ['fbx','glb','obj']:
 x,v=load(name)
 assert not v['missing'] and v['uv']==v['meshes']==base['meshes'] and v['mats']==base['mats'] and v['triangles']==base['triangles']
 assert not v['invalid'] and not v['nomat'] and not v['unused']
 if name!='obj':assert v['packed']==29 and v['parents']==base['parents']
 else:assert v['images']==11
 dx=nearest(tree,x);k=index(x);dy=nearest(k,native)
 info={'total':len(x),'max_forward_m':float(dx.max()),'max_reverse_m':float(dy.max()),'rms_m':float(np.sqrt((dx@dx+dy@dy)/(len(dx)+len(dy))))}
 summary[name]=info
 print(name,info,flush=True)
 if max(float(dx.max()),float(dy.max()))>0.000025:
  print('Inspect',x[dx.argmax()],native[dy.argmax()])
 del k
json.dump(summary,open(root/'delivery_distances.json','w'),indent=2)
print('Comparison complete')
