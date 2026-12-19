"""Paint process. Dimensions in metres; normal and roughness layers share the enamel UV layout."""
from paint import *
import time,gc
random.seed(35139)
P=Path(__file__).parent
def curve_points(pts,r=None,steps=6):
 if not r:return pts
 out=[]
 for a,b,c in zip(pts[-1:]+pts[:-1],pts,pts[1:]+pts[:1]):
  x0,y0=lerp3(b,a,min(.44,r/max(.0001,length(a,b))))
  x1,y1=lerp3(b,c,min(.44,r/max(.0001,length(b,c))))
  out.extend((cubic(x0,b[0],b[0],x1,d),cubic(y0,b[1],b[1],y1,d)) for d in seq(0,1,steps))
 return out
def oval(x,y,w,h,n=38,p=1,a=0):
 return [(x+.5*w*pow_s(cos(t),p)*cos(a)-.5*h*pow_s(sin(t),p)*sin(a),y+.5*w*pow_s(cos(t),p)*sin(a)+.5*h*pow_s(sin(t),p)*cos(a)) for t in seq(0,2*pi,n)[:-1]]
def boxring(x,y,w,h,r=.015,a=0):
 return curve_points([(x+b*w*.5*cos(a)-d*h*.5*sin(a),y+b*w*.5*sin(a)+d*h*.5*cos(a)) for b,d in [(-1,-1),(1,-1),(1,1),(-1,1)]],r)
def walk(pts,pitch,offs=0,shrink=.006):
 # uniformly spaced points at a constant distance from the seam
 items=[(a,b,length(a,b)) for a,b in zip(pts,pts[1:]) if length(a,b)>.00001]
 le=sum(z for a,b,z in items)
 if le<.019:return
 n=max(1,round((le-2*shrink)/pitch))
 d0=0;it=0
 for target in seq(shrink,le-shrink,n):
  while it+1<len(items) and d0+items[it][2]<target:d0+=items[it][2];it+=1
  a,b,ll=items[it];q=clamp((target-d0)/ll);dx=(b[0]-a[0])/ll;dy=(b[1]-a[1])/ll
  yield mix(a[0],b[0],q)-dy*offs,mix(a[1],b[1],q)+dx*offs
def noise(size,w,h,seed):
 rng=np.random.default_rng(seed)
 a=rng.normal(128,35,(max(1,h),max(1,w))).clip(0,255).astype('uint8')
 return Image.fromarray(a).resize(size,Image.Resampling.BILINEAR if w>=size[0]*.30 else Image.Resampling.BICUBIC)
def wash(im,r):
 return im.filter(ImageFilter.GaussianBlur(r))
