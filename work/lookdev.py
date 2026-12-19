from portrait import *
spec={'a':(46.8,20.7,24.7,1.843),'b':(46.5,23.4,22.71,1.795),'c':(48.9,22.47,27.05,1.805),'d':(51.43,23.9,23.48,1.822),'e':(43.2,18.76,21.4,1.863),'f':(38,18,19,1.77),'h':(54,28.5,31.5,1.879),'g':(59.17,16.8,25.78,2.),'k':(45.31,28.54,25.17,1.64),'x':(54,15,18.6,2.09),'r':(-48.2,23.29,25.1,1.80)}
for c in spec:
 for i in range(7):studio.views[c+str(i)]=orbit(*spec[c])
old=studio.setview;xyz=positions()
def setview(n,w):
 old(n,w);lights(sc,int(n[1]))
 fit(sc,xyz,.894,.81,.005,0.)
studio.setview=setview
