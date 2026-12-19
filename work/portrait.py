from framing import *
from toolkit import rgb
# Individual lights are kept out of the exported asset.
def lights(sc,style=0):
 def setting(name,w,size,factor,col,p,t):
  o=bpy.data.objects[name];target(o,p,t)
  o.data.energy=w;o.data.size=size;o.data.size_y=size*factor;o.data.color=col
 bs=bpy.data.materials['Sweep'].node_tree.nodes['Principled BSDF']
 fx=style
 sc.view_settings.look='AgX - Medium High Contrast'
 if style==0:
  lighting(sc,1);return
 if style in [1,2,3,4,5,6]:
  setting('Key | north diffuser',1430,7.84,.49,(1.,.949,.898),(-2.63,-6.67,7.65),(3.27,0,1.64))
  setting('Rim | back strip',2110,10.6,.155,(.72,.872,1.),(7.32,5.14,5.52),(4.3,0,1.49))
  setting('Fill | leading edge',356,3.34,.33,(.8,.902,1.),(-6.8,2.26,3.87),(1.1,0,1.62))
  setting('Roof | wash',720,6.19,.28,(1.,.952,.867),(6.47,-1.18,10.),(8.,0,1.65))
  setting('Strip | tail',1195,7.63,.27,(1,.89,.8),(12.43,-5.9,5.24),(8.2,0,1.58))
  ground='4b5564';rg=.547;exp=-.46
  hdr='studio';strength=.34;angle=155
  if style in [2,4]:
   setting('Roof | wash',790,5.5,.55,(1.,.951,.846),(10.73,-2.58,11.),(8.,0,1.65))
   setting('Fill | leading edge',740,4.87,.42,(.8,.906,1.),(-1.01,6.03,3.64),(.5,0,1.431))
   setting('Key | north diffuser',1770,6.87,.69,(1.,.931,.827),(-1.83,-7.25,10.38),(2.87,0,1.55))
   setting('Strip | tail',730,6.18,.19,(1,.911,.822),(12.78,-5.32,4.42),(8.2,0,1.4))
   exp=-.44;angle=41;ground='505967';rg=.673
  if style in [3,5]:
   setting('Key | north diffuser',1880,8.25,.42,(1.,.918,.848),(1.223,-7.68,8.87),(3.27,0,1.64))
   setting('Rim | back strip',2170,9.33,.14,(.76,.857,1.),(3.13,4.813,7.71),(5.9,0,1.65))
   setting('Fill | leading edge',325,4.19,.38,(.862,.95,1),(-5.41,3.3,2.717),(.23,0,1.64))
   setting('Roof | wash',940,4.7,.37,(.906,.969,1),(9.47,3.9,9.76),(7.9,0,1.624))
   setting('Strip | tail',650,3.87,.26,(1,.844,.693),(12.34,-3.971,2.493),(9.24,0,1.7))
   exp=-.47;angle=218;ground='45505c';rg=.484
  if style==4:
   hdr='courtyard';strength=.24;angle=174;ground='434951';exp=-.45
  if style==5:
   hdr='forest';strength=.27;angle=99;ground='4a535a';exp=-.46
  if style==6:
   setting('Key | north diffuser',1620,4.42,.74,(.99,.935,.863),(-2.43,-7.87,9.54),(2.3,0,1.64))
   setting('Rim | back strip',2090,9.6,.13,(.79,.883,1.),(4.61,5.75,7.868),(4.5,0,1.55))
   setting('Roof | wash',795,8.62,.173,(.91,.953,1.),(7.75,-.77,10.98),(8.2,0,1.6))
   setting('Strip | tail',1120,5,.55,(1.,.884,.794),(13.76,-6.22,4.43),(9.52,0,1.65))
   hdr='studio';strength=.405;angle=62;ground='5b6570';exp=-.44;rg=.625
  hdri(sc,hdr,strength,angle)
  sc.view_settings.exposure=exp
  bs.inputs['Roughness'].default_value=rg
  bs.inputs['Base Color'].default_value=(*rgb(ground),1)
  bs.inputs['Specular IOR Level'].default_value=.268
  bs.inputs['Metallic'].default_value=.022
