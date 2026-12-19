import os,sys,io,time,subprocess
from pathlib import Path
import bpy
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base),str(base/'render311')]
from combat import *
from PIL import Image
import moderngl as gl
scene=bpy.context.scene
def get(array,key,N,d=1,dtype='f'):
 data=np.empty(N*d,dtype=dtype);array.foreach_get(key,data)
 return data.reshape(N,d) if d>1 else data
def bind(prog,**kw):
 for k,val in kw.items():
  if k not in prog:continue
  if isinstance(val,np.ndarray):
   if val.ndim==1:prog[k].value=tuple(val)
   else:prog[k].write((val.T if val.shape==(4,4) else val).astype('f').tobytes())
  else:prog[k].value=val
def file(path):return (base/path).read_text(encoding='utf-8')
def glsl(name):return '#version 430\n'+file('world.glsl')+'\n'+file(name).replace('/* REHEAT */',file('reheat.glsl')).replace('/* SERVICE */',file('patina.glsl'))
def shader(frag,vert=None):
 return ctx.program(vertex_shader=glsl(vert) if vert else '#version 430\nout vec2 uv; void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2*uv-1,0.,1.);}',fragment_shader=glsl(frag))
def geo(o,bone,mesh=None):
 if mesh is None:mesh=o.data
 npol=len(mesh.polygons);nv=len(mesh.vertices);nl=len(mesh.loops)
 p=get(mesh.vertices,'co',nv,3)
 loops=get(mesh.loops,'vertex_index',nl,1,'i')
 if 'set' in o and bone>=0:
  d=np.zeros((nl,16),'f');d[:,0:3]=p[loops]
  d[:,3:6]=get(mesh.polygons,'normal',npol,3).repeat(3,axis=0)
  col=get(mesh.color_attributes['Paint'].data,'color',nl,4)
  d[:,8:11]=col[:,:3];d[:,11]=1;d[:,12]=.61;d[:,14]=col[:,3]*32;d[:,15]=bone
  if o.get('airframe')=='Delta':
   d[:,6]=1;d[:,7]=int(o.name.split()[1])+17*int(o.get('sortie',False))
  yield ('sortie' if o.get('sortie') else 'ground',False),d
  return
 mesh.calc_loop_triangles()
 tri=mesh.loop_triangles; nt=len(tri)
 if not nt:return
 ix=get(tri,'loops',nt,3,'i')
 m=get(tri,'material_index',nt,1,'i')
 normals=get(mesh.corner_normals,'vector',nl,3)
 uv=get(mesh.uv_layers.active.data,'uv',nl,2) if mesh.uv_layers.active else np.zeros((nl,2))
 for j in np.unique(m):
  mat=mesh.materials[j] if len(mesh.materials) else None
  bs=mat.node_tree.nodes.get('Principled BSDF') if mat and mat.use_nodes else None
  image=None;rough=.45;metal=0;rgba=(.3,.3,.3,1)
  if bs:
   inp=bs.inputs
   rough=inp['Roughness'].default_value;metal=inp['Metallic'].default_value
   rgba=(*inp['Base Color'].default_value[:3],inp['Alpha'].default_value)
   if inp['Base Color'].is_linked:
    nd=inp['Base Color'].links[0].from_node
    if nd.type=='TEX_IMAGE':image=nd.image.name
  idx=ix[m==j].reshape(-1);d=np.empty((len(idx),16),'f')
  d[:,:3]=p[loops[idx]];d[:,3:6]=normals[idx];d[:,6:8]=uv[idx];d[:,8:12]=rgba
  d[:,12:16]=[rough,metal,0.,bone]
  yield (image,rgba[3]<.6),d
def texture(name):
 b=bpy.data.images[name].packed_file.data
 im=Image.open(io.BytesIO(b)).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 t=ctx.texture(im.size,4,im.tobytes());t.build_mipmaps()
 t.anisotropy=8
 return t
