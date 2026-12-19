"""Native 3D camera moves. Each frame is rendered independently in Cycles."""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
fps=24
cuts=[
 ('139',72,((-13.8,-16.2,4.4),(4.82,0,1.64),58),((-8.7,-20,1.06),(5.12,0,1.79),53)),
 ('Profile',48,((.8,-8.35,1.6),(2.65,-.12,1.73),48),((2.95,-6.7,.31),(3.27,-.25,1.52),54)),
 ('Port',72,((1.02,-3.25,.46),(3.43,-.5,1.26),60),((3.24,-3.45,-.98),(3.51,-.54,1.20),54)),
 ('Lip',72,((1.23,-1.10,.67),(2.91,-.51,1.18),86),((1.88,-1.84,.98),(3.02,-.52,1.178),72)),
 ('Pair',48,((2.14,-.16,-1.85),(3.38,0,1.17),36),((2.14,.16,-1.85),(3.38,0,1.17),36)),
 ('Starboard',48,((3.64,3.95,-.42),(3.52,.5,1.19),53),((1.14,3.55,.72),(3.51,.52,1.22),57)),
 ('Below',72,((-6.5,-16,-6.1),(5.02,0,1.47),45),((-12.6,-14.9,-2.1),(4.7,0,1.63),52))]
def sample(a,b,t):
 t=t*t*(3-2*t)*.68+t*.32
 return (V(a[0]).lerp(V(b[0]),t),V(a[1]).lerp(V(b[1]),t),a[2]*(1-t)+b[2]*t)
if __name__=='__main__':
 setup();i=0
 f=C/'Film';f.mkdir(exist_ok=True)
 for k,n,a,b in cuts:
  if os.getenv('PROOF'):
   for j,t in enumerate((0,.5,1)):shot(C/(k+str(j)+'.jpg'),sample(a,b,t),640,4)
   continue
  for j in range(n):
   p=f/('%04d.jpg'%i)
   if not p.exists():shot(p,sample(a,b,j/(n-1)),1920,8)
   i+=1