def F(im,b):return np.asarray(im.crop(b),dtype=np.float32)
def Q(a):return Image.fromarray(np.uint8(a.clip(0,255)+.49))
def fld(im,b):return (F(im,b)-128)/34
class Atlas:
 def __init__(self,name,scale=1):
  self.name=name
  f=1.5 if name in ('Hull','Fin_L','Fin_R') else 1
  self.im=livery(name,scale*f)
  if f!=1:self.im=self.im.resize(tuple(round(v/f) for v in self.im.size),Image.Resampling.LANCZOS)
  self.sz=self.im.size;self.W,self.H=self.sz
  self.direct=ImageDraw.Draw(self.im)
  self.masks={};self.tools={}
  for key,zero in [('line',0),('depth',128),('tint',128),('run',0),('scuff',0),('extra',0),('rim',0)]:
   im=self.masks[key]=Image.new('L',self.sz,zero)
   self.tools[key]=ImageDraw.Draw(im)
  self.rng=random.Random(913)
  self.count=0
  self.seed=79+sum(map(ord,name))
 def layout(self,px,fun):
  self.px=px;self.xy=uvxy(fun,self.sz)
 def path(self,key,pts,col,width,close=False):
  seq0=[self.xy(*v) for v in pts]
  if close:seq0.append(seq0[0])
  if key=='paint':d=self.direct
  else:d=self.tools[key]
  d.line(seq0,col,max(1,round(width*self.px)),joint='curve')
 def fill(self,pts,col,key='tint'):
  ch=self.direct if key=='paint' else self.tools[key]
  ch.polygon([self.xy(*v) for v in pts],fill=col)
 def streak(self,x,y,L=.1,w=.009,value=42,dir=0):
  u,v=cos(dir),sin(dir)
  for i in range(4):
   t=self.rng.gauss(0,w*.36)
   pts=[(x+u*d-v*t,y+v*d+u*t) for d in [0,self.rng.uniform(.23,1.11)*L]]
   self.path('run',pts,int(value*self.rng.uniform(.46,1)),w*random.uniform(.2,.9))
 def grime(self,pts,intensity=47,w=.018):
  self.path('extra',pts,intensity,w)
 def chip(self,x,y,amount=1):
  i=self.rng
  l=i.uniform(.0035,.0117);dx=i.uniform(-.004,.004);a=round(i.uniform(40,159)*amount)
  self.path('scuff',[(x,y),(x+l,y+dx)],a,i.uniform(.001,.0038))
 def dot(self,x,y,r=.0037,contrast=67,screw=False):
  # Countersunk fastener: dark seat, fine lit rim and a shallow centre.
  ix,iy=self.xy(x,y);rad=round(r*self.px)
  if ix<0 or iy<0 or ix>=self.W or iy>=self.H:return
  t=self.tools;cr=self.rng.uniform
  r0=max(1,rad);K=round(contrast*cr(.72,1.22))
  ext=(ix-r0,iy-r0,ix+r0,iy+r0)
  t['line'].ellipse(ext,fill=K)
  t['depth'].ellipse(ext,fill=80 if r0<4 else 58)
  if rad>=2:
   r1=r0-(2 if r0>=5 else 1)
   ext=(ix-r1,iy-r1,ix+r1,iy+r1)
   t['line'].ellipse(ext,fill=round(K*(.20 if not screw else .39)))
   t['depth'].ellipse(ext,fill=118 if not screw else 152)
   t['rim'].arc((ix-r0-1,iy-r0-1,ix+r0+1,iy+r0+1),-153,-26,fill=12)
  if screw:
   a=cr(0,pi);dx=cos(a)*.65*r0;dy=sin(a)*.65*r0
   for u,v in [(dx,dy),(-dy,dx)]:
    p=[(ix+u,iy+v),(ix-u,iy-v)];t['line'].line(p,156,max(1,r0//3));t['depth'].line(p,69,max(1,r0//3))
  if cr(0,1)<.073:self.streak(x,y,cr(.021,.133),cr(.0015,.0045),cr(13,39),cr(-.03,.035))
  if cr(0,1)<.023:self.chip(x,y,.51)
  self.count+=1
 def rivets(self,pts,pitch=.052,offset=0,r=.0034,c=60,screw=False,margin=.022):
  for x,y in walk(pts,pitch,offset,margin):self.dot(x,y,r,c,screw)
 def seam(self,pts,grade=1,rows=1,w=None,pitch=.052,off=.015,c=None):
  if grade:
   ix=min(4,grade);ww=[.0009,.00233,.00316,.0041,.0061][ix] if w is None else w
   self.path('line',pts,c or [0,114,152,171,187][ix],ww)
   self.path('depth',pts,[0,86,56,35,25][ix],ww)
   self.path('extra',pts,[0,22,35,46,56][ix],ww*4.2)
   if grade>=2:
    self.path('rim',[(x-.0016,y-.00255) for x,y in pts],16,.0018)
    for x,y in walk(pts,.148,0,.05):
     if self.rng.random()<.31:self.streak(x,y,self.rng.uniform(.024,.175),.0049,24)
     if self.rng.random()<.16:self.chip(x,y,.7)
  if rows==1 or rows==2:self.rivets(pts,pitch,off,c=57 if grade<2 else 72)
  if rows==-1 or rows==2:self.rivets(pts,pitch,-off,c=59 if grade<2 else 73)
 def panel(self,pts,grade=2,pitch=.081,inset=.016,rad=.00435,bolts=True,tint=None,inside=True):
  for ch,value in [('line',0),('depth',128),('extra',0),('rim',0),('run',0)]:self.fill(pts,value,ch)
  self.fill(pts,tint if tint!=None else self.rng.randint(119,137))
  p=pts+pts[:1]
  self.seam(p,grade,0)
  if not pitch:return
  # inset follows winding order in local coordinates
  area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]))
  off=inset*sgn(area)*(1 if inside else -1)
  self.rivets(p,pitch,off,rad,106 if bolts else 64,bolts,margin=.5*pitch)
 def rect(self,x,y,w,h,r=.022,a=0,**kw):self.panel(boxring(x,y,w,h,r,a),**kw)
 def port(self,x,y,w,h=None,count=6,p=1,a=0,style=0):
  h=h or w
  self.panel(oval(x,y,w,h,40,p,a),grade=2,pitch=0)
  if count:
   for u,v in oval(x,y,w-.023,h-.023,count,p,a):self.dot(u,v,.0046,113,True)
  if style==1:
   self.seam(oval(x,y,w*.60,h*.60,38,p,a)+[(x+.30*w,y)],1,0)
   self.path('line',[(x-w*.17,y),(x+w*.17,y)],126,.0061)
  if style==2:
   for j in [-1,1]:
    self.path('line',[(x-.019,y+.009*j),(x+.021,y+.009*j)],100,.011)
 def write(self):
  save_maps(self)