def setup(width,height):
 global fleet8,wingparts,cloudDepth
 global accu,accum,merge,merged
 global cityPass,cityMap,citySV,basebuf,ctx,objs,bones,groups,W,H,sky,finish,skydraw,fin,geop,shad,shadow,shadepass,screen,hdr,hdrtex,skytex,low,skyup,copy,depth,nt,rt
 W,H=width,height
 ctx=gl.create_standalone_context(require=430);print('GPU',ctx.info['GL_RENDERER'],flush=True)
 sky=shader('sky.glsl');skydraw=ctx.vertex_array(sky,[])
 finish=shader('finish.glsl');fin=ctx.vertex_array(finish,[])
 geop=shader('geo.glsl','geo.vert')
 shad=ctx.program(vertex_shader=glsl('geo.vert'),fragment_shader='#version 430\nin vec3 P;void main(){if(P.z<.073)discard;}')
 shadow=ctx.depth_texture((3072,3072));shadow.repeat_x=shadow.repeat_y=False;shadow.filter=(gl.LINEAR,gl.LINEAR)
 shadepass=ctx.framebuffer(depth_attachment=shadow)
 cityMap=ctx.depth_texture((6144,6144));cityMap.repeat_x=cityMap.repeat_y=False
 cityPass=ctx.framebuffer(depth_attachment=cityMap)
 citySV=None
 hdrtex=ctx.texture((W,H),4,dtype='f2');hdrtex.repeat_x=hdrtex.repeat_y=False
 depth=ctx.depth_texture((W,H));depth.compare_func=''
 hdr=ctx.framebuffer([hdrtex],depth_attachment=depth)
 screen=ctx.framebuffer([ctx.texture((W,H),4)])
 skytex=ctx.texture((int(W*.66),int(H*.66)),4,dtype='f2');skytex.repeat_x=skytex.repeat_y=False
 cloudDepth=ctx.texture(skytex.size,4,dtype='f2')
 cloudDepth.repeat_x=cloudDepth.repeat_y=False
 low=ctx.framebuffer([skytex,cloudDepth])
 copy=ctx.program(vertex_shader=sky_vertex,fragment_shader='#version 430\nin vec2 uv;uniform sampler2D src;out vec4 frag;void main(){frag=texture(src,uv);}')
 skyup=ctx.vertex_array(copy,[])
 accum=ctx.framebuffer([ctx.texture((W,H),4,dtype='f2')])
 merge=ctx.program(vertex_shader=sky_vertex,fragment_shader='#version 430\nin vec2 uv;uniform sampler2D src;uniform float wt;out vec4 frag;void main(){vec3 c=texture(src,uv).rgb;frag=vec4(c*c*wt,0.);}')
 accu=ctx.vertex_array(merge,[])
 merged=ctx.vertex_array(ctx.program(vertex_shader=sky_vertex,fragment_shader='#version 430\nin vec2 uv;uniform sampler2D src;out vec4 frag;void main(){frag=vec4(sqrt(texture(src,uv).rgb),1.);}'),[])
 gen=np.random.default_rng(7341)
 def layer(w):
  data=gen.random((w,w,w),dtype='f')
  u=np.arange(128)*w/128;ix=u.astype(int)
  frac=(u-ix).astype('f')
  for i in range(3):
   a=np.take(data,ix,axis=i);b=np.take(data,(ix+1)%w,axis=i)
   sh=[1,1,1];sh[i]=128;data=a+(b-a)*frac.reshape(sh)
  return data
 z=sum(layer(8*2**i)*wt for i,wt in enumerate([.47,.246,.145,.088,.051]))
 a=layer(32)
 nt=ctx.texture3d((128,128,128),2,(np.clip(np.stack([a,(z-.5)*1.56+.5],-1),0,1)*255).astype('u1').tobytes());nt.filter=(gl.LINEAR,gl.LINEAR)
 rt=ctx.texture((1024,1024),1,gen.integers(0,256,(1024,1024),dtype='u1').tobytes());rt.build_mipmaps()
 objs=[o for o in scene.objects if o.type=='MESH' and (not o.hide_render or 'set' in o) and ('set' in o or o in bpy.data.objects['J7FS'].children_recursive)]
 batches={}
 fleet8=[(i,o) for i,o in enumerate(objs) if o.get('airframe') in ('J8F','J8F Strike')]
 for i,o in enumerate(objs):
  if o.get('airframe') in ('J8F','J8F Strike'):continue
  if o.name.startswith('Arrow ') and scene.objects['High %02d | Fuselage'%o['release_aircraft']].get('airframe')!='Delta':continue
  for key,arr in geo(o,i):batches.setdefault(key,[]).append(arr)
 bones=ctx.buffer(reserve=len(objs)*64);bones.bind_to_storage_buffer(0)
 groups=[]
 for (img,glass),parts in sorted(batches.items(),key=lambda kv:kv[0][1]):
  tex=[];flag=-1 if img=='ground' else -2 if img=='sortie' else 0
  if img and flag==0:
   tex.append(texture(img));flag=1
   rough=img.replace('.png','_R.png')
   if rough in bpy.data.images:tex.extend((texture(rough),texture(img.replace('.png','_N.png'))));flag=2
  buf=ctx.buffer(np.concatenate(parts).tobytes())
  va=ctx.vertex_array(geop,[(buf,'3f 3f 2f 4f 4f','pos','norm','st','pigment','prm')])
  sb=ctx.vertex_array(shad,[(buf,'3f 36x 4f','pos','prm')])
  groups.append((va,sb,tex,flag,glass))
  if flag==-1:basebuf=sb
 wingparts=[]
 cache={}
 if fleet8:
  lead=scene.objects['J8F | Cover']
  for mesh in [lead.data,bpy.data.meshes['J8F | Distance']]+[bpy.data.meshes['J8F | '+piece] for piece in ('Fuselage','Starboard','Fin')]:
   lod=[]
   for (img,glass),data in sorted(geo(lead,-1,mesh),key=lambda pair:pair[0][1]):
    if img and img not in cache:
     cache[img]=[texture(img.replace('BaseColor',key)) for key in ('BaseColor','ORM','Normal')]
    buf=ctx.buffer(data.tobytes())
    va=ctx.vertex_array(geop,[(buf,'3f 3f 2f 4f 4f','pos','norm','st','pigment','prm')])
    lod.append((va,cache.get(img,[]),glass))
   wingparts.append(lod)
 print('Model',len(objs),'meshes',sum(k[0].vertices for k in groups)//3,'faces',flush=True)
 try:
  import fx
  fx.init(ctx,shader,W,H,depth,hdrtex)
 except ModuleNotFoundError:pass
sky_vertex='#version 430\nout vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2*uv-1,0.,1.);}'
def sample(t,jit=(0.,0.)):
 global citySV
 f=t*24+1;scene.frame_set(int(f+.0001),subframe=max(0.,f-int(f+.0001)))
 m=np.array(bpy.data.objects['J7FS'].matrix_world);cam=np.array(scene.camera.matrix_world);foc=scene.camera.data.lens
 eye=cam[:3,3];p=pt(m,v(5.7,0,.98))
 mats=np.array([o.matrix_world for o in objs],'f')
 bones.write(mats.transpose(0,2,1).copy().tobytes())
 top=S(42,45.3,t);veil=S(41.86,43.29,t)*(1-S(43.58,44.98,t))
 sun=unit(v(-.816,.57,.198+.018*top))
 r=unit(np.cross(v(0,0,1),sun));h=np.cross(sun,r)
 sv=np.eye(4);sv[:3,:3]=np.array([r/24,h/24,-sun/65]);sv[:3,3]=-sv[:3,:3]@p
 P=np.zeros((4,4));P[0,0]=foc/18;P[1,1]=foc/18*16/9;near=6. if t>=23 and np.linalg.norm(p-eye)>16 else .33;P[2,2]=-1.-near/12700.;P[2,3]=-2.*near;P[3,2]=-1.
 P[0,2]+=2*jit[0]/W;P[1,2]+=2*jit[1]/H
 vp=P@np.linalg.inv(cam)
 if citySV is None:
  citySV=np.eye(4);citySV[:3,:3]=np.array([r/2930,h/810,-sun/4340]);citySV[:3,3]=-citySV[:3,:3]@v(-1780,568,0)
  ctx.enable_only(gl.DEPTH_TEST);cityPass.use();cityPass.clear(depth=1.)
  bind(shad,VP=citySV);basebuf.render()
 args=dict(deck=8,skyColor=9,clipZ=near,eye=eye,cam=cam,hero=p,sun=sun,VP=vp,body=m,SV=sv,T=t,top=top,veil=veil,fire=boost(t),jet=power(t),lens=foc,ns=4,rnd=5,ratio=H/W)
 nt.use(4);rt.use(5)
 ctx.enable_only(gl.DEPTH_TEST)
 shadepass.use();shadepass.clear(depth=1.)
 bind(shad,VP=sv)
 for va,sb,tex,flag,glass in groups:
  if not glass and not ((flag==-1 and t>43.75) or (flag==-2 and t<43.75)):sb.render()
 ctx.enable_only(0);low.use();bind(sky,**args);skydraw.render(vertices=3)
 hdr.use();hdr.clear(depth=1.);skytex.use(0);skyup.render(vertices=3)
 ctx.enable_only(gl.DEPTH_TEST)
 shadow.use(3);cityMap.use(7);cloudDepth.use(8);skytex.use(9)
 fires=np.array(scene['fires']).reshape(-1,4).copy()
 fires[:,2]+=fires[:,3]*.78;fires[:,3]*=2.6+.37*np.sin(t*9+np.arange(len(fires)))
 for tb,loc,s in hits:
  if 0<=t-tb<4:fires=np.vstack((fires,[[*loc[:2],loc[2]+s*.5,s*(2+6*exp(-4*(t-tb)))]]))
 if t>43.75:
  fires*=0.
  if 54.42<=t<57.:
   import zenith
   fires[0]=[*pt(zenith.pose(0,t),v(9.34,.77,.3)),3.2+8*exp(-8*(t-54.42))]
 fires=fires[np.argsort(np.linalg.norm(fires[:,:3]-eye,axis=1))[:32]]
 from ruins import holes
 bind(geop,craters=np.array(holes),paint=0,rmap=1,nmap=2,shadow=3,cityMap=7,citySV=citySV,fires=fires,**args)
 for va,sb,tex,flag,glass in groups:
  if (flag==-1 and t>43.75) or (flag==-2 and t<43.75):continue
  if flag>=0 and os.environ.get('J7_PLATE')=='1':continue
  if glass or flag<0:ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
  else:ctx.disable(gl.BLEND)
  for i,tx in enumerate(tex):tx.use(i)
  bind(geop,tex=flag);va.render()
 # Frustum and projected-size tests run on transforms, never on expanded mesh copies.
 for idx,o in fleet8:
  if o.name=='J8F | Cover':
   if t<24:continue
  elif (t>=43.75)!=bool(o.get('sortie')):continue
  a=mats[idx];centre=a[:3,3]+5.4*a[:3,0]
  x,y,z=(centre-eye)@cam[:3,:3]
  span=-z*18./foc
  if z>=-near or abs(x)>span+14 or abs(y)>span*.5625+14:continue
  r=abs(a[:3,0]@unit(centre-eye))
  size=(21.52*sqrt(max(0,1-r*r))+9.34*r)*960/max(span,.1)
  if size<1.1:continue
  bind(geop,slot=idx,damaged=int(o.get("airframe")=="J8F Strike"))
  level=int(size<136)
  if o.get('airframe')=='J8F Strike':
   level=2+['Fuselage','Starboard','Fin'].index(o.name.split(' | ')[1])
  for va,maps,glass in wingparts[level]:
   if glass:ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
   else:ctx.disable(gl.BLEND)
   for i,tx in enumerate(maps):tx.use(i)
   bind(geop,tex=3 if maps else 4);va.render()
 ctx.enable_only(0)
 if 'fx'  in sys.modules:
  import fx
  fx.draw(args,scene,bind,hdr)
 screen.use();depth.use(6);hdrtex.build_mipmaps();hdrtex.use(0)
 bind(finish,src=0,zbuf=6,velocity=vel(t),**args)
 fin.render(vertices=3)
 
def render(t,jit=(0.,0.)):
 # 24 fps rotating shutter. Sample the real interpolated rig, no blur across cuts.
 samples=1
 if 21.55<t<22.996:
  samples=round(2.+16./(1.+((t-22.345)/.146)**2))
 elif 19.99<t<21.56 or 25.4<t<26.24 or 29.55<t<30.17:
  samples=3
 if 54.37<t<55.85 or 59.3<t<60.66 or 63.16<t<63.62 or 65.07<t<65.4 or 66.92<t<67.25:samples=3
 if 48.<t<52.99 or 62.5<t<67.99 or 68.<t<72.98:samples=max(samples,2)
 if t>=45.2:samples=max(samples,2)
 if 51.4<t<53.19 or 54.4<t<57.93 or 59.44<t<61. or 64.08<t<64.95 or 66.26<t<66.96 or 70.1<t<71.64:samples=4
 if 48.63<t<49.3 or 54.38<t<54.68 or 60.34<t<60.95 or 66.38<t<67 or 70.65<t<71.37:samples=9
 if 62.19<t<64.7 or 67.36<t<69.55 or 49.3<t<50.1:samples=max(samples,4)
 if samples==1:
  sample(t,jit)
 else:
  accum.use();accum.clear()
  for i in range(samples):
   dt=((i+.5)/samples-.5)*(.25 if t>22.1 and t<22.61 else .34)/24.
   sample(max(20.,t+dt))
   accum.use()
   ctx.enable_only(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE
   screen.color_attachments[0].use(0);bind(merge,src=0,wt=1./samples)
   accu.render(vertices=3);ctx.enable_only(0)
  screen.use();accum.color_attachments[0].use(0);merged.render(vertices=3)
 return screen.read(components=3)
def main():
 argv=sys.argv[sys.argv.index('--')+1:];W=int(argv[0]);H=W*9//16
 setup(W,H)
 tm=time.time()
 for i,ts in enumerate(argv[1:]):
  data=render(float(ts));im=Image.frombytes('RGB',(W,H),data).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  im.save(base/('p'+ts+'.jpg'),quality=96)
  print('Done',ts,'sec',round(time.time()-tm,3),flush=True)
if __name__=='__main__':main()

