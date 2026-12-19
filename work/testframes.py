from framing import *
pdict={'a':(42,17,28,1.90),'b':(48,23,30,1.75),'c':(39,27,23,1.60),'d':(54,19,24,1.84),'e':(50,29,29,1.77),'f':(45,13,20,1.97),'g':(51,20,31,1.96),'h':(49,18,24,1.90),'r':(39,-9,26,2.15)}
for c in pdict:
 for i in range(5):studio.views[c+str(i)]=orbit(*pdict[c])
old=studio.setview
xyz=positions()
def setview(n,w):
 old(n,w)
 lighting(sc,int(n[1]))
 fit(sc,xyz,.903,.805,.009)
studio.setview=setview
