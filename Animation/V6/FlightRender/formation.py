"""Air station traffic. SI units, +X towards tail, global wind. No camera dependency."""
from math import pi,sin,cos,exp,floor
import numpy as np
from flight import rot,matrix,pt,v,S

_clock=np.arange(-6*48,51*48+1)/48.
def _ramp(x,a,b):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)

def _integral(d):
    return np.vstack((np.zeros((1,3)),np.cumsum((d[1:]+d[:-1])/96.,axis=0)))

def _route(speed,yaw,slope,t0,pos):
    flat=speed*np.cos(slope)
    points=_integral(np.stack((-flat*np.cos(yaw),-flat*np.sin(yaw),speed*np.sin(slope)),axis=1))
    return points-np.array([np.interp(t0,_clock,k) for k in points.T])+np.array(pos)

def _deriv(x):
    return np.gradient(x,1/48.,axis=0)

def _attitude(p,aoa):
    d=_deriv(p)
    flat=np.hypot(d[:,0],d[:,1])
    yaw=np.unwrap(np.arctan2(-d[:,1],-d[:,0]))
    yaw[flat<.01]=0
    pitch=np.arctan2(d[:,2],flat)
    g=9.81*np.cos(pitch)+np.hypot(flat,d[:,2])*_deriv(pitch)
    roll=np.arctan2(flat*_deriv(yaw),np.maximum(g,4.))
    # Smooth the coordinated bank over the pilot's 0.45 s roll response.
    roll=np.convolve(np.pad(roll,11,mode='edge'),np.hanning(23)/11.,'valid')
    return np.column_stack((p,roll,pitch+aoa,yaw))

_takeoffs=((2.47,117,72,9.7,8.94),(-3.3,80,-72,9.36,9.31),
           (11.16,188,72,10.15,8.7),(10.64,184,-72,9.41,9.19))
def _departure(i):
    release,X,Y,acc,vr=_takeoffs[i-1]
    u=_clock-release
    g=_ramp
    thrust=acc*g(u,0,.74)*(1-g(u,vr-.18,vr+3.8)) + (5.21-.18*i)*g(u,vr-.18,vr+3.8)*(1-g(u,vr+13,vr+22))
    speed=np.r_[0,np.cumsum((thrust[1:]+thrust[:-1])/96.)]
    a=u-vr
    gamma=np.deg2rad(12.2*g(a,0,3.7)+(8+i)*g(a,3.2,10.8)-7*g(a,12,23))
    yaw=np.deg2rad(-np.sign(Y)*((12+2*i)*g(a,3,15)-3.2*g(a,19,29)))
    p=_route(speed,yaw,gamma,release,(X,Y,1.55))
    alpha=np.deg2rad(6.65*g(a,-1.44,0)-3.8*g(a,.1,4.1)-1.45*g(a,6,12))
    # Rotate about the main gear, maintaining rolling contact through rotation.
    p[:,2]+=6.88*np.sin(alpha)-1.55*(1.-np.cos(alpha))
    out=_attitude(p,alpha)
    out[:,4]=gamma+alpha
    return out

# Section leader crossing fixes: time, x/y/z, speed, heading, mission turn,
# climb angle after join-up, join time and departure grade. Altitudes are ASL.
_sections=[
 (5,-680,462,156,146,-7,-17,11, 3,1),
 (13,-790,949,221,188,-18,-12,6,12,1),
 (20,-648,382,183,152, 3,-10,12,18,0),
 (23,-1590,922,382,188,-14,18,9,22,1),
 (27,-1520,480,245,161,-1,-11,10,24,0),
 (31,-1770,953,341,176,6,-14,7,28,0),
 (34,-2000,530,369,171,-6,-9,16,31,0),
 (36,-2570,1120,304,197,-14,14,9,32,0),
 (38,-2800,557,666,196,-1,-6,18,33,1),
 (39,-3690,748,924,224,16,-13,14,33,1),
 (42,-4170,629,1334,218,-11,12,17,34,2),
 (38,-5280,1404,1830,247,-25,15,9,33,1),
 (46,-5310,574,2373,246,7,-9,15,35,3)]