def save_maps(a):
 nm=a.name
 tag=str(DIR/('J7FS_'+nm));w,h=a.sz;sz=a.sz;seed=a.seed
 print(nm,'Raw map',a.sz,a.count,flush=True)
 hot=nm in ('Nozzle','Alloy')
 cone=nm=='Radome'
 # Ambient crease, subtle dirty edges and varied orange peel in the topcoat
 masks=a.masks
 line=wash(masks['line'],.43)
 cast=wash(masks['line'],3.55)
 extra=wash(masks['extra'],6.4)
 hmap=wash(masks['depth'],.83)
 trail=wash(masks['run'],1.55)
 scuff=wash(masks['scuff'],.58)
 isrim=wash(masks['rim'],.62)
 # irregular rain marks follow barrel and wing chord
 low=noise(sz,w//168,h//142,seed);mid=noise(sz,w//35,h//34,seed+6)
 fine=noise(sz,w//6,h//6,seed+7)
 streak=noise(sz,w//91,h//4,seed+4)
 cross=noise(sz,w//9,h//90,seed+2)
 streak2=noise(sz,w//204,h//22,seed+8)
 noisegen=np.random.default_rng(seed)
 final=Image.new('RGB',sz);normal=Image.new('RGB',sz);rough=Image.new('L',sz)
 for start in range(0,h,160):
  end=min(start+160,h);b=(0,start,w,end);bb=(0,max(0,start-2),w,min(h,end+2))
  grey=F(line,b);shadow=F(cast,b);edge=F(extra,b)
  lowv=fld(low,b);midv=fld(mid,b);finev=fld(fine,b)
  strip=fld(streak,b);strip2=fld(streak2,b);cg=fld(cross,b)
  dust=F(trail,b);fleck=F(scuff,b);rim=F(isrim,b)
  tint=F(masks['tint'],b)-128
  # Knock down repetitive texture, maintain directionality
  coat=F(a.im,b);albedo=coat.mean(axis=2)
  grain=noisegen.standard_normal(albedo.shape,dtype=np.float32)
  if not hot:
   occ=(grey*.811+shadow*.49+edge*.63+dust*.81)*np.clip(1+midv*.093+finev*.11+grain*.064,.54,1.28)
   patina=1.83*lowv+1.28*midv+.77*finev+strip*.67+strip2*1.09+.62*cg+grain*.64
   if cone:patina+=1.32*lowv+.95*midv+cg*.42+strip*.45
   ydiff=np.abs(np.arange(start,end).reshape(-1,1)/h-.5)
   grime=np.zeros_like(albedo)
   if nm=='Hull':
    aft=np.clip((np.arange(w,dtype=np.float32)/w-.60)*2.64,0,1)[None,:]
    grime+=np.clip((ydiff-.22)*3.55,0,1)*np.clip(3.6+2*strip2-1.55*lowv+.7*strip,0,11)
    grime+=aft*(3.8+np.abs(1.9*strip2)+.9*strip+.74*midv)+aft**4*3.3
   if nm in ('Wings','Stab'):grime+=np.float32(np.arange(start,end)[:,None]>h/2)*2.5
   lum=np.minimum(1.,albedo/180+.24)*(patina+tint*.82)+rim*.79
   rr=103+lowv*4.7+midv*4.1+strip*1.88+strip2*2.7+finev*1.9+grain*.86+grey*.26+edge*.17+dust*.36-tint*.43+grime*.74
   if nm in ('Wings','Stab','Fin_L','Fin_R'):occ*=1.22
   if cone:rr-=7
   else:rr-=np.where(coat[:,:,1]<100,6.,0)
   for k,ref in enumerate([154,153,144]):
    co=coat[:,:,k]*(1.-np.minimum(.77,occ*(.00317+.000145*k)))+lum-grime*(.89+.102*k)
    coat[:,:,k]=co+(ref-co)*fleck*.00392
  else:
   # anisotropic grey, bronze, violet, and straw temper bands
   occ=grey*.5+shadow*.31+edge*.358+dust*.77
   u=(np.arange(w)/w)[None,:]
   v=np.arange(start,end)[:,None]/h
   if nm=='Alloy':
    band=np.sin(12*u+4+midv*.094+lowv*.3)*.34-np.sin(u*18-1)*.49
    g=np.exp(-((u-.52)/.133)**2)
    g2=np.exp(-((u-.127)/.062)**2)
    tier=np.cos(v*2*pi*20+.15*midv)
    dark=37*u+12*tier+3*np.sin(v*87)
    tone=15*band+4.6*lowv+3*midv+1.65*finev+4.36*strip+1.74*cg+grain*1.23+6.5*strip2
    rr=96+5.95*lowv+strip*4.55+finev*2.05+10*u+grain*1.2+tier*3+midv*4
   else:
    d=np.mod(u*6,1)
    tone=3*lowv+1.5*midv+3.25*strip+2*cg+5*strip2+grain*1.06
    dark=25*d+11*np.cos(2*pi*v*4)
    g=np.exp(-((d-.388)/.156)**2);g2=np.exp(-((d-.711)/.095)**2)
    rr=117+6.5*lowv+strip*6+finev*2.45+grain*.79
   for k in range(3):
    coat[:,:,k]=coat[:,:,k]+tone-dark-occ+g*[-7,0,17][k]+g2*[14,6,-9][k]+tint
  final.paste(Q(coat),(0,start))
  rough.paste(Q(np.round(rr/2)*2),(0,start))
  m=F(hmap,bb)
  gY,gX=np.gradient(m)
  start0=start-bb[1];h0=end-start
  gY=gY[start0:start0+h0];gX=gX[start0:start0+h0]
  normscale=.0115 if not hot else .0096
  nx=-gX*normscale+.0031*midv+.0035*finev+.0012*grain
  ny=gY*normscale+.0029*lowv+.0022*finev+(.0061 if hot else .0024)*strip
  nz=127.5/np.sqrt(1+nx*nx+ny*ny)
  norm=np.stack((127.5+nx*nz,127.5+ny*nz,127.5+nz),axis=2)
  normal.paste(Q(norm),(0,start))
 for im,ext in [(final,''),(normal,'_N'),(rough,'_R')]:
  im.save(tag+ext+'.png',compress_level=5)
 print(nm,'Finished',time.strftime('%X'),flush=True)
