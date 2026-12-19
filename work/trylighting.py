from tune import *
import toolkit
toolkit.collections['Studio']=bpy.data.collections['Studio | Preview']
spec={'h':(47.63,21.34,25.50,1.818182),'i':(49.03,22.37,24.01,1.812),'j':(44.76,19.03,23.69,1.868),'k':(48.85,25.95,29.45,1.761)}
old=studio.setview;pts=positions()
def setview(n,w):
 for o in tuple(toolkit.collections['Studio'].objects):
  if 'Bounce |' in o.name:bpy.data.objects.remove(o,do_unlink=True)
 preview(sc,int(n[1]))
 old(orbit(*spec[n[0]]),w)
 fit(sc,pts,.894,.812,.005,0.)
studio.setview=setview