def _section(k):
    t0,x,y,z,spd,course,turn,pitch,tj,inc=_sections[k]
    w=_clock
    # Offsets converge over the rendezvous; no frozen formation attached to a leader.
    grade=np.deg2rad(inc+(pitch-inc)*_ramp(w,tj-3,tj+6)-.37*pitch*_ramp(w,tj+11,tj+20))
    h=np.deg2rad(course+turn*_ramp(w,tj-4,tj+9)-.26*turn*_ramp(w,tj+12,tj+21))
    s=spd-12+24*_ramp(w,tj-9,tj+11)
    lead=_route(s,h,grade,t0,(x,y,z))
    out=[_attitude(lead,np.deg2rad(1.84-.6*_ramp(w,tj-5,tj+7)))]
    for sign in (-1,1):
        a=_ramp(w,tj-8+sign,tj+9+sign)
        step=66+21*sign+6*(k%3)+54*(1-a)
        gap=sign*(55+8*(k%4)+42*(1-a))
        lift=sign*(11+3*(k%3)+13*(1-a))
        p=lead+np.stack((step*np.cos(h)-gap*np.sin(h),step*np.sin(h)+gap*np.cos(h),lift),axis=1)
        out.append(_attitude(p,np.deg2rad(1.85-.52*a)))
    return out

IMPACT=29.6
def _stricken():
    w=_clock
    h=np.deg2rad(4.7-5.3*_ramp(w,26.8,31.4))
    grade=np.deg2rad(6.5*_ramp(w,20,29.9))
    p=_route(153.+8*_ramp(w,19,26),h,grade,IMPACT,(-1328,240,296))
    return _attitude(p,np.deg2rad(1.84+2.06*_ramp(w,26.8,29.8)))

_paths=np.stack([_stricken()]+[_departure(i) for i in range(1,5)]+
                [route for k in range(13) for route in _section(k)])
def _state(i,t):
    f=max(0.,min((t+6)*48,len(_clock)-1.01))
    j=int(f)
    a,b=_paths[i,j:j+2]
    return a+(b-a)*(f-j)

_hit=_state(0,IMPACT)
_hit[:3]=(-1328,240,296)
_hitvel=(_state(0,IMPACT+.025)[:3]-_state(0,IMPACT-.025)[:3])*20
def escort(i,t):
    if i==0 and t>=IMPACT:
        u=min(t-IMPACT,8.9)
        f=1-exp(-.68*u)
        r=rot(_hit[3]-1.9*(u-f/.68),_hit[4]-.21*u-.46*f,_hit[5]-.19*f)
        drift=(1-exp(-.149*u))/.149
        p=_hit[:3]+_hitvel*drift+v(0,14*(u-drift),-4.85*u*u)
        settle=S(38.5,38.91,t)
        p+=v(-7.52,1.44,-1.04)*settle
        # The remaining section folds at ground contact; never animate below the field.
        r*=(1.-.79*settle)
        return matrix(r*(1.-.44*S(.02,.41,u)),p)
    a=_state(i,t)
    return matrix(rot(*a[3:]),a[:3])

