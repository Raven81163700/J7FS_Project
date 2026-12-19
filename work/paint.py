from shape import *
import random,sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from pathlib import Path
from functools import lru_cache
DIR=Path(__file__).parent/'textures'
W=(225,226,222);R=(178,28,31);G=(52,76,52);OW=(216,218,211)
def uvxy(fun,size):
 w,h=size
 def xy(*a):
  u,v=fun(*a);return int(round(u*w)),int(round((1-v)*h))
 return xy
def livery(layer,scale=1):
 name=layer
 wh={'Hull':(8192,3072),'Wings':(4096,4096),'Stab':(2048,2048),'Fin_L':(3072,1280),'Fin_R':(3072,1280),'Radome':(1280,2048),'Alloy':(1024,3072),'Nozzle':(2048,1536)}
 w,h=[int(i*scale) for i in wh[layer]];im=Image.new('RGB',(w,h),W);dr=ImageDraw.Draw(im)
 poly=dr.polygon
 if layer=='Hull':
  ft=uvxy(fuse_uv,im.size)
  def stamp(p,s,c=R):poly([ft(x,s*theta(x,z)) for x,z in p],fill=c)
  def wedge(a,b,s,left,right,col=R,n=80):
   xs=seq(a,b,n)
   stamp([(x,left(x)) for x in xs]+[(x,right(x)) for x in xs[::-1]],s,col)
  for s in (-1,1):
   # dorsal vermilion flash
   bands=[(.28,0),(.61,.111),(1.17,.255),(1.52,.434),(2.02,.686),(2.48,.765),(2.83,.814),(3.63,.784),(4.38,.696),(5.6,.58),(7.58,.493),(8.32,.479),(8.57,.497),(8.647,.501),(8.794,.35),(8.965,.231),(9.038,.170),(9.13,.09)]
   xs=seq(.28,9.13,295)
   poly([ft(x,s*curve(x,bands)[0]) for x in xs]+[ft(9.13,0),ft(.28,0)],fill=R)
   # Forward swallowtail arrow
   def upper(x):return mix(1.786,1.864,clamp((x-.041)/2.064))
   def lower(x):return mix(1.786,1.618,clamp((x-.041)/2.064))
   wedge(.041,1.795,s,upper,lower)
   wedge(1.791,2.098,s,upper,lambda x:mix(1.744,1.864,(x-1.791)/.307),n=20)
   wedge(1.791,2.098,s,lambda x:mix(1.744,1.618,(x-1.791)/.307),lower,n=20)
   # Red side line and tapered belly pinstripe
   wedge(3.013,8.92,s,lambda x:1.64+.142*max(0,(4.21-x)/1.197)-.008*(x-3.013),lambda x:1.56+.046*step(x,3.013,4.59)-.006*(x-3.013))
   wedge(.03,5.145,s,lambda x:1.104+.018*step(x,.05,2.32),lambda x:1.091-.016*step(x,.21,2.5)+.03*step(x,3.33,5.145))
   # Hand plotted tall narrow factory numerals, with interrupted strokes.
   def number(x0,d,width):
    def p(x,y):
     x=x0+x*width
     if s>0:x=2.187+2.951-x
     z=1.462+(1-y)*.495
     return (x,z)
    def fill(points):
     ring=[]
     for a,b in zip(points,points[1:]+points[:1]):
      ring.extend(p(mix(a[0],b[0],t),mix(a[1],b[1],t)) for t in seq(0,1,8)[:-1])
     stamp(ring,s)
    if d==1:fill([(0,0),(1,0),(1,1),(0,1)])
    if d==3:
     fill([(0,.195),(0,.047),(.107,0),(.91,0),(1,.047),(1,.411),(.897,.5),(1,.56),(1,.951),(.9,1),(.103,1),(0,.955),(0,.804),(.247,.804),(.247,.891),(.744,.891),(.744,.592),(.645,.555),(.306,.555),(.306,.436),(.632,.436),(.744,.393),(.744,.11),(.247,.11),(.247,.195)])
    if d==9:
     fill([(.48,0),(.89,0),(1,.049),(1,.951),(.897,1),(.11,1),(0,.955),(0,.77),(.25,.77),(.25,.884),(.748,.884),(.748,.594),(.529,.594),(.529,.476),(.748,.476),(.748,.112),(.48,.112)])
     fill([(.445,0),(.445,.112),(.255,.112),(.255,.476),(.49,.476),(.49,.594),(.11,.594),(0,.545),(0,.049),(.11,0)])
   number(2.187,1,.071);number(2.358,3,.248);number(2.692,9,.259)
 elif layer.startswith('Fin'):
  s=-1 if layer.endswith('L') else 1
  xy=uvxy(lambda x,z:fin_uv(x,z,s),im.size)
  poly([xy(x,z) for x,z in [(7.8,2.169),(8.707,2.196),(10.162,2.958),(11.822,3.929),(12.2,4.2),(7.9,4.2)]],fill=R)
  # Slender italic J7FS from period photographs, painted upright on both sides
  def glyph(points):
   def to(a,b):
    x=(a+.148*(1-b))*.428
    return xy(10.394+x if s<0 else 11.491-x,3.215-.441*b)
   if len(points)>5:
    for i in range(3):
     points=[points[0]]+[(mix(a[0],b[0],t),mix(a[1],b[1],t)) for a,b in zip(points,points[1:]) for t in (.25,.75)]+[points[-1]]
   a=[to(*pt) for pt in points];ww=round(.047*w/5.03)
   dr.line(a,fill=R,width=ww,joint='curve')
  glyph([(.434,.018),(.434,.798),(.406,.904),(.32,.961),(.223,.97),(.041,.97)])
  glyph([(.58,.066),(1.055,.066),(1.055,1.)])
  glyph([(1.301,1.),(1.301,.064),(1.792,.064)])
  glyph([(1.30,.507),(1.719,.507)])
  glyph([(2.386,.114),(2.284,.065),(2.139,.048),(2.003,.067),(1.924,.135),(1.906,.237),(1.946,.33),(2.242,.586),(2.315,.687),(2.33,.785),(2.306,.879),(2.217,.952),(2.068,.969),(1.945,.952),(1.841,.892)])
 elif layer in ('Wings','Stab'):
  main=layer=='Wings';bounds=wing_bounds if main else stab_bounds
  xy=uvxy(wing_uv if main else stab_uv,im.size)
  r0,r1=(.442,WEND) if main else (.41,STEND)
  for d in [-1,1]:
   ys=seq(r0,r1,180)
   width=(.07 if d>0 else .174) if main else (.105 if d>0 else .174)
   poly([xy(y,bounds(y)[0]+width+(.074 if main else .056)*step(y,r1-.49,r1),d) for y in ys]+[xy(r1,3 if main else 9,d),xy(r0,3 if main else 9,d)],fill=R)
   wtip=.032 if main else .042
   poly([xy(y,x,d) for y,x in [(r1-wtip,3 if main else 9),(r1+.035,3 if main else 9),(r1+.035,14),(r1-wtip,14)]],fill=R)
 elif layer=='Radome':im.paste((68,87,47),(0,0,w,h))
 elif layer=='Alloy':im.paste((116,110,104),(0,0,w,h))
 elif layer=='Nozzle':im.paste((108,98,87),(0,0,w,h))
 return im
LAYERS=['Hull','Wings','Stab','Fin_L','Fin_R','Radome','Alloy','Nozzle']
if __name__=='__main__':
 for name in LAYERS:
  base=livery(name,float(sys.argv[1]) if len(sys.argv)>1 else .5);base.save(DIR/('J7FS_'+name+'.png'))
  print(name,base.size)
