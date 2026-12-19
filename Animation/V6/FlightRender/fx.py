from combat import *
import moderngl as gl
def init(context,shader,W,H,depth,hdr):
 global ctx,program,buf,va,zbuf,target,plume,jetdraw
 ctx=context;program=shader('fx.glsl','fx.vert')

 zbuf=depth;target=ctx.framebuffer([hdr])
 buf=ctx.buffer(reserve=48*60000,dynamic=True)
 va=ctx.vertex_array(program,[(buf,'4f 4f 4f/i','start','stop','par')])
def draw(args,scene,bind,hdr):
 t=args['T'];eye=args['eye'];cam=args['cam'];m=args['body']
 
 rows=[]
 def engine(p,d,throttle,phase,scale=1.):
  if throttle<.002:return
  ln=scale*(2.48+2.94*throttle+.26*S(24.6,31,t))*(.988+.016*cos(15*t+phase)+.009*sin(32*t))
  for i in range(4):rows.append((*p,scale,*d,ln,11,throttle,phase,i))
 if t>=12.8:engine(pt(m,v(12.106,0,1.604)),m[:3,0],S(.354,.985,power(t)),0.)
 def puff(p,r,k,a,sd=0,age=0):
  rows.append((*p,r,0,0,0,0,k,a,sd,age))
 def strip(p,q,r,s,k,a,sd=0,age=0):
  rows.append((*p,r,*q,s,k,a,sd,age))
 def glow(p,r,bright,age=0):
  puff(p,r,3,bright,0,age)
 def smoke(p,r,j,life,amount=1,phase=0):
  dt=t*.127+phase
  for k in range(life):
   h=(k+dt%1)
   side=sin(h*1.72+dt*.64+j)*.42+sin(k*5.3-floor(dt)*5.3+j)*.18
   site=p+v(-h*(.52+.014*h+.11*sin(j))+.89*side,h*.19+.38*cos(h+j+dt),.54+1.14*h)*r
   rr=r*(1.12+h*.255)*(.96+.18*cos(h+dt*.8+j))
   a=amount*min(.96,(1.-h/life)*1.39)*(S(0,.86,h))
   puff(site,rr,0,a,j*9.17+k-floor(dt),h*.67)
 def fireball(p,r,j,age=0):
  for k in range(6):
   ft=t*(.94+.17*cos(j+k))+k*.367
   h=ft%1
   site=p+v(.68*sin(j+k*2.7)-h*.36,.4*cos(k*4+j),.16+h*1.68)*r
   rr=r*(.91-h*.32)*(.95+.17*sin(j+k*.63))
   puff(site,rr,1,(1.-h*h)*S(0,.16,h),j+k,h*.7+age)
  glow(p+v(0,0,r*.8),r*2.8,.85+.34*sin(11*t+j))
 if t<43.8:
  for j,row in enumerate(np.array(scene['fires']).reshape(-1,4)):
   p=row[:3];r=row[3];dist=np.linalg.norm(p-eye)
   if dist>5800 or dist>r*620:continue
   fireball(p,r,j)
   smoke(p,r,j,(14+j%7) if r>5 else 9+j%6,1.,j*.413)
   if dist<180:
    for i in range(16):
     h=(t*.66+i*.321)%1
     o=p+v(sin(i*937.)-1.15*h,cos(7*i),3.1*h)*r
     strip(o,o+v(-.064,0,.137),.005,.029,5,3.*(1.-h),i)
  import ashfall
  ashfall.draw(t,eye,cam,scene,puff,strip,glow,hits)
  draw_battle(t,eye,puff,strip,glow,smoke,fireball)
  draw_formation(t,scene,eye,puff,strip,glow,fireball,engine)
  for i in range(len(ships)):
   x=vessel(i,t);origin=pt(x,v(7,0,-30));power0=.5+.5*sin(.85*t+i*1.2)
   glow(origin,49,.86+1.14*power0)
   if power0>.87 and i%2==0:
    q=origin+v(57,84,8-origin[2])
    b=S(.87,.99,power0)
    strip(q,origin,2.2,4.9,5,2.1*b,i,.33);glow(q,72,4*b)
  # Local jet blast blows loose fines past the pan head after the aircraft.
  if 22.37<t<23.26:
   for i in range(23):
    age=t-(22.39+.013*i)
    if age<0:continue
    q=v(-332.1+sin(i*1.91)*5.4+age*5.5,-5.22-13.45*age+1.57*cos(3.65*i),.08+age*(1.35+.91*sin(i)))
    puff(q,(1.17+age*2.99)*(.88+.32*cos(i*2.31)),2,.24*S(.012,.14,age)*(1.-S(.34,.78,age)),i*.82,.08)
  # Fine atmospheric layers
  if t>25.:
   for i in range(59):
    q=v(-600-i*81+sin(i)*487+2.2*t,157+abs(cos(3.231*i))*1722,100+528*abs(sin(i)))
    puff(q,76+45*cos(13*i),2,.18,i,.63)
 if t>24.:
  import zenith
  zenith.draw(t,eye,cam,puff,strip,glow,fireball,engine)
 for s,p,d in nozzles(t):
  if s:
   a=boost(t)
   if a<=0 and not 15.<t<27:continue
   strength=a*(.945+.055*cos(t*42+s));ln=(6.37+.37*cos(48*t+3*s)+.21*sin(t*81+s))*max(.06,a**.52)
   strip(p-d*.03,p+d*ln,.214,1.12,6,strength,1+s)
   if a>0:glow(p+.33*d,.92,3.21*a,.73)
   if t<15.64:glow(p+d*.75,2.6,4.4*exp(-abs(t-15.1)*11),.91)
   for i in range(94):
    time0=t-i*.019
    if time0<15.:break
    if time0>24.99:continue
    delta=t-time0
    A=aircraft(time0)
    origin=pt(A,v(10.56,.90*s,1.08))
    vec=A[:3,:3]@unit(v(1,.145*s,-.198))
    r=.54+delta**.61*3.58
    if time0<15.45:r*=1.32
    p1=origin+vec*(2.38+6.3*(1.-exp(-delta*5.3)))
    p1+=v(-delta*.67,s*delta*1.35+sin(time0*9.)*.3,.84*delta)
    p1[2]=max(.26*r,p1[2])
    puff(p1,r,2,.49*S(.035,.16,delta)*(1.-S(1.2,3.9,delta)),(time0-15)*.149,.87)
    if time0<22.52 and i%2==0:
     p1[1]+=s*1.73*delta;p1[2]=.21
     puff(p1,r*1.44,2,.41*S(.024,.17,delta)*(1.-S(.72,3.55,delta)),time0*.94,.01)
  else:
   if power(t)>.37:glow(p+d*.022,.59,power(t)*.34,.45)
 for s in [-1,1]:
  point=pt(m,v(8.85,3.572*s,1.534))
  if sin(6.81*t)>.94:glow(point,.11,.40)
 if not rows:return
 tab=np.array(rows,'f')
 # Frustum culling and stable ordering in camera space
 center=tab[:,:3].copy()
 length=np.zeros(len(tab),'f')
 jets=tab[:,8]==11
 center[jets]+=tab[jets,4:7]*((tab[jets,11:12]+.5)*tab[jets,7:8]/4)
 length[jets]=1.
 ii=(tab[:,8]>=4)&(tab[:,8]<11)
 center[ii]=(center[ii]+tab[ii,4:7])*.5
 length[ii]=np.linalg.norm(center[ii]-tab[ii,4:7],axis=1)
 radius=tab[:,3]+length
 local=(center-eye.astype('f'))@cam[:3,:3].astype('f')
 depth=-local[:,2]
 width=depth*18./args['lens']
 keep=(depth+radius>.33)&(np.abs(local[:,0])<width+radius*1.23)&(np.abs(local[:,1])<width*.563+radius*1.12)&(tab[:,9]>.001)
 order=np.argsort(-depth[keep],kind='stable')
 tab=tab[keep][order]
 if len(tab)==0:return
 buf.write(tab.tobytes())
 ctx.enable_only(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
 target.use();zbuf.use(6);bind(program,zbuf=6,**args)
 va.render(vertices=6,instances=len(tab));ctx.enable_only(0)