def wingman(tri,loaded=True):
    """An unmarked grey delta silhouette at actual scale. Local wheel contact Z=-1.57."""
    grey=(144,152,153);pale=(170,176,171);steel=(76,84,86)
    dark=(28,33,34);radar=(68,85,61);red=(143,48,35)
    glass=(45,74,88)
    def quad(a,b,c,d,k):
        tri(a,b,c,k);tri(c,d,a,k)
    def loft(rows,n):
        last=None
        for x,y,z,w,h,col in rows:
            ring=[(x,y+w*cos(j*2*pi/n),z+h*sin(j*2*pi/n)) for j in range(n)]
            if last is not None:
                for j in range(n):
                    quad(last[j-1],last[j],ring[j],ring[j-1],col)
            last=ring
        return last
    rim=loft([(-2.12,0,0,.018,.018,radar),(-.25,0,0,.34,.34,radar),
          (.01,0,0,.58,.59,dark),(.14,0,0,.601,.602,steel),
          (2.7,0,.036,.68,.71,grey),(4.34,0,.02,.73,.72,pale),
          (7.8,0,0,.661,.68,grey),(10.99,0,0,.517,.558,grey),
          (11.28,0,0,.523,.53,steel),(11.75,0,0,.491,.515,dark),
          (12.11,0,0,.456,.456,steel),(12.02,0,0,.366,.366,dark)],14)
    for j in range(14):tri(rim[j-1],rim[j],(11.88,0,0),(234,123,74,.81))
    loft([(1.43,0,.65,.22,.11,grey),(2.2,0,.698,.37,.47,glass),
          (2.31,0,.698,.385,.48,steel),(3.11,0,.71,.389,.46,glass),
          (3.82,0,.71,.3,.19,glass),(4.39,0,.704,.31,.22,grey),
          (9.83,0,.546,.21,.141,grey)],10)
    for side in (-1,1):
        def q(x,y,z):return (x,y*side,z)
        for nose,mid,tip,wide,end,level in [(3.69,8.49,9.11,3.94,9.09,0),(9.8,12.,12.8,1.95,11.96,.08)]:
            a=q(nose,.43,level);b=q(mid,wide,level-.078)
            c=q(tip,wide,level-.076);d=q(end,.43,level)
            e=q(mid-.22,.51,level+.126);f=q(mid-.22,.51,level-.112)
            for j,k in [(a,b),(b,c),(c,d),(d,a)]:
                tri(j,k,e,grey if k!=d else steel)
                tri(k,j,f,pale)
            quad(q(mid,wide+.014,level-.105),q(tip,wide+.014,level-.105),
                 q(tip,wide+.014,level-.057),q(mid,wide+.014,level-.057),red)
        quad(q(7.91,.067,.47),q(11.83,.047,2.28),q(12.65,.047,2.28),q(11.76,.068,.44),grey)
        quad(q(11.61,.055,2.18),q(11.88,.037,2.42),q(12.76,.037,2.42),q(12.65,.055,2.18),red)
        tri(q(9.42,.079,.83),q(10.77,.079,1.41),q(11.2,.079,.83),radar)
        quad(q(6.73,1.91,.04),q(7.,1.91,-.38),q(8.36,1.91,-.38),q(8.18,1.91,.04),grey)
        if not loaded:continue
        loft([(5.32,1.91*side,-.41,.012,.012,radar),(6.18,1.91*side,-.41,.098,.098,radar),
              (8.65,1.91*side,-.41,.094,.094,pale),(8.82,1.91*side,-.41,.061,.061,steel)],6)
        tri(q(8.49,1.91,-.4),q(8.95,1.91,-.7),q(8.83,1.91,-.4),steel)
        tri(q(8.49,1.91,-.4),q(8.95,2.19,-.4),q(8.83,1.91,-.4),steel)
    loft([(3.23,-.485,-.505,.056,.056,dark),(3.68,-.485,-.505,.062,.062,steel),
          (3.92,-.476,-.48,.113,.113,grey),(5.2,-.42,-.47,.116,.124,grey),(5.66,-.4,-.38,.03,.03,steel)],8)
    return None

def _undercarriage(tri):
    def pipe(x,y,z,r,L,n,k,axle=False):
        def p(j,h):
            a=j*2*pi/n
            return (x+cos(a)*r,y+h,z+r*sin(a)) if axle else (x+cos(a)*r,y+r*sin(a),z+h)
        for j in range(n):
            tri(p(j-1,0),p(j,0),p(j,L),k)
            tri(p(j,L),p(j-1,L),p(j-1,0),k)
            if axle:
                for h in (0,L):tri(p(j,h),p(j-1,h),(x,y+h,z),k)
    for x,y,r in [(6.88,1.34,.327),(6.88,-1.34,.327),(1.92,0,.246)]:
        z=r-1.57
        pipe(x,y,z,.067,-z,6,(95,99,99))
        pipe(x,y-.106,z,r,.212,10,(21,23,24),True)
        pipe(x,y-.119,z,r*.56,.238,8,(112,120,114),True)

def attach_gear(mesh_geo,add,animate,linear,fleet):
    import bpy
    first,_=mesh_geo('Departure wheels 01',_undercarriage,fleet)
    for i,(release,x,y,acc,delay) in enumerate(_takeoffs,1):
        o=first if i==1 else add('Departure wheels %02d'%i,first.data,fleet)
        o.parent=bpy.data.objects['Interceptor %02d'%(i+1)]
        def retract(t):
            u=t-release-delay
            k=S(.81,3.93,u)
            m=np.eye(4)
            m[1,1]=1-.82*k;m[2,2]=1-.79*k
            m[0,3]=-.62*k
            return m
        f=round((release+delay)*24)
        animate(o,retract,[1,*range(f+4,f+119,4),1153])
        linear(o)

