import bpy,sys
import numpy as np
from toolkit import HERE,mats,groups,collections
from finishmap import palette
def bind():
 images=[]
 for ext in ('','_R','_N'):
  im=bpy.data.images.load(str(HERE/'textures'/('J7FS_Detail'+ext+'.png')),check_existing=True)
  if ext:im.colorspace_settings.name='Non-Color'
  images.append(im)
 for name,h,r,s,kind in palette:
  if name not in mats:continue
  mat=mats[name]
  n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF')
  for i,key in enumerate(['Base Color','Roughness','Normal']):
   t=n.new('ShaderNodeTexImage');t.location=(-624,404-i*339);t.extension='EXTEND';t.label=key+'  /  '+name;t.image=images[i]
   if i==2:
    nm=n.new('ShaderNodeNormalMap');nm.location=(-243,-182);nm.inputs['Strength'].default_value=.72 if kind in ['canvas','strap','leather'] else .66
    l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
   else:l.new(t.outputs['Color'],bs.inputs[key])
def atlas_uv(ob,idx):
 m=ob.data;nf=len(m.polygons);nl=len(m.loops)
 def fetch(block,n,key,ncomp=1,dtype=np.float32):
  a=np.empty(n*ncomp,dtype);block.foreach_get(key,a)
  return a.reshape(n,ncomp) if ncomp>1 else a
 mi=fetch(m.polygons,nf,'material_index',dtype=np.int32)
 fno=fetch(m.polygons,nf,'normal',3)
 nt=fetch(m.polygons,nf,'loop_total',dtype=np.int32)
 vi=fetch(m.loops,nl,'vertex_index',dtype=np.int32)
 xyz=fetch(m.vertices,len(m.vertices),'co',3)[vi]
 start=fetch(m.polygons,nf,'loop_start',dtype=np.int32)
 axis=np.argmax(np.abs(fno),axis=1)
 active=m.uv_layers.active
 old=active is not None
 if not old:active=m.uv_layers.new(name='UVMap',do_init=False)
 uv=fetch(active.data,nl,'uv',2)
 ld=np.arange(nl)
 # A separate UV island on each of the three perpendicular projections.
 # All vertices of a polygon stay together when repeating a tile.
 indices={ma.name:i for i,ma in enumerate(m.materials)}
 tiles={i:idx.get(name,-1) for name,i in indices.items()}
 touched=np.zeros(nf,dtype=bool)
 for key,i in tiles.items():
  mm=mi==key
  if i<0 and old and any(n.type=='TEX_IMAGE' for n in m.materials[key].node_tree.nodes):continue
  if not np.any(mm):continue
  s=palette[i][3] if i>=0 else 1.0
  u,v,n=(i%5,4-(i//5),5) if i>=0 else (0,0,1)
  nloops=np.repeat(mm,nt)
  # World-aligned local coordinates. Thin panels use a single continuous projection.
  normals=axis[mm];aa=np.repeat(normals,nt[mm])
  lin=xyz[nloops]
  k=np.arange(len(lin))
  uv0=np.stack([lin[k,np.where(aa==0,1,0)],lin[k,np.where(aa==2,1,2)]],axis=1)
  nlocal=nt[mm]
  off=np.cumsum(nlocal)-nlocal
  ma=np.maximum.reduceat(uv0,off,axis=0);mb=np.minimum.reduceat(uv0,off,axis=0)
  centre=(ma+mb)*.5;size=(ma-mb).max(axis=1)
  unit=np.maximum(s,size*1.46)
  # Place tiny fasteners in the same local texture as their support.
  phase=centre/unit[:,None]
  frac=(phase+.5)%1-.5
  rad=(ma-mb)*.5/unit[:,None]
  frac=np.maximum(rad-.486,np.minimum(.486-rad,frac))
  med=np.repeat(centre,nlocal,axis=0)
  coord=(uv0-med)/np.repeat(unit,nlocal)[:,None]+np.repeat(frac,nlocal,axis=0)
  uv[nloops]=([u+.5,v+.5]+.937*coord)/n
 active.data.foreach_set('uv',uv.ravel());m.update()
def build():
 idx={p[0]:i for i,p in enumerate(palette)}
 for ob in collections['J7FS'].all_objects:
  if ob.type!='MESH':continue
  atlas_uv(ob,idx)
 bind()
