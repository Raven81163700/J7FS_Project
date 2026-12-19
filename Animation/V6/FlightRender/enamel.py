"""Rebuild worn 139 atlases from original J7FS_*.png in source directory. PNG data maps are linear."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
def sat(x):return np.clip(x,0.,1.)
def bake(src,dst,name,seed):
 rng=np.random.default_rng(seed)
 key='J7FS_'+name
 col=Image.open(src/(key+'.png')).convert('RGB')
 nrm=Image.open(src/(key+'_N.png')).convert('RGB')
 rough=Image.open(src/(key+'_R.png')).convert('L')
 W,H=col.size;w=W//2;h=H//2
 X=np.arange(w,dtype='f')[None,:]/w;Y=np.arange(h,dtype='f')[:,None]/h
 def noise(i,j):
  m=Image.fromarray(rng.integers(0,256,(j,i),dtype='uint8'))
  return np.array(m.resize((w,h),Image.Resampling.BICUBIC),'f')/255
 def blur(a,r):return np.array(Image.fromarray((sat(a)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),'f')/255.
 def bell(a,b,c):return np.exp(-((a-b)/c)**2)
 def trail(a,b,l,t,sl=0):
  u=(X-a)/l
  return np.exp(-np.abs(u)*np.where(u<0,13.,1.7).astype('f'))*bell(Y,b+sl*(X-a),t*(1+sat(u)))
 # Follow actual rivets, relief and access-panel contours in tangent-space maps
 nm=np.asarray(nrm.resize((w,h)),'f')
 seam=sat((np.max(abs(nm[:,:,:2]-127.5),2)-1.6)/10.)
 low=noise(22,12);cloud=.49*low+.31*noise(73,39)+.2*noise(236,122)
 flow=.34*noise(12,178)+.38*noise(43,432)+.28*noise(121,830)
 grit=noise(w,h)
 edge=blur(seam,2.1);grime=blur(seam,9)
 # Advect from fasteners, with different decay lengths
 streak=np.zeros_like(seam)
 for shift in (1,2,4,8,16,32,64):
  base=blur(seam,1.5+shift*.045)
  streak[:,shift:]+=base[:,:-shift]/7
 oil=np.zeros_like(seam);wear=seam*.47
 fade=cloud**2
 dust=.028+.18*grime+.18*edge+.125*streak
 smoke=.017
 if name=='Hull':
  a=np.minimum(Y,1-Y)
  root=bell(a,.235,.077)*bell(X,.63,.22)
  belly=bell(a,.015,.155)
  intake=bell(X,.035,.045)*bell(a,.15,.19)
  dust+=.12*root+.063*belly+.125*intake
  smoke=.25*sat((X-.787)/.214)**2+.052*bell(X,.87,.11)*bell(a,.14,.11)
  wear=wear+.85*bell(X,.005,.004)
  fade*=.43+1.4*bell(a,.49,.145)
  for side in [1,-1]:
   for x,y,l,k in [(.08,.378,.09,1),(.129,.193,.116,.8),(.26,.127,.06,.5),(.33,.291,.13,.85),(.418,.324,.14,.6),(.474,.411,.095,.45),(.55,.371,.091,.72),(.604,.17,.147,.85),(.64,.372,.084,.5),(.718,.34,.10,1),(.765,.191,.143,.77),(.798,.134,.18,.83),(.869,.365,.095,.86),(.954,.298,.088,.95),(.944,.15,.065,.54)]:
    y=y if side==1 else 1-y
    for j in range(5):
     oil+=trail(x+rng.normal(0,.002),y+rng.normal(0,.005),l*rng.uniform(.44,1.42),rng.uniform(.0008,.0045),-.031*side)*rng.uniform(.05,.32)*k
 elif name in ('Wings','Stab'):
  a=abs(Y-.5)
  dust+=.114*bell(a,.05,.095)+.057*bell(X,.87,.054)
  wear=wear+.99*bell(a,.004+.53*X,.005)
  smoke=.055*bell(a,.048,.1)*sat((X-.46)*3)
  for j in range(24):
   x,y=rng.choice([.843,.62,.455,.292]),rng.uniform(.045,.43)
   if y>x*.5:continue
   oil+=trail(x,.5+(-1)**j*y,.145,.0025,.006)*rng.uniform(.14,.38)
  for y in [.087,.21,.274]:
   for k in [-1,1]:oil+=trail(.864,.5+k*y,.093,.0036)*.34
 elif 'Fin' in name:
  dust+=.105*bell(Y,.777,.098)
  wear=wear+.81*bell(Y,1.055-X*1.31,.011)
  for x,y in [(.747,.233),(.693,.4),(.63,.577),(.60,.745),(.44,.66),(.28,.75)]:oil+=.29*trail(x,y,.135,.004,-.019)
 elif name in ('Alloy','Nozzle'):
  smoke=.21+.12*flow;dust*=.28
 else:dust*=.67
 # Tiny scuffs originate only from relief or a leading edge
 cuts=Image.new('L',(w,h));draw=ImageDraw.Draw(cuts)
 ys,xs=np.where(wear>.29)
 if len(xs):
  for i in rng.integers(0,len(xs),int(w*h/11000)):
   x,y=int(xs[i]),int(ys[i])
   draw.line((x,y,x+int(rng.integers(2,15)),y+int(rng.integers(-3,4))),fill=int(rng.uniform(90,240)))
 cut=np.asarray(cuts,'f')/255
 chips=sat((wear*grit*(.56+cloud)-.31)*3.3+cut)
 dust*=.26+1.06*cloud+.41*grit
 smoke=smoke*(.18+1.05*flow+.65*cloud)
 oil=sat((oil+.18*streak)*(.31+1.32*flow+.23*grit))
 def up(a):return Image.fromarray(a.astype('f')).resize((W,H),Image.Resampling.BILINEAR)
 maps=list(map(up,[dust,oil,smoke,fade,chips]))
 for y in range(0,H,256):
  rect=(0,y,W,min(H,y+256))
  b=np.array(col.crop(rect),'f');r=np.array(rough.crop(rect),'f');n=np.array(nrm.crop(rect),'f')
  d,o,s,f,c=[np.array(a.crop(rect)) for a in maps]
  protect=sat((b[:,:,0]-b[:,:,1]-25)/98)
  d*=1-.52*protect;o*=1-.66*protect;s*=1-.63*protect;c*=1-.65*protect
  def mix(k,target):b[:]+=(np.array(target,'f')-b)*k[:,:,None]
  mix(.113*f,[230,216,192]);mix(d,[85,67,50]);mix(s,[29,28,27]);mix(o,[39,31,23]);mix(.72*c,[149,155,152])
  r+=d*147+s*92+f*20-o*116-c*42
  dy,dx=np.gradient(c*13+o*3-d*5)
  n[:,:,0]+=dx;n[:,:,1]-=dy
  for im,a in [(col,b),(rough,r),(nrm,n)]:im.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),rect)
 for im,post in [(col,''),(rough,'_R'),(nrm,'_N')]:im.save(dst/(key+post+'.png'),compress_level=3)
 print(name,flush=True)
if __name__=='__main__':
 import sys
 a,b=map(Path,sys.argv[1:3]);b.mkdir(exist_ok=True)
 for i,k in enumerate(['Hull','Wings','Fin_L','Fin_R','Stab','Alloy','Nozzle','Radome']):bake(a,b,k,774+i)

