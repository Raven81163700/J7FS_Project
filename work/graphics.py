from toolkit import *
# Meter-scale inscriptions from the service atlas. The factory number, flashes
# and fin lettering are painted directly in the skin textures.
def sign(q,i,fn,width,n=6,ny=3):
 def uv(u,v):return ((i%4+.5+.984*u)/4.,(13-i//4+.5+.968*v)/14.)
 h=width*.2944
 q.grid(seq(-.5,.5,n),seq(-.5,.5,ny),lambda u,v:fn(u*width,v*h),'Placards',uv)
def build():
 for s in SIDES:
  q=Mesh()
  def barrel(i,x,t,width):
   r=sect(x)[1]
   sign(q,i,lambda u,v:body(x-s*u,s*(t-v/r),.00135),width)
  # Nose static heads, intake, hood, servicing and ground-handling points.
  barrel(0,.143,2.096,.120)
  barrel(5,.334,1.179,.075)
  barrel(8,2.745,.904,.132)
  barrel(9,3.409,.857,.081)
  barrel(14,3.517,1.941,.063)
  barrel(13,4.549,1.231,.060)
  barrel(4,5.362,.609,.069)
  barrel(4,6.985,.61,.064)
  barrel(4,7.869,.739,.070)
  barrel(11,7.558,1.065,.075)
  barrel(1,11.012,1.262,.106)
  barrel(7,10.694,.965,.067)
  q.finish('01 | Ground service & warnings'+side_name(s),'Markings')
  q=Mesh()
  for x,y,w in [(5.87,1.08,.101),(7.929,1.692,.12),(8.134,2.691,.108)]:
   sign(q,2,lambda u,v:wing(s*(y-v),x-s*u,1,.001),w)
  sign(q,6,lambda u,v:wing(s*(.875-v),7.642+s*u,-1,.001),.093)
  q.finish('02 | No-step & jack point stencils'+side_name(s),'Markings')
  for name,x,y,w in [('04 | Flap stencil',8.905,1.202,.103),('05 | Aileron stencil',8.866,2.562,.105)]:
   q=Mesh()
   sign(q,2,lambda u,v:wing(s*(y-v),x-s*u,1,.001),w)
   q.finish(name+side_name(s),'Markings')
  q=Mesh()
  for x,y,w in [(11.465,.99,.089),(12.253,1.64,.097)]:
   sign(q,2,lambda u,v:stab(s*(y-v),x-s*u,1,.00092),w)
  q.finish('06 | Stabilator stencil'+side_name(s),'Markings')
  q=Mesh()
  sign(q,7,lambda u,v:fin(10.78-s*u,2.49+v,s,.0011),.062)
  q.finish('03 | Fin inspection lock'+side_name(s),'Markings')
 for ob in collections['Markings'].objects:
  if ob.type=='MESH':
   ob.visible_shadow=False
   ob['Documentation']='Small contemporary J-7 style service markings, interpreted.'
