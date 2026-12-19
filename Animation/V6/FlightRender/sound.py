"""Procedural 73 second mix. All sources original and deterministic. No samples."""
import numpy as np, wave, time, os
from pathlib import Path
start=time.time()
sr=48000
N=73*sr
pi=np.pi
R=np.random.default_rng(139)
u=R.uniform
out=Path(__file__).with_name("sound.wav")
M,A,E=(np.zeros((2,N),np.float32) for i in range(3))
def times(d):
    return np.arange(round(sr*d))/sr
T=times(73)
def gain(t,coords):
    return np.interp(t, coords[::2],coords[1::2])
def smooth(t):
    a=np.clip(t,0,1)
    return a*a*(3-2*a)
def win(t, attack=.01, release=.03):
    return smooth(t/attack)*smooth((t[-1]-t)/release)
def phase(f):
    return (2*pi/sr)*np.cumsum(f)
def norm(x):
    return x/(1.e-11+np.mean(x*x)**.5)
def rand(t,rate=10):
    n=int(t[-1]*rate)+2
    return np.interp(t*rate,np.arange(n),R.normal(0,1,n))
def nextn(n):
    a=1
    while a<n/8192: a*=2
    return a*int(np.ceil(n/a/32))*32
def noise(t,lo,hi,slope=0):
    n=nextn(len(t))
    f=np.arange(n//2+1)*(sr/n)
    f[0]=.0001
    spec=(f/lo)**slope/np.sqrt((1+(lo/f)**6)*(1+(f/hi)**6))
    z=(R.normal(0,1,len(f))+1j*R.normal(0,1,len(f)))*spec
    v=np.fft.irfft(z,n=n)[:len(t)]
    return norm(v)
def put(bus,when,x,pan=0):
    k=round(when*sr)
    i=max(0,-k)
    j=min(len(x),N-k)
    if i>=j: return
    p=pan[i:j] if isinstance(pan,np.ndarray) else pan
    bus[0,k+i:k+j]+=x[i:j]*np.sqrt(1-p)
    bus[1,k+i:k+j]+=x[i:j]*np.sqrt(1+p)
def announce(*a):
    print(*a,'  /  %.1fs'%(time.time()-start),flush=True)
def metal(when,pan,vol,pitch):
    t=times(.56)
    x=noise(t,280,5200,-.25)*np.exp(-t*60)*.8+noise(t,60,370)*np.exp(-t*24)
    for f in [211,346,528,970,1357,1604,1939,2248,3514,4362]:
        x+=.14*np.sin(2*pi*pitch*t*f+u(0,6.2))*np.exp(-t*u(9,32))
    put(E,when,x*vol*win(t,.0009),pan)
# Sound follows the camera on the edit, with propagation at 343 m/s.
# Solve the receiving position, not merely the source-to-camera distance
# at flash time. The source can then fall behind an airborne observer.
import sys
sys.dont_write_bytecode=True
from flight import lens,aircraft,pt,v,track
from combat import hits,sams
C=343.
def position(t):
    return lens(float(t))[0][:3,3]
def reception(k,where):
    a,b=k,47.99
    if b-a<np.linalg.norm(position(b)-where)/C:
        return 48.,9999.,0.
    for _ in range(18):
        m=(a+b)*.5
        cross=m-k-np.linalg.norm(position(m)-where)/C
        if cross>0:b=m
        else:a=m
    m=(a+b)*.5
    c=lens(float(m))[0]
    d=where-c[:3,3]
    L=np.linalg.norm(d)
    pan=.72*np.tanh(2.1*(d@c[:3,0])/max(1,L))
    return m,L,pan
def event(k,x,y,z=2):
    pos=pt(aircraft(k),v(x,y,z))
    return reception(k,pos)
def thump(bus,when,g,p,period,dist):
    # Overpressure and rarefaction with a very short transient.
    t=times(period*.99)
    w=t/period
    low=np.exp(-w*257)*(1-257*w)
    low+=.28*noise(t,38,169)*np.exp(-w*11)
    crack=noise(t,180,3400/(1+.007*dist),-.31)*np.exp(-w*36)
    put(bus,when,win(t,.00075+dist*.000003)*g*(low*2.7+crack*.35),p)
def blast(k,where,r):
    when,L,p=reception(k,where)
    if when>=45:return
    # The camera moves between the flash and its report.
    ground=where[2]<12.
    kill=abs(k-29.6)<.05
    level=(np.clip((r/17.)**.68*(220/max(170,L))**.82,.11,1.1))
    if not ground:level*=.63
    if kill:level*=2.6
    if when>=42:level*=.14
    print('FLASH %.3f / %4dm -> %.3f pan %.2f pressure %.2f'%(k,L,when,p,level))
    size=min(1.82,(r/17.)**.36)*(.91 if ground else .56)
    t=times(4.22*size)
    x=t/size
    q=np.exp(-L/440)
    thump(E,when,1.48*level,p,size,L)
    pulse=win(t,.003+.021*(1-q),.22)
    rumble=noise(t,24,98,-.31)*np.exp(-x*1.62)
    throat=noise(t,76,334,-.53)*np.exp(-x*2.91)
    spit=.59*q*noise(t,210,780+2570*q,-.49)*np.exp(-x*11)
    sig=rumble*.67+throat*.44+spit
    put(E,when,pulse*level*sig,p)
    # Sparse reflected fronts and a slow decaying low cloud. Aerial bursts
    # have proportionately less energy remaining after the initial crack.
    for i in [-1,1]:
        cloud=noise(t,40,170+200*q,-.36)*np.exp(rand(t,4.1)*.28)
        e=win(x,.163,.58)*(.42 if ground else .21)*np.exp(-x*1.43)
        put(E,when+u(.018,.081),e*cloud*level,p*.28+i*.65)
    for i in range(3 if ground else 1):
        thump(E,when+u(.033,.34),u(.12,.40)*level,p*.66+u(-.23,.23),u(.32,.74)*size,L*1.2)
# Octave-band envelopes from JBER A11 and launch footage B16 in Reference.
# The recordings are used only for spectrum and dynamics. The individual
# sources here are newly synthesized. Bands start at 30-60 Hz.
jet_spectrum=[-19.1,-8.6,-8.7,-7.1,-6.3,-8.1,-9.5,-17,-35.5]
missile_spectrum=[-17.2,-14.8,-9,-7.3,-6.5,-7.7,-9.3,-11.6,-17.5]
def texture(t,bands,shift=1,loss=0):
    n=nextn(len(t))
    f=np.maximum(1,np.arange(n//2+1)*(sr/n))/shift
    db=np.interp(np.log2(f/42.43),np.arange(-1,len(bands)+1),[-42,*bands,-92])
    amp=10**(db/20)/np.sqrt(f)
    amp[0]=0
    z=(R.normal(0,1,len(f))+1j*R.normal(0,1,len(f)))*amp*np.exp(-loss*f/3600)
    return norm(np.fft.irfft(z,n=n)[:len(t)])
def launch(k,where,level=1):
    when,L,p=reception(k,where)
    if L>780 or when>32.85:return
    level*=min(1.25,(255/max(145,L))**.94)
    print('LAUNCH %.3f / %4dm -> %.3f pan %.2f'%(k,L,when,p))
    thump(E,when,.41*level,p,.43,L)
    t=times(4.47)
    # Fast-onset shear noise. Directional roar recedes as the round climbs.
    env=win(t,.023,1.94)*gain(t,[0,2.01,.075,1.47,.3,.91,1.,.88,1.5,.64,3,.22,4.4,.1])
    noise1=texture(t,missile_spectrum,.91,L/640)
    pressure=.44*noise(t,56,238,-.23)*np.exp(-t*1.4)
    body=win(t,.019,.72)*(noise1*.71+pressure)*np.exp(.16*rand(t,22))
    put(E,when,level*env*body*.31,p*gain(t,[0,1,1.8,.67,4,.42]))
    put(E,when+.108,level*env*texture(t,jet_spectrum,.78,1.6)*.09,p*-.47)
# Continuous distant field and individual embers, no synthetic flybys
for p in [-.86,.86]:
    t=times(15.37)
    scene=gain(t,[0,1.,5,1.12,7.99,.92,8.09,.65,14,.58,15,.12])
    bed=.091*noise(t,30,161,-.35)+.041*noise(t,167,1803,-.6)
    put(A,0,bed*win(t,.43,.46)*scene*np.exp(.18*rand(t,1.11)),p)
    t=times(8.05)
    f=win(t,.5,.21)*gain(t,[0,.41,2,.64,4,.38,6,.66,8,.47])
    put(A,0,f*(.046*noise(t,135,932,-.37)+.019*noise(t,790,6200,-.57))*np.exp(.33*rand(t,21)),p)
for i in range(74):
    k=u(.18,7.89)
    t=times(u(.008,.051))
    put(A,k,.104*u(.15,1.0)**2*noise(t,400,8100,-.44)*win(t,.0009)*np.exp(-t*81),u(-.91,.83))
for k,where,r in hits:
    blast(k,where,r)
for k,duration,site,target,kind,j in sams:
    launch(k,site,1.16 if k<2 else (.54 if k<7 else .31 if k<19 else .19))
# Distant aircraft share a heading, rising aft noise rather than buzzing
# the observer repeatedly.
for k,length,p,g in [(2.37,5.7,.41,.069),(8.91,5.1,-.37,.062),(23.7,7.81,-.28,.047),(30.31,7.51,.32,.067)]:
    t=times(length)
    put(A,k,texture(t,jet_spectrum,.84,1.32)*win(t,1.67,2.84)*g*np.exp(.093*rand(t,3)),p*(1-.96*t/length))
announce('battle')
# Engine and RATO at the chase camera. Distant runway camera is rendered
# independently below. Use a short crossfade only at 20 s and 23 s edits.
J=np.zeros_like(A)
k=7.31
t=times(66.5)
f=t+k
flow=gain(f,[7,.33,8.1,.41,9.74,.61,11.94,.91,12.74,.995,14.65,1,25,1,30,.94,33,.97,41,.96,45,.99,48,.96])
flow+=.0017*rand(t,2.1)+.00062*rand(t,33)
fund=phase(151*flow+rand(t,38)*1.32)
base=win(t,.77,.54)*gain(f,[7.32,.16,8,.36,9.69,.57,11.21,.74,11.718,.76,11.798,1.06,12.84,.97,13.15,1.12,14.89,1.16,15.05,.96,17.98,.89,19.98,.72,23,.79,25,.91,26,.78,28,.76,32.96,.85,33.1,.63,36.56,.52,38.12,.59,40.94,.83,41.15,.93,42.25,.65,43,.17,44.41,.25,44.92,.83,46,.83,48,.58,52.97,.46,53.16,.16,57.91,.21,58.18,.9,62.4,.87,62.62,.56,67.88,.43,68.09,1.1,73,.7])
whine=base*gain(f,[7,.55,9.6,1.3,11,1.03,11.73,1.13,11.81,.69,12.5,.79,13.32,.55,15,.33,24,.24,26,.39,33,.26,41,.28,44,.28,45,.45])
for ratio,amp,pan in [(1,.038,.08),(1.024,.019,-.12),(2.03,.019,.10),(3.48,.017,-.24),(5.22,.021,.07),(6.31,.013,.15),(9.42,.009,-.15),(12.93,.006,.27),(19.47,.002,-.36)]:
    put(J,k,amp*whine*np.sin(ratio*fund+rand(t,21)*.28)*np.exp(.16*rand(t,8.3)),pan)
put(J,k,(noise(t,33,143,-.25)*.142+noise(t,94,442,-.21)*.109)*base*np.exp(.103*rand(t,19)),.04)
for p in [-.85,.85]:
    fan=texture(t,jet_spectrum,1.09,.14)*.112
    put(J,k,base*fan*np.exp(.156*rand(t,29))*(.69+.36*flow)*(.95+.05*np.sin(fund*2.1)),p)
# Reheat: compressor pitch has largely settled by the time the burner lights.
# The main difference is pressure and a bright broad combustion band.
ab,L,p=event(13.021,12.11,0,1.604)
print('REHEAT',ab,L,p)
t=times(60.34)
f=t+ab
reheat=win(t,.094,.66)*gain(f,[13,1.13,13.25,1.46,13.83,1.17,14.96,.95,15.11,.77,20,.78,23,.71,25,.83,26,.84,29,.61,33,.64,33.25,.44,36,.41,40,.52,41,.73,42.2,.57,43,.16,44.57,.16,45,.64,46.35,.68,48,.52,53,.44,53.15,.18,58,.12,58.17,.72,62.56,.61,67.96,.43,68.2,.87,73,.68])
thump(J,ab,.49,p,.39,L)
burn=noise(t,30,139,-.19)*.133+noise(t,138,473,-.17)*.082
put(J,ab,burn*reheat*np.exp(rand(t,13)*.19),.05)
put(J,ab,.085*reheat*noise(t,153,321,-.09)*np.exp(-t*2.33),.19)
for d in [-1,1]:
    a=texture(t,jet_spectrum,.91,.21)
    put(J,ab,reheat*(a+.13*(a*a-1))*np.exp(.161*rand(t,27))*.129,.69*d)
# Rocket startup: impulsive pressure, first dense close reflection, sustained
# exhaust jet. No explosion sample and no tonal re-trigger on drop.
start_r,L,p=event(15.,10.56,-.9,1.08)
print('BOOST',start_r,L,p)
thump(E,start_r,1.49,p-.092,.72,L)
thump(E,start_r+.021,.92,p+.093,.69,L)
thump(E,start_r+.102,.53,-.59,.54,L)
thump(E,start_r+.181,.33,.68,.52,L)
t=times(10.21)
b=win(t,.022,.31)*gain(t,[0,1.61,.16,1.41,.43,1.11,.81,1.01,2,.96,3.1,.87,4.96,.81,7.88,.64,8.06,.74,9.14,.66,9.54,.58,9.91,.28,10.11,0])
lower=.287*noise(t,29,146,-.35)+.169*noise(t,105,382,-.46)
put(J,start_r,1.05*np.tanh(lower*1.24)*b,.06)
for p in [-.82,.82]:
    a=texture(t,missile_spectrum,.91,.28)
    flame=(.181*a+.033*(a*a-1)+.104*noise(t,52,375,-.2))*np.exp(.17*rand(t,48)+.084*rand(t,8))
    put(J,start_r+u(.004,.011),flame*b,p)
for i in range(1,18):
    q=(i/17)**.5
    t=times(.112)
    put(J,15.13+4.91*q,q*.139*win(t,.003,.099)*(noise(t,71,243)+.4*noise(t,120,1560)),u(-.18,.18))
for i in [24.58,25.03,25.89]:
    at,L,p=event(i,1.94 if i<25 else 6.76,0,1.32)
    metal(at,p,.127,.55)
for s in [-1.,1.]:
    when,L,p=event(25.4+(.065 if s>0 else 0),9.68,s*.9,1.08)
    metal(when,p+.092*s,.37,.71)
    metal(when+.049+.005*s,p+.14*s,.21,.83)
    t=times(1.28)
    release=.093*noise(t,143,1560,-.5)+.091*noise(t,57,267)
    put(J,when,win(t,.036)*np.exp(-t*2.83)*release,p+.36*s*smooth(t/.44))
J*=gain(T,[0,1,19.975,1,20.037,0,22.958,0,23.045,1,48,1])
A+=J
del J
# Runway microphone. At a fixed receiver each emitted sample reaches the
# microphone at time t + path_length / c. This resamples the whole direct
# field, including broadband noise, not just an artificial pitch sweep.
def runway():
    recv=position(22.32)
    source=np.arange(18.65,23.12,1/200.)
    pos=np.array([pt(aircraft(q),v(10.72,0,1.24)) for q in source])
    # Verify the receiver is actually fixed. This also catches an old lens().
    if np.linalg.norm(recv-position(20.3))>6:
        recv=v(track(22.32)[0]+5.60,-13.,.61)
    d=pos-recv
    distance=np.linalg.norm(d,axis=1)
    arrival=source+distance/C
    closest=np.argmin(distance)
    print('RUNWAY',recv.round(2),'closest',round(source[closest],3),'heard',round(arrival[closest],3),'distance',round(distance[closest],2))
    t=times(4.47)
    # The observer is in front of the exhaust until it passes.
    a=texture(t,jet_spectrum,.95,.081)
    z=phase(149.8+rand(t,15)*1.47)
    fan=.059*np.sin(z)+.072*np.sin(z*3.47)+.058*np.sin(z*5.16)+.033*np.sin(z*9.51)
    aft=texture(t,missile_spectrum,.77,.24)
    lower=.63*noise(t,33,161,-.23)+.24*noise(t,180,690,-.3)
    direct=(a*.56+fan+lower*.69)*np.exp(.16*rand(t,24))
    plume=(aft+.13*(aft*aft-1)+lower*.71)*np.exp(.19*rand(t,41))
    q=times(3.112)
    s=q+19.951
    clock=np.interp(s,arrival,source)
    z0=t+source[0]
    side=np.interp(s,arrival,d[:,0]/distance)
    roll=np.interp(s,arrival,distance)
    prop=np.interp(clock,z0,direct)
    gas=np.interp(clock,z0,plume)
    # Camera pans to follow; sound swings less than the world-space bearing.
    pan=np.sign(-recv[1])*side*.57
    aft_gain=.5-.5*side
    g=win(q,.081,.11)*.91*(min(distance)/roll)**.75
    pressure=g*(prop*(1.06-.33*aft_gain)+gas*(.16+.88*aft_gain))
    put(A,19.951,pressure,pan)
    # Ground reflection with a continuously varying path difference
    reflected=d.copy()
    reflected[:,2]+=2*recv[2]
    mirror=source+np.linalg.norm(reflected,axis=1)/C
    refl_clock=np.interp(s,mirror,source)
    reflected_direct=np.interp(refl_clock,z0,direct)
    put(A,19.951,g*.29*reflected_direct,pan*.75)
    put(A,19.997,g*.119*gas,-pan*.81)
    t=times(.59)
    wind=win(t,.063,.28)*np.exp(-t*2.11)
    put(A,arrival[closest]+.102,wind*(.408*noise(t,20,88)+.18*noise(t,82,303,-.41)),.037)
    for p in [-.83,.83]:
        t=times(3.012)
        put(A,19.994,win(t,.1,.031)*(.078*noise(t,42,255,-.28)+.039*noise(t,340,2990,-.64)),p)
        t=times(.52)
        put(A,arrival[closest]+.119,win(t,.067,.29)*noise(t,82,1530,-.45)*.13,p)
runway()
# Airborne microphone, structural buffeting and the cloud transition
for p in [-.91,.91]:
    t=times(25.058)
    g=gain(t,[0,.76,1,.74,3,.91,7,.74,9.95,.72,10.23,.57,14,.52,16,.61,18.08,.98,19.11,1.12,19.79,.55,20.8,.29,21.5,.61,21.91,1.15,22.64,.71,24.81,.49,25,.34])
    air=.087*noise(t,60,327,-.21)+.064*noise(t,479,1739,-.26)+.026*noise(t,1700,6600,-.46)
    put(A,22.962,win(t,.088)*g*air*np.exp(.14*rand(t,10)),p)
    t=times(4.11)
    cloud=noise(t,37,132,-.36)*.136+noise(t,161,411,-.31)*.036
    put(A,41.69,cloud*win(t,1.18,1.44)*np.exp(.14*rand(t,4)),p)
announce('jet')
# Orchestral bed. Each voice has many independent grains in a detuned harmonic spectrum.
def freq(midi): return 440*2**((midi-69)/12)
def strings(k,d,m,vol,pan,attack=.8,release=.67,timbre=1):
    t=times(d)
    f0=freq(m)
    n=nextn(len(t))
    s=np.zeros(n//2+1,np.complex128)
    for j in range(1,min(75,int(6100/f0)+1)):
        f=j*f0*(1+j*j*.0000011)
        # natural instrument resonances
        tone=(.81+.51*np.exp(-((f-290)/94)**2)+.36*np.exp(-((f-560)/101)**2)+.42*np.exp(-((f-1750)/405)**2))
        a=tone*j**(-timbre)*np.exp(-f/2600)*u(.79,1.17)
        spread=.0085*f+.32
        lo=max(1,int((f-4*spread)*n/sr))
        hi=1+int((f+4*spread)*n/sr)
        z=(np.arange(lo,hi)*sr/n-f)/spread
        s[lo:hi]+=a/np.sqrt(spread)*(R.normal(0,1,hi-lo)+1j*R.normal(0,1,hi-lo))*np.exp(-.5*z*z)
    x=norm(np.fft.irfft(s,n=n)[:len(t)])
    put(M,k,win(t,attack,release)*vol*x,pan)
def horns(k,d,m,vol,pan,attack=.69,release=.56):
    t=times(d)
    for side in [-1,1]:
        a=freq(m)*u(.995,1.006)
        f=a*(1+.0029*np.sin(2*pi*u(4.51,5.4)*t)+.0014*rand(t,5.13)-.016*np.exp(-t*14))
        p=phase(f)+u(0,pi)
        v=win(t,attack,release)**.78
        b=np.cos(p)+.65*np.cos(2*p+.1)
        b+=v*(.58*np.cos(3*p-.2)+.44*np.cos(4*p+.4)+.34*np.cos(5*p))
        b+=v**2*(.26*np.cos(6*p-.3)+.15*np.cos(7*p+.32)+.076*np.cos(8*p))
        put(M,k,vol*v*b*.79,np.clip(pan+side*.22,-.9,.9))
def bass(k,d,m,vol):
    t=times(d)
    f=freq(m)
    p=2*pi*f*t
    signal=(.94*np.sin(p)+.54*np.sin(2*p+.2)+.35*np.sin(3*p-.21)+.19*np.sin(4*p+.1)+.11*np.sin(5*p))
    put(M,k,vol*signal*win(t,.44,.86),0.)
def pulse(k,d,m,vol,p):
    t=times(d)
    h=phase(freq(m)*(1+.026*np.exp(-t*25)+rand(t,12)*.0026))
    x=np.sin(h)+.45*np.sin(2*h)+np.exp(-t*6.7)*(.5*np.sin(3*h)+.27*np.sin(4*h)+.21*np.sin(h*5)+.14*np.sin(6*h))
    x+=noise(t,220,3100,-.59)*np.exp(-t*29)*.26
    put(M,k,x*win(t,.035,.21)*np.exp(-t*3.8)*vol,p)
def drum(k,vol,m=38,pan=0):
    t=times(2.0)
    f=freq(m)
    h=phase(f*(1+.82*np.exp(-t*39)+.2*np.exp(-t*7)))
    x=(1.27*np.sin(h)+.52*np.sin(h*1.54)+.39*np.sin(h*2.06)+.34*np.sin(h*2.52))*np.exp(-t*4.9)
    x+=.87*noise(t,91,430,-.11)*np.exp(-t*13)+.34*noise(t,420,4470,-.39)*np.exp(-t*29)
    put(M,k,x*win(t,.003)*vol,pan)
# chords and the recurring rising figure
table=[
(0,4,26,[38,45,50,64],.6),
(4,4,34,[41,46,53,62],.61),
(8,3,31,[38,43,46,57],.65),
(11,3.75,33,[40,45,52,62],.77),
(15,4,26,[38,45,53,62],.91),
(19,3,34,[41,46,50,57],.98),
(22,3,31,[38,43,50,58],1),
(25,4,26,[38,45,53,64],1.02),
(29,4,34,[41,46,53,62],1.13),
(33,4,31,[38,43,50,58],1.28),
(37,4,33,[40,45,52,62],1.43),
(41,3.8,33,[40,45,52,64],.63),
(44.8,3.68,26,[38,45,54,62],1.68)]
for k,d,m,ms,vol in table:
    bass(k-.2,d+.77,m,.113*vol)
    for j,note in enumerate(ms):
        strings(k-.36+u(-.15,.15),d+1.1,note,vol*[.072,.06,.049,.042][j],[-.32,.31,-.65,.68][j],.96,.86,1.18)
    if k<41:
        drum(k,.126*vol,38,0)
        if k<8: continue
        n=int(d*2)
        for j in range(n):
            if j%8 in [3,6] and k<29: continue
            v=[1,.56,.7,.48,.82,.57,.94,.61][j%8]
            note=[ms[0],ms[1],ms[0],ms[1],ms[0],ms[1],ms[2],ms[1]][j%8]
            pulse(k+j*.5+u(-.012,.012),.7,note+12,v*.059*vol,(-1)**j*.43)
            if j%2==0 and k>=15:
                drum(k+.5*j+.25,vol*.043,45,.23)
            if j%4==3 and k>=19:
                drum(k+.5*j,vol*.056,41,-.25)
            if k>=33:
                pulse(k+j*.5+.25,.46,ms[(j+1)%3]+12,v*.026*vol,.51)
for event in [
 (1.09,2.8,50,.044,-.2),(4.36,3.35,53,.05,.15),
 (8.2,2.9,46,.05,-.14),(10.61,4.05,45,.069,.19),
 (14.81,4.35,38,.079,-.12),(15.08,3.04,50,.076,.19),(17.64,1.71,52,.057,.12),(18.65,3.68,53,.094,.21),
 (21.83,1.83,55,.072,-.2),(23.04,2.27,53,.081,-.21),(24.88,3.28,52,.067,.13),
 (27.71,1.71,50,.076,.16),(28.78,4.62,46,.09,-.2),(29.19,4.23,53,.07,.23),
 (32.74,2.62,55,.111,.22),(34.66,2.88,58,.118,.19),(36.63,4.42,57,.124,-.2),(37.77,3.66,52,.094,.23),
 (41.27,3.5,57,.041,.19),(44.65,3.87,50,.127,-.17),(44.72,3.71,57,.099,.17),(45.58,2.97,62,.082,.24)]:
    horns(*event)
for event in [
(18.5,3.65,65,.06,-.71),(22,3.71,67,.058,.64),(24.73,4.65,69,.06,-.66),
(28.91,4.4,65,.061,.7),(32.74,4.47,67,.068,-.63),(36.58,4.86,69,.083,.72),
(41.23,3.9,76,.027,-.49),(44.56,3.89,66,.084,-.47),(44.54,3.86,69,.068,.67),
(44.7,3.69,74,.056,-.72),(44.75,3.7,76,.031,.54),(44.76,3.76,81,.023,.8)]:
    strings(*event)
for k,d,v in [(14.83,2.46,.051),(22.06,1.48,.029),(32.92,2.3,.05),(40.92,2,.051),(44.79,2.3,.069)]:
    x=times(d)
    for p in [-.68,.68]:
        put(M,k-d,v*win(x,d-.02,.02)*noise(x,650,7900,-.57),p)
        put(M,k,v*win(x,.021,.44)*noise(x,650,8100,-.43)*np.exp(-x*1.5),p)
# Upper deck. Carry the D pedal through the edit. Withhold percussion for the falling shot.
for k,d,m,ch,g in [
 (48.04,2.54,34,(41,46,53,62),1.1),(50.54,2.49,31,(38,43,50,58),1.21),
 (53.02,4.97,33,(40,45,52,65),.76),(58.,2.23,26,(38,45,53,64),1.26),
 (60.24,2.25,34,(41,46,50,57),1.21),(62.5,2.66,31,(38,43,50,58),1.41),
 (65.14,2.85,33,(40,45,52,62),1.44),(68.,5.1,26,(38,45,54,62),1.47)]:
    bass(k-.16,d+.63,m,.101*g)
    for j,note in enumerate(ch):
        strings(k-.26,d+.84,note,g*[.071,.058,.045,.044][j],[-.34,.34,-.61,.62][j],.71,.77,1.17)
    if 53<=k<58:continue
    drum(k,.14*g)
    for j in range(round(d/.43)):
        pulse(k+.43*j,.61,ch[j%3]+12,.062*g*(-.32*(j%2)+1),-.38 if j%2 else .39)
        if j%3==2:drum(k+.43*j,.075*g,41,-.27)
for note in [(48,2.78,53,.091,.16),(50.39,2.88,55,.105,-.17),(57.41,3.33,50,.108,.12),
 (60.13,2.91,53,.096,-.16),(62.5,2.94,55,.125,.21),(65,3.41,57,.122,-.22),
 (67.89,4.98,50,.126,-.14),(68,4.84,57,.09,.17),(69.21,3.5,62,.075,.33)]:
    horns(*note)
for note in [(49.2,3.97,69,.077,-.6),(52.94,4.51,76,.035,.52),(58.,5.03,69,.081,.71),
 (62.4,3.13,70,.069,-.72),(65.,3.46,69,.075,.71),(67.86,5.25,66,.086,-.67),(68.11,4.89,74,.07,.6)]:
    strings(*note)
for p in [-.89,.89]:
    t=times(27)
    put(A,46.2,win(t,1.89,.84)*(.052*noise(t,63,348,-.24)+.032*noise(t,412,4210,-.58))*np.exp(.14*rand(t,11)),p)
for k,d,p,g in [(48.1,3.7,-.58,.063),(52.68,3.44,.46,.082),(58.84,3.14,.79,.134),(62.6,3.42,-.66,.09),(66.8,3.61,.65,.096),(69.47,2.9,-.53,.071)]:
    t=times(d)
    a=texture(t,jet_spectrum,1.24,.37)
    w=t+.21*np.sin(pi*t/d)
    put(A,k,g*win(t,d*.47,d*.48)*np.interp(w,t,a),p*np.cos(pi*t/d))
# Match the report to the receiving camera within each shot
for when,L,p,g in [(52.55,665,-.39,.34),(54.705,98,.32,.94),(62.12,590,.32,.43),(64.68,520,-.52,.55),(67.54,831,.39,.46),(72.45,687,.54,.36)]:
    t=times(2.82)
    thump(E,when,1.24*g,p,.61,L)
    x=.56*noise(t,28,115,-.36)*np.exp(-1.9*t)+.41*noise(t,79,585,-.33)*np.exp(-3.72*t)
    put(E,when,win(t,.013,.74)*x*g,p)
    if when==55.44:
        for j in range(7):metal(when+u(.09,.73),u(-.74,.67),u(.037,.11),u(.56,1.22))
# Whistle passing the camera, short cannon reports and the decaying shield resonance
for clock,pan in [(49.25,.07),(62.81,-.38),(63.37,.14),(68.07,.27),(69.68,-.53)]:
    t=times(.94)
    put(E,clock,.096*win(t,.039,.32)*np.exp(-2.9*t)*(noise(t,86,899)+.62*noise(t,1700,5680)+.4*np.sin(phase(739*np.exp(-3.55*t)+160))),pan)
for clock,pan in [(49.97,.13),(63.66,.39),(64.56,.5),(68.5,.36),(69.26,.58)]:
    for i in range(7):
        t=times(.133)
        put(E,clock+i*.052,.11*win(t,.003,.03)*np.exp(-28*t)*(noise(t,127,1503)+.6*noise(t,47,208)),pan)
for clock,pan in [(49.99,.39),(59.03,-.72),(62.92,.19),(64.21,.27),(66.,.49),(72.1,-.43)]:
    t=times(.61)
    y=np.sin(phase(187+702*np.exp(-8*t)))+.43*np.sin(phase(480+890*np.exp(-9*t)))
    put(E,clock,.069*win(t,.022,.2)*np.exp(-4.4*t)*(y+.41*noise(t,480,3600)),pan)
announce('score')
def reverb(bus,length,levels,delay,ratio):
    tt=times(length)
    wet=np.zeros_like(bus)
    for p,s in enumerate([-.81,.81]):
        ir=np.zeros_like(tt)
        for lo,hi,level,dcy in levels:
            pulse=noise(tt,lo,hi,-.19)*np.exp(-tt*dcy/length)*win(tt,.035,.14)
            ir+=level*pulse/np.sqrt(sr*max(.1,length)*max(.001,sr/2/hi))
        ir=ir/(np.sum(ir**2)**.5+1.e-10)
        ir*=.23
        for d in [u(.019,.038),u(.049,.089),u(.11,.21)]:
            ir[int(sr*d)]+=u(.061,.116)
        n=nextn(len(tt)+N)
        x=np.fft.irfft(np.fft.rfft(bus[p]*.71+bus[1-p]*.29,n=n)*np.fft.rfft(ir,n=n),n=n)[:N]
        put(wet,delay,x*.82,s)
    scale=(np.mean(bus**2)/np.mean(wet**2))**.5
    print('wet initial',20*np.log10(1/scale),'target',20*np.log10(ratio))
    bus+=ratio*scale*wet
reverb(M,3.91,[(180,1100,.6,5.43),(790,3400,.5,8.3),(2300,8500,.28,15)],.021,.47)
reverb(E,2.59,[(85,690,.6,5.3),(250,2600,.35,9.3)],.034,.29)
announce('verb')
# prints channel RMS in 1s blocks
def db(v):
    return 20*np.log10(np.abs(v)+1.e-12)
def per_sec(track):
    return db(np.mean(track.reshape(2,73,-1)**2,axis=(0,2))**.5)
mg=gain(T,[0,.82,10,.91,13.3,1,14.58,.47,14.97,.12,15,.31,16.6,1,19,.91,19.92,.78,20.12,.59,21.93,.57,22.43,.28,22.95,.47,23.3,.89,28,.93,29.54,.89,29.87,.88,30.4,.73,31.1,.94,33,1,40.5,1,41.5,.88,43.7,.74,44.82,1,47,1,48,.87,52.9,.95,53.33,.54,54.5,.29,56.3,.47,58,1.,62.45,1.03,67,.96,68,.87,72.62,.73])
ag=gain(T,[0,1,7.92,1,8,.87,9,.96,14.47,.96,14.95,.75,15.028,.69,15.105,1,25,.98,33.43,.88,41.1,.87,42.6,.92,44.1,.87,44.73,1,45.4,.75,47.8,.69,53,.79,54.4,.54,57.8,.61,58.03,.79,62.48,.85,67.94,.7,68.11,.84,73,.67])
M*=mg*.93
A*=ag*.89
E*=gain(T,[0,1.,19.98,1.,20.06,.46,22.9,.46,23.1,1.,41.99,1.,42.81,.39,43.45,.19,44.7,.13,47.8,.75,53.,.91,58.,.71,73.,.84])
mix=M+A+E
# master bus spectral shaping + low shelf trim for small and large playback systems
freqs=np.fft.rfftfreq(N,1/sr)
eq=gain(freqs,[0,0,15,0,20,.28,26,.58,36,.72,79,.83,125,.93,230,1.03,470,1.09,970,1.18,2300,1.14,5900,1.21,8900,1.25,14000,.82,16000,.24,20500,0])
for ch in range(2):
    mix[ch]=np.fft.irfft(np.fft.rfft(mix[ch])*eq)
# gentle stereo bus compressor with ~20ms lookahead and program dependent release
levels=(np.mean(mix.reshape(2,-1,240)**2,axis=(0,2)))**.5
levels=np.convolve(levels,np.ones(7)/7,mode='same')
peaks=np.max(np.abs(mix.reshape(2,-1,240)),axis=(0,2))
def envelope(a,attack,release,ahead=0):
    a=a.copy()
    for i in range(1,len(a)):
        a[i]=max(a[i],release*a[i-1])
    for i in range(len(a)-2,-1,-1):
        a[i]=max(a[i],attack*a[i+1])
    return np.interp(T,np.arange(len(a))*.005+.0025-ahead,a)
rms=envelope(levels,.9,.989,.013)
master=mix*(.512/np.maximum(1,(rms/.247)**.33))
pk=envelope(np.max(np.abs(master.reshape(2,-1,240)),axis=(0,2)),.88,.981,.003)
master*=1/np.maximum(1,(pk/.84)**.66)
master=.931*np.tanh(master/.99)
master*=win(T,.38,.72)
def lufs(x):
    # FFT approximation of K weighting for loudness checks
    f=np.fft.rfftfreq(x.shape[1],1/sr)
    k=f**2/(f**2+38**2)*np.sqrt((1+2.512*(f/1682)**4)/(1+(f/1682)**4))
    a=np.fft.irfft(np.fft.rfft(x,axis=1)*k,axis=1)
    b=(a.reshape(2,-1,4800)**2).mean(axis=2).sum(axis=0)
    vals=np.convolve(b,np.ones(4)/4,mode='valid')
    gate=np.mean(vals[vals>1.2e-7])*.1
    return -.691+10*np.log10(np.mean(vals[vals>gate]))
print('sec     M       A       E     out    peak')
for k,stats in enumerate(zip(*(per_sec(v) for v in (M,A,E,master)),db(np.max(abs(master.reshape(2,73,-1)),axis=(0,2))))):
    print('%3d   '%k+' '.join('%6.1f'%v for v in stats))
print('RMS',db(np.mean(master**2,axis=1)**.5),'Peak',db(np.max(abs(master),axis=1)),'corr',np.corrcoef(master)[0,1],'LUFS',lufs(master))
f=np.fft.rfftfreq(N,1/sr)
spec=np.abs(np.fft.rfft(master,axis=1))**2/N**2*2
for a,b in [(1,35),(35,70),(70,140),(140,280),(280,560),(560,1120),(1120,2240),(2240,4480),(4480,9000),(9000,19000)]:
    print('%d–%dHz'%(a,b),db(np.sum(spec[:,(f>=a)&(f<b)],axis=1)**.5))
with wave.open(str(out),'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(np.round(master.T*32767+R.random((N,2))-R.random((N,2))).astype('<i2').tobytes())
announce('done')