def draw_formation(t,scene,eye,puff,strip,glow,fireball,engine=None):
    """Reconstruct the wake from the flight history; old parcels stay in world space."""
    for i in range(44):
        o=scene.objects.get('Interceptor %02d'%(i+1))
        if o is None:continue
        M=np.asarray(o.matrix_world)
        twin=o.get('airframe')=='J8F'
        p=M[:3,3]+(14.02 if twin else 12.1)*M[:3,0]
        d=p-eye
        distance=float(d@d)**.5
        if distance>5250:continue
        if i==0 and t>=IMPACT:
            u=t-IMPACT
            if u>=8.9:
                fireball(v(-2119,280,.38),2.9,771)
            if u<8.9:
                if u<6.2:
                    fireball(p,2.03*(1.-.62*S(2.6,6.,u)),777)
                for k in range(56):
                    birth=floor(t*14)-k
                    sec=birth/14
                    if sec<IMPACT:break
                    age=t-sec
                    B=escort(0,sec)
                    q=B[:3,3]+B[:3,0]*8+v(-1.6,.54,2.35)*age
                    a=(1-S(1.41,4.,age))*(1-.88*S(3.7,7.35,sec-IMPACT))
                    puff(q,2.26+3.3*age,0,.85*a,birth*.34,.52+age)
                    if age<.24:puff(q,2.35,1,.57*a,birth*.72,age)
            continue
        height=p[2]
        if distance<1850:
            thrust=.32+.21*S(180,580,height)
            if 1<=i<=4:
                release=_takeoffs[i-1][0];u=t-release
                thrust=.056+.81*S(-.8,.87,u)-.49*S(14,19,u)
            rear=max(0.,-float(d@M[:3,0])/max(distance,.5))
            for side in ((-1,1) if twin else (0,)):
                tip=p+side*.523*M[:3,1]
                glow(tip,.78,thrust*(.33+1.32*rear),.29)
                if twin and engine:engine(tip,M[:3,0],thrust,i+side,1.043)
                elif thrust>.18:strip(tip,tip+M[:3,0]*(.51+2.4*thrust),.38,.57,7,.61*thrust,3.7)
        # Dry low-altitude exhaust has no persistent white trail. Only carry
        # ground dust while the wheels are down and the throttle has opened.
        if 1<=i<=4 and height<5 and distance<510:
            power=S(-.24,1.21,u)*(1-S(1.85,4.4,height))
            if power>.01:
                for j in range(7):
                    birth=floor(t*7)-j
                    ts=birth/7
                    age=t-ts
                    q=escort(i,ts)[:3,3]+v(14.+22.*age,age*.64,0.)
                    q[2]=.26+.66*age
                    puff(q,.91+2.8*age,2,.16*power*(1-S(.27,1.,age)),birth*.27,.07)
        if height<345:continue
        smooth=(.51+.49*sin(.007*height+.91*i+.32*t))
        moist=S(710,1310,height)*(.44+.56*smooth)
        load=S(.08,.48,abs(float(M[2,1])))
        tips=.39*S(365,913,height)*load*(.4+.6*smooth)*(1-S(1190,1620,height))
        if max(tips,moist)<.016:continue
        for side in ((-1,1) if tips>.016 else ())+((0,) if moist>.016 else ()):
            origin=v(8.98,side*3.94,-.075) if side else v(12.1,0,0)
            if twin:origin=v(10.98,side*4.67,-.402) if side else v(14.02,0,0)
            duration=.46+.39*smooth if side else 1.45+1.72*moist
            count=6 if side else 11
            strength=tips if side else .48*moist
            prev=pt(M,origin)
            width=.061 if side else .14
            for j in range(1,count+1):
                u=j/count
                age=duration*u
                ts=t-age
                q=pt(escort(i,ts),origin)
                wind=v(-2.41-.002*height,.72+.001*height+.35*sin(.009*q[0]+i),
                       -.28+.44*sin(.014*q[0]+t*.18+i))
                q+=wind*age
                w=(.092+.42*u if side else .21+1.41*age)*(.98+.08*cos(i+ts*3))
                fade=(1-S(.26,1.08,u))*(1-S(3200,5100,distance))
                a=strength*fade*(.78+.22*sin(ts*2.15+i))
                if not side:a*=S(.02,.29,age)
                if a>.002:strip(prev,q,width,w,4,a,i,.81 if side else .91)
                prev=q;width=w
