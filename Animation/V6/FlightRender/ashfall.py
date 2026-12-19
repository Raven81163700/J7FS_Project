from flight import *
rng=np.random.default_rng(38956)
# Windborne debris advected through world space. Higher frequency for char flakes, long settling time for dust.
seed=rng.random((5700,7))
def draw(t,eye,cam,scene,puff,strip,glow,hits):
 if t<24:
  q=seed
  life=(q[:,2]+t*(.048+.052*q[:,5]))%1
  x=(q[:,0]*520+84-t*(1.5+q[:,3]*1.73)+.72*np.sin(2.35*t+q[:,5]*33)+395)%520-395
  y=q[:,1]*53-26+np.sin(t*1.78+q[:,4]*33)*.69+t*.32
  z=(1-life)*(4.7+q[:,6]*9)+.42*np.sin(t*2.58+q[:,5]*97)
  world=np.stack((x,y,z),axis=1)
  local=(world-eye)@cam[:3,:3]
  I=np.flatnonzero((local[:,2]<-1.6)&(local[:,2]>-52)&(np.abs(local[:,0])<-local[:,2]*.61)&(np.abs(local[:,1])<-local[:,2]*.37))
  for i in I:
   p=world[i];a=q[i];h=life[i]
   w=(.010+a[4]**3*.033)*min(1,-local[i,2]/7)
   delta=v(-.047-.036*a[3],.004+.018*cos(t*2+i),-.015+.021*sin(2.58*t+a[5]*97))
   strip(p,p+delta,w*.56,w,8,(.3+.53*a[6])*S(.01,.12,h)*(1-S(.89,1,h)),a[4],a[0])
  for i in range(43):
   x=-11*i+66-1.18*t
   y=9+11*sin(i*2.18)+t*.48
   puff(v(x,y,.46+1.29*sin(i*3.1+t*.54)),3.3+2.1*cos(i*2.4),2,.085+.075*sin(i*3.59)**2,i,.18)
  if 15.3<t<22.96:
   for i in range(36):
    a=(i//2+.25)*.055;u=t-a
    side=1 if i%2 else -1
    p=track(u)+v(8+5*a,side*(2.5+5.7*a),.08+1.04*a)
    puff(p,.43+2.75*a,2,.27*S(15,19.4,t)*S(22.55,21.91,u)*(1-a),i,.1)
 for j,(x,y,z,r) in enumerate(np.array(scene['fires']).reshape(-1,4)):
  p=v(x,y,z);d=np.linalg.norm(p-eye)
  if d>=2350:continue
  if r>5 and d<2100 and j%3!=0:
   for i in range(5):
    h=i+sin(.26*t+j)*.45
    puff(p+r*v(-1.51*h-.9,.63*h,.84+.14*h),r*(2.91+.34*i),2,.215-.019*i,4*j+i,.15)
  if d>165:continue
  for i in range(42):
   a=seed[43*j+i];h=(t*(.52+a[2]*.78)+a[1])%1
   p1=p+r*v((a[3]-.5)*2.2-h*(1.3+a[4]*2)+.2*sin(7*h+i),a[0]-.3+h*.7,.18+(2.95+2*a[5])*h-1.79*h*h)
   w=.009+.038*a[2]
   strip(p1,p1+v(-.033-.078*h,.016,.119*(1-h)),w*.5,w,5,(3+9*a[4])*S(.04,.17,h)*S(1,.51,h),i,a[4]*.7)
  for i in range(6):
   h=(.31*t+.177*i+j*.23)%1
   pos=p+r*v(-h*4.85+.7*sin(i),cos(i*2)+2*h,h*1.3)
   puff(pos,(.59+1.7*h)*r,2,.19*sin(pi*h),j+i*.26,.21)
 for stamp,p,r in hits:
  age=t-stamp
  if 0<age<5 and p[2]<10:
   for i in range(27):
    a=i*2.4;m=r*(.54+3.72*(1-exp(-age*1.48)))*(.83+.19*sin(5.7*i))
    q=p+v(m*sin(a)-2.8*age,m*cos(a)+age*.78,r*age*exp(-age*.86)*(.61+.8*abs(sin(i))))
    puff(q,r*(.42+.86*sqrt(age)),2,.58*S(0,.19,age)*S(4.85,1.24,age),i,.02)
