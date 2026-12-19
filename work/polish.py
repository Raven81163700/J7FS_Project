from toolkit import *
import numpy as np
def smooth(value,a,b):
 t=np.clip((value-a)/(b-a),0,1)
 return (3-2*t)*t*t
# A small profile correction from the calibrated 139 port photograph. Keep
# instruments, operating heads, the seat and other pressings rigid.
def lift(x,z):
 swell=(.026*smooth(x,.07,1.49)+.062*smooth(x,1.24,2.54)+.048*smooth(x,2.3,3.918))*(1-smooth(x,4.093,10.3))
 return swell*smooth(z,1.786,2.325)*(1-(.439-.394*smooth(x,3.989,4.258))*smooth(z,2.282,2.814))-.047*np.maximum(z-2.347,0)*smooth(x,9.14,10.5)
def profile():
 for group in groups:
  for ob in collections[group].objects:
   if ob.type!='MESH':continue
   if group=='Cockpit' and not ob.name.startswith('01 | Tub'):
    nr=int(ob.name[:2])
    if 2<=nr<=10:ob.location.z+=.033
    elif nr>=16:ob.location.z+=.051
    continue
   mesh=ob.data
   v=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',v);v=v.reshape((-1,3))
   ox,oy,oz=tuple(ob.location)
   x=v[:,0]+ox;z=v[:,2]+oz
   if z.max()<1.78:continue
   adj=float(lift(ox,oz)) if oz>1.78 else 0
   v[:,2]+=lift(x,z)-adj;ob.location.z+=adj
   mesh.vertices.foreach_set('co',v.ravel());mesh.update()
def hinge():
 # The hood opens about a transverse inspection pivot on the aft bow.
 p=V((3.692,0,2.804))
 q=Mesh()
 q.rod(p-ey*.076,p+ey*.076,.0062,'Titanium',16,bevel=.001)
 for s in SIDES:
  q.rod(p+ey*s*.037,p+ey*s*.07,.0087,'Red oxide',20)
  q.beam(p+ey*.052*s,p+ey*.052*s+ex*.041-ez*.003,.026,.009,'Red',ey)
  q.bolt(p+ey*.076*s,ey*s,.0048,'Aluminum')
 q.finish('05B | Crown pivot','Canopy')
 q=Mesh();q.rod(p-ey*.035,p+ey*.035,.0097,'Steel',20,bevel=.0016)
 q.beam(p,p-ex*.025-ez*.001,.053,.008,'Steel',ey)
 q.finish('02C | Crown hinge tongue','Canopy')
def build():
 profile();hinge()
