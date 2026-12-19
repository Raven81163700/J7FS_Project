# Palette for areas outside the dedicated skin layout. All sizes in metres.
import numpy as np
palette=[
 ('Rubber','282729',.63,.49,'rubber'),
 ('Sidewall','302f30',.59,.49,'rubber'),
 ('Tread','1d1d1e',.71,.46,'rubber'),
 ('Hub','69754a',.44,.37,'metal'),
 ('Hose','2a2d2a',.54,.5,'rubber'),
 ('Hydraulic','a5b1b1',.342,.72,'metal'),
 ('Duck egg','a2afa9',.428,1.17,'paint'),
 ('Cool grey','7c8789',.43,.784,'metal'),
 ('Belly primer','86958c',.52,.955,'paint'),
 ('Satin alloy','acada9',.464,.817,'metal'),
 ('Steel','575a5c',.355,.805,'metal'),
 ('Titanium','8a8a88',.37,.935,'metal'),
 ('Machined','bec1c0',.299,.603,'metal'),
 ('Aluminum','acaead',.337,.689,'metal'),
 ('Graphite','202629',.467,.498,'paint'),
 ('Jade','557573',.444,.556,'paint'),
 ('Panel','252e30',.449,.614,'paint'),
 ('Tub','486465',.516,.942,'paint'),
 ('Olive web','99906a',.741,.31,'strap'),
 ('Khaki','827953',.679,.406,'canvas'),
 ('Olive drab','686b4e',.73,.343,'canvas'),
 ('Head pad','312b26',.49,.269,'leather'),
 ('Leather','433930',.565,.221,'leather'),
 ('Off white','d9dbd5',.41,1.61,'fair'),
 ('Fairing','d9dbd6',.422,1.52,'fair'),
]
def textures():
 from PIL import Image,ImageDraw,ImageFilter
 from pathlib import Path
 root=Path(__file__).parent/'textures'/'J7FS_Detail'
 size=640
 rng=np.random.default_rng(714)
 def field(w,h=None):
  x=rng.standard_normal((h or w,w),dtype=np.float32)
  return np.array(Image.fromarray(x).resize((size,size),Image.Resampling.BICUBIC))
 def im(arr):return Image.fromarray(np.clip(np.round(arr),0,255).astype('uint8'))
 out=Image.new('RGB',(size*5,)*2);rr=Image.new('L',out.size);nm=Image.new('RGB',out.size)
 X,Y=np.meshgrid(np.arange(size,dtype=np.float32),np.arange(size,dtype=np.float32))
 for i,(name,h,r,s,kind) in enumerate(palette):
  base=np.array(list(bytes.fromhex(h)),dtype=np.float32).reshape(1,1,3)
  n1=field(12);n2=field(29);n3=field(5);n4=field(82);n5=field(257);n6=field(size);n7=field(50,343)
  rgba=base
  if kind=='metal':
   # Cast metal with tool marks and small scuffs.
   haze=2.7*n1+1.5*n2+1.5*n3+1.59*n4+2.3*n7+1.45*n6
   sp=Image.new('L',(size,)*2);dr=ImageDraw.Draw(sp)
   for j in range(168):
    a,b=rng.integers(0,size,2)
    dr.line((a,b,a+rng.integers(4,75),b+rng.integers(-11,12)),int(rng.uniform(5,36)),1)
   scratches=np.array(sp.filter(ImageFilter.GaussianBlur(.63)),dtype=np.float32)
   grime=np.clip(n2+.51*n3+.45*n5+.18*n6-1.6,0,2.9)
   haze+=scratches*.75-grime*8.5
   rough=255*r+3.03*n3+4.78*n1+3.63*n4+2.9*n7+3.55*n5-1.91*scratches+12.*grime
   height=.019*n6+.023*n5+.0061*n7+scratches*.0028-.009*grime
  if kind=='rubber':
   pattern=field(8,126)
   haze=2.03*n3+1.53*n1+1.87*n2+1.44*n4+1.33*n5+.826*n6+.78*pattern
   rough=255*r+7.3*n2+4.28*n4+4.68*n5+5*n6-3.45*n3
   height=.03*n5+.021*n6+.037*n4+.023*pattern
  if kind in ['strap','canvas','leather']:
   weave=0
   if kind=='strap':weave=.59*np.sin(2*np.pi*X/2.92)+.34*np.sin(2*np.pi*Y/4.3+.48*n1)+.58*np.sin(2*np.pi*(X+Y)/6.12)
   if kind=='canvas':weave=.66*np.sin(X*2.32+n2*.23)*np.sin(Y*1.97+n2*.25)+.32*np.sin(2.69*Y+n4*.6)
   if kind=='leather':weave=-1.475*np.exp(-(n4*6.6+.28*n6)**2)
   haze=2.79*n3+2.29*n2+1.33*n4+1.69*n6+1.89*n5+9.14*weave
   rough=255*r+9*n1+5.6*n2+5*n3+3.54*n5+3.64*n6+8.3*weave
   height=.094*weave+.038*n5+.052*n4+.026*n6
  if kind in ['paint','fair']:
   haze=2.4*n3+1.7*n1+1.53*n4+1.22*n5+.86*n6
   rough=255*r+5.7*n1+3.2*n4+3.05*n5+1.65*n6
   height=.019*n5+.012*n6+.014*n4
   if kind=='fair':haze*=.73;height*=.78
  stain=np.maximum(0,.47*n3+.48*n4+.35*n5+.75*n2-1.6)
  haze-=stain*(3.6+base.mean()/50)
  col=base+haze[:,:,None]*np.array((.93,.978,1.062))
  if kind=='rubber':col+=np.maximum(0,n2+n1*.4-1.06)[:,:,None]*np.array((4.7,4.1,2.96))
  dy,dx=np.gradient(height)
  den=127.5/np.sqrt(1+dy*dy+dx*dx)
  nrm=np.stack((127.5-den*dx,127.5+den*dy,127.5+den),axis=2)
  p=(size*(i%5),size*(i//5))
  out.paste(im(col),p);rr.paste(im(np.round(rough/3)*3),p);nm.paste(im(np.round(nrm/2)*2),p)
 for f,suf in [(out,''),(rr,'_R'),(nm,'_N')]:f.save(str(root)+suf+'.png',compress_level=5)
if __name__=='__main__':textures()
