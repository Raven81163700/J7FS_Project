"""Static geometry for the air station. Metres, Z up. build(tri) returns world fire origins."""
from math import sin,cos,pi,sqrt,hypot,tau,radians
from random import Random

def build(tri):
    submit=tri
    def shape(p):
        x,y,z=p
        if -340<x<-330 and -19<y<-9 and 0.<z<1.7:
            return (x,y,z*(.61+min(.39,.08*abs(x+335))))
        return p
    def tri(a,b,c,k):submit(shape(a),shape(b),shape(c),k)
    r=Random(72919)
    u=r.uniform
    pick=r.choice
    fires=[]
    def rgb(c,f):
        return tuple(min(255,max(0,int(v*f))) for v in c[:3])+c[3:]
    def vary(c,t=.12):
        return rgb(c,u(1-t,1+t))
    def add(a,b):
        return a[0]+b[0],a[1]+b[1],a[2]+b[2]
    def sub(a,b):
        return a[0]-b[0],a[1]-b[1],a[2]-b[2]
    def mul(a,b):
        return a[0]*b,a[1]*b,a[2]*b
    def unit(a):
        return mul(a,1/sqrt(sum(t*t for t in a)))
    def cross(a,b):
        return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    def q(a,b,c,d,k):
        tri(a,b,c,k)
        tri(c,d,a,k)
    def rect(x,y,w,l,k,h):
        q((x-w/2,y-l/2,h),(x+w/2,y-l/2,h),(x+w/2,y+l/2,h),(x-w/2,y+l/2,h),k)
    def stripe(x,y,x1,y1,w,k,z):
        dx,dy=x1-x,y1-y
        t=w*.5/hypot(dx,dy)
        a,b=dy*t,-dx*t
        q((x+a,y+b,z),(x1+a,y1+b,z),(x1-a,y1-b,z),(x-a,y-b,z),k)
    def band(low,high,k,alt=None):
        for i in range(len(low)):
            q(low[i-1],low[i],high[i],high[i-1],alt if alt and i%2 else k)
    def box(x,y,z,w,l,h,k,bottom=False,cap=None):
        w,l=w*.5,l*.5
        p=[(x-w,y-l,z),(x+w,y-l,z),(x+w,y+l,z),(x-w,y+l,z)]
        p1=[(a,b,z+h) for a,b,_ in p]
        band(p,p1,k)
        q(*p1,cap or k)
        if bottom: q(*p[::-1],k)
    def pole(a,b,ra,k,n=7,rb=None,alt=None):
        axis=unit(sub(b,a))
        e=unit(cross(axis,(1,0,0) if abs(axis[0])<.8 else (0,1,0)))
        f=cross(axis,e)
        px=[add(mul(e,cos(i*tau/n)),mul(f,sin(i*tau/n))) for i in range(n)]
        bot=[add(a,mul(v,ra)) for v in px]
        top=[add(b,mul(v,ra if rb is None else rb)) for v in px]
        band(bot,top,k,alt)
        for i in range(2,n):
            tri(bot[0],bot[i],bot[i-1],k)
            tri(top[0],top[i-1],top[i],k)
    def cyl(x,y,z,R,h,k,n=10,r1=None,alt=None):
        pole((x,y,z),(x,y,z+h),R,k,n,r1,alt)
    chalk=(181,181,167);concrete=(101,102,97);ochre=(180,138,54)
    soot=(30,29,27);dust=(73,66,58);rust=(117,68,45);asphalt=(63,65,65)
    scarlet=(162,50,36);olive=(72,76,57);metal=(64,71,70);silver=(132,135,127)
    glass=(31,47,54);sunlit=(245,173,89,2.3);red=(255,39,10,7.5)
    lamp=(255,204,128,4.2);blue=(62,134,239,3.3);tire=(24,23,21)
    # Displaced threshold, slab joints and secondary taxi strips
    rect(-973,0,2630,47,asphalt,-.006)
    for side in [-1,1]:
        rect(-975,side*72,2370,16,(75,75,72),-.021)
        rect(-975,side*72,2370,.24,ochre,-.016)
        for x in (-1998,-1525,-1030,-577,-290,112):
            l=x+side*39
            stripe(x,side*14,l,side*77,19,asphalt,-.014)
            stripe(x,side*14,l,side*72,.26,ochre,-.01)
        for i in range(-112,14):
            x=i*20
            rect(x,side*19.35,19.92,.31,vary(chalk,.16),.006)
            if r.random()>.12:
                cyl(x,side*20.8,0,.18,.07,ochre,6,.11)
                cyl(x,side*20.8,.07,.061,.097,lamp if x>-450 else red,6)
            if i%5==2:
                box(x,side*26,0,1.85,.55,.88,soot)
                box(x-.3,side*26,.1,1.12,.58,.68,ochre)
    # Warm grey cast concrete; small staggered repairs and blast damage
    for i in range(-210,30):
        x=i*10
        for j in range(-4,4):
            y=2.5+j*5
            col=vary((96,96,91),.045)
            if r.random()<.045: col=vary((76,78,76),.08)
            rect(x,y,9.953,4.966,col,0)
            if -52<i<13 and r.random()<.52:
                rect(x+u(-3,3),y+u(-1.1,1.1),u(.65,3.5),u(.4,2),vary(col,.17),.002)
        if i%4==0:
            rect(x,0,20,.42,vary(chalk),.004)
    for side in [-1,1]:
        for x in [180,-1940]:
            for j in range(7):
                rect(x,side*(2.5+2.45*j),30,1.44,vary(chalk),.004)
        for x in [116,-48,-263,-770,-1800]:
            for j in range(2):
                rect(x,side*(10.6+2*j),24,1.26,vary(chalk),.004)
        for j in range(90):
            x=u(-510,124); y=u(.65,3.4)*side; l=u(3,68)
            stripe(x,y,x+l,y+u(-.28,.28),u(.04,.26),vary((70,70,67),.19),u(.0045,.007))
        for j in range(73):
            x=u(-430,108);y=side*u(1.5,20)
            for k in range(r.randint(5,12)):
                a,b=x+u(-.36,.4),y+u(.16,.77)
                stripe(x,y,a,b,u(.012,.071),vary(soot),.009)
                x,y=a,b
    def rubble(x,y,radius,burnt=False):
        a=u(0,tau)
        pt=(x,y,u(.18,.91)*radius+.04)
        verts=[]
        for i in range(5):
            theta=a+i*1.257
            verts.append((x+cos(theta)*radius*u(.55,1.25),y+sin(theta)*radius*u(.5,1.18),-.01))
        c=vary(soot if burnt else dust,.47)
        for i in range(5):
            tri(verts[i-1],verts[i],pt,vary(c))
    def crater(x,y,R):
        n=39 if x>-500 else 22
        ring=[(cos(tau*i/n)*u(.83,1.18),sin(tau*i/n)*u(.81,1.19)) for i in range(n)]
        last=None
        for (s,z,c) in [(1.7,.015,(62,58,53)),(1.2,.022,(44,43,40)),(.91,.11*R,(61,54,47)),(.67,.18*R,(79,71,59)),(.5,.07*R,(43,39,35)),(.34,.019,(19,18,17))]:
            new=[(x+a*s*R,y+b*s*R,z*u(.55,1.5) if s<=1 and s>.34 else z) for a,b in ring]
            if last:
                for i in range(n): q(last[i-1],last[i],new[i],new[i-1],vary(c,.29))
            last=new
        for i in range(n): tri(last[i-1],last[i],(x,y,.013),(13,13,12))
        for i in range(88 if n>30 else 40):
            a=u(0,tau)
            radius=u(.6,2.9)*R
            X,Y=x+cos(a)*radius,y+sin(a)*radius
            if -395<X<23 and abs(Y)<6: continue
            rubble(X,Y,u(.013,.13)*R*(R/radius)**1.28,i%3==0)
        for i in range(n//2):
            a=tau*i/(n//2)+u(-.08,.08)
            X=x+R*cos(a);Y=y+R*sin(a)
            for j in range(6):
                da=a+u(-.4,.4)
                X1,Y1=X+cos(da)*u(.06,.38)*R,Y+sin(da)*u(.06,.38)*R
                stripe(X,Y,X1,Y1,R*(.03-.004*j),soot,.025)
                X,Y=X1,Y1
    for hole in [(56,-9,6.1),(38,6,3.4),(83,11,9),(19,19,3),(1,17,2.8),(-32,15,3.4),(-89,18,4.5),(-164,16,3.3),(-235,20,4.8),(-335,-14,3.4),(-391,14,4.1),(-441,3,10),(-476,-10,8.6),(-488,16,5.3),(-550,23,11),(-710,-9,7),(-1114,7,9),(-1140,0,8.8),(-1470,23,18),(-1815,-14,12)]:
        crater(*hole)
    # Decapitated fuselage with ripped metal skin, bent wing and a separated nozzle
    def wreck(X,Y,A,sc):
        def p(x,y,z):
            return X+sc*(cos(A)*x-sin(A)*y),Y+sc*(sin(A)*x+cos(A)*y),sc*z
        v=None
        for j,(x,z,h) in enumerate([(-7,.38,.03),(-5,.65,.45),(-3.1,.76,.74),(-1,.76,.73),(2.5,.67,.63),(3.4,.61,.56)]):
            w=[p(x+(u(-.71,.55) if j==5 else 0),sin(i*tau/12)*h,z+cos(i*tau/12)*h) for i in range(12)]
            if v:
                for i in range(12):
                    c=pick([dust,soot,metal,olive]) if j>2 else olive
                    q(v[i-1],v[i],w[i],w[i-1],vary(c))
            v=w
        for a in (-1,1):
            q(p(-2,0,.54),p(1,0,.54),p(3,4*a,.21),p(2,3.8*a,.16),olive)
            q(p(2,3.8*a,.16),p(3,4*a,.21),p(3.3,4.6*a,.32),p(2.4,4.4*a,.66),metal)
            q(p(-4,.32*a,1.1),p(-3,.23*a,1.73),p(-2,.22*a,1.77),p(-1,.37*a,1.19),glass)
            pole(p(-3,-.22,1.72),p(-3,.23,1.72),sc*.048,silver,4)
            pole(p(-3,.23*a,1.72),p(-3,.38*a,1.19),sc*.051,soot,4)
        pole(p(4,.05,.83),p(7.2,.95,.58),.61*sc,metal,12,.47*sc,soot)
        pole(p(6.8,.84,.62),p(7.5,1.06,.57),.49*sc,soot,12)
        q(p(4.3,.2,1.2),p(6.7,.8,.78),p(7.9,.31,3.27),p(7.14,.12,3.42),olive)
        q(p(7.14,.12,3.42),p(7.9,.31,3.27),p(8.03,.15,3.5),p(7.39,-.01,3.68),scarlet)
        tri(p(5.3,.5,.71),p(7.4,.98,.71),p(7.3,-2,.39),metal)
        for i in range(64):
            x,y,z=p(u(-8,9),u(-6,6),0)
            rubble(x,y,u(.042,.37)*sc,True)
            if i<19: tri((x,y,.02),(x+u(-.41,.24),y+u(-.55,.61),u(.19,.57)),(x+u(-.71,.51),y+u(-.4,.92),.02),pick((rust,soot,silver,olive)))
        fires.append((*p(2.3,.05,.72),sc*1.54))
    wreck(46,-4.2,.18,1.15)
    wreck(-17,24,-.46,1.07)
    wreck(-115,-32,1.37,1)
    wreck(-207,36,.39,1.2)
    wreck(-550,-49,-.64,1.1)
    fires.extend([(62,-5,.25,1.7),(-89,18,.8,1.5),(-438,1,1.3,3.4),(-720,-9,.7,4.2)])
    # Parallel hardstands and ground crew
    for side in [-1,1]:
        rect(-330,123*side,1000,85,(92,91,85),-.028)
        rect(-1130,125*side,638,63,(91,90,83),-.028)
        rect(-221,51*side,632,29,(83,83,77),-.035)
        rect(-725,173*side,1980,11,asphalt,-.035)
        for i in range(-24,6):
            x=30*i
            rect(x,side*123,.091,85,asphalt,-.022)
            rect(x+9,side*93,.193,8,ochre,-.022)
            rect(x-7.5,side*93,.193,8,ochre,-.022)
            rect(x-12,side*90,5.1,.21,ochre,-.022)
        for x in [-505,-362,-178,-109,75]:
            rect(x,side*44,13.5,48,asphalt,-.024)
            rect(x,side*44,.18,48,ochre,-.019)
            for i in (-1,1): rect(x+5.65*i,side*44,.2,48,chalk,-.019)
    def truck(x,y,style,clr=olive):
        # 6x6, common service chassis with canvas, fuel and flat-bed variants
        c=vary(clr)
        box(x,y,.48,6.9,2,.43,soot,True)
        box(x-2.34,y,.75,2.75,2.39,.82,c,True)
        box(x-1.99,y,1.5,1.82,2.29,.9,c)
        box(x-1.99,y,2.37,1.94,2.46,.16,rgb(c,.82))
        box(x-3.48,y,1.42,.65,2.13,.27,c)
        box(x-3.75,y,1,.15,1.62,.5,soot)
        box(x-3.86,y,.71,.29,2.41,.25,metal)
        for i in range(4): box(x-3.836,y,1.1+.099*i,.032,1.61,.029,rgb(c,1.19))
        for side in [-1,1]:
            box(x-2.92,y+.519*side,1.68,.062,.96,.63,glass)
            box(x-2.17,y+1.145*side,1.68,1.15,.06,.61,glass)
            box(x-3.76,y+.97*side,1.1,.13,.23,.21,lamp if style==0 else chalk)
            box(x+3.4,y+.94*side,.82,.15,.24,.14,scarlet)
            if style==0:
                box(x+1.37,y+side*1.224,1.65,4.03,.036,.133,(175,159,118))
                box(x-1.74,y+side*1.201,1.12,1.04,.041,.29,(171,139,106))
                for j in range(6):
                    box(x+3.22,y+side*1.249,1.23+.28*j,.44,.036,.034,metal)
                box(x+3.24,y+side*1.253,1.14,.045,.047,1.57,silver)
                pole((x-1.21,y+side*.73,2.84),(x+3.46,y+side*.73,2.84),.079,metal,9)
                box(x-2.68,y+side*1.378,1.95,.14,.14,.33,soot)
                box(x-2.65,y+side*1.227,1.7,.087,.30,.072,metal)
            box(x-2.6,y+1.24*side,1.14,1.66,.26,.12,metal)
            box(x+1.73,y+1.17*side,1.13,3.4,.31,.12,metal)
            for xx in (-2.63,.86,2.61):
                p=x+xx
                pole((p,y+.91*side,.53),(p,y+1.32*side,.53),.53,tire,20)
                pole((p,y+1.32*side,.53),(p,y+1.39*side,.53),.29,metal,14)
        if style==1:
            pole((x-1,y,1.97),(x+3.42,y,1.97),1.057,clr,14)
            for j in [0,2.5]:
                pole((x+j,y,1.97),(x+j+.134,y,1.97),1.085,rgb(soot,1.3),14)
            cyl(x+1.1,y,2.91,.46,.24,metal,6)
        else:
            box(x+1.36,y,.86,4.28,2.37,.89,c,True)
            if style!=2:
                box(x+1.36,y,1.71,4.32,2.4,1.06,rgb(c,1.25))
                pole((x-.81,y,2.36),(x+3.5,y,2.36),.79,rgb(c,1.25),10)
            for j in range(6): box(x-.69+.78*j,y,.97,.09,2.45,(.79 if style==2 else 1.83),rgb(c,.83))
        if style==0: cyl(x-2.04,y,2.52,.126,.18,red,6)
    for x,y,t in [(37,24,1),(6,33,0),(-36,37,2),(-58,40,1),(-74,50,0),(-161,34,0),(-285,36,2),(-288,41,1),(-379,35,2),(-98,-37,2),(62,-48,1),(-72,-49,0),(-19,-32,2),(-349,-33,1)]:
        truck(x,y,t, (113,43,28) if t==0 else olive)
    for i in range(24): truck(u(-770,120),pick([1,-1])*u(85,97),i%3)
    # Temporary concrete roadblocks, chipping and hazard panels
    for x0,y0,n in [(14,26,4),(-31,28,6),(-69,28,3),(-141,27,5),(83,-32,7),(-87,-29,7),(-274,29,5),(-50,-25,4)]:
        for i in range(n):
            x=x0+3.24*i; y=y0+u(-.11,.11)
            box(x,y,0,3.07,.69,.29,vary(concrete))
            box(x,y,.25,3.04,.34,.65,vary(concrete))
            for side in [-1,1]:
                for j in range(5):
                    a=x-1.49+.52*j
                    b=y+side*.178
                    q((a,b,.29),(a+.26,b,.29),(a+.56,b,.88),(a+.3,b,.88),ochre if j%2 else soot)
    # Protective aircraft shelters. Segmented shell under a reinforced rib, torn sections
    def hangar(x,y,s,w,d,h,damage=False):
        n=16
        front=y-s*d*.5
        def edge(i,dy,thick=0):
            t=pi*i/n
            return (x-(w/2+thick)*cos(t),front+s*dy,h*(.28+.72*sin(t))+thick*sin(t))
        c=vary(pick([(111,111,94),(92,99,88),(107,101,87)]))
        roof=rgb(c,.78)
        box(x,y,0,w,d,.29,asphalt)
        for a in [-1,1]:
            box(x+a*(w/2-.31),y,0,.62,d,h*.295,c)
            box(x+a*(w/2-.48),front,.02,1.18,.86,h*.35,concrete)
        box(x,y+s*(d/2-.15),0,w,.46,h*.29,c)
        for i in range(n):
            tri(edge(i,d),edge(i+1,d),(x,front+s*d,h*.28),c)
            q(edge(i,0,.34),edge(i+1,0,.34),edge(i+1,0,-.14),edge(i,0,-.14),concrete)
            q(edge(i,0,.34),edge(i+1,0,.34),edge(i+1,.68,.34),edge(i,.68,.34),rgb(concrete,.8))
            for j in range(4):
                a=d*j/4; b=d*(j+1)/4
                if damage and (i-5)**2 + (j-1)**2*3 < 15:
                    if j==0 or i in [3,5,7]:
                        pt=list(edge(i+1,b));pt[2]*=u(.15,.65)
                        tri(edge(i,a),edge(i+1,a),tuple(pt),vary(soot,.53))
                    continue
                k=vary(roof,.065)
                q(edge(i,a),edge(i+1,a),edge(i+1,b),edge(i,b),k)
                if j: q(edge(i,a,.096),edge(i+1,a,.096),edge(i+1,a+.17,.096),edge(i,a+.17,.096),metal)
        # Segmented rolling doors and lamps
        if not damage:
            gap=pick([.02,.04,.37,.64])
            for i in range(16):
                f=(i-7.5)/8
                height=h*(.28+.72*sqrt(max(.001,1-(abs(f)+.061)**2)))
                if abs(f)>gap:
                    box(x+f*w*.5,front+s*.77,.18,w/16-.06,.23,height-.29,vary(olive))
                    if height>h*.63: box(x+f*w*.5,front+s*.635,h*.55,w/16-.23,.09,.68,glass)
                else:
                    box(x+f*w*.5,front+s*3,.12,w/16,.23,height-.25,soot)
            box(x,front-s*.2,h-.19,1.67,.63,.31,metal,True)
            box(x,front-s*.57,h-.12,1.26,.14,.18,lamp)
        else:
            for i in range(19):
                a=(x+u(-w*.42,w*.48),front+s*u(0,d*.6),u(.18,1.76))
                b=(x+u(-w*.43,w*.46),front+s*u(-4,d*.46),u(.22,h*.47))
                pole(a,b,u(.05,.21),pick([rust,soot]),4)
            fires.append((x-w*.17,front+s*3,1.2,3.3))
    for s in (1,-1):
        for j,x in enumerate((-26,-76,-126,-178,-230,-287,-337,-389,-440,-494,-550,-600,-654,-715,-777)):
            if (j in [2,3,4] and s==1) or (j in [0,1,5,6,7,10,11] and s<0): continue
            hangar(x,s*u(121,132),s,u(29,40),u(31,42),u(9.8,13.8),(s,j) in [(1,1),(-1,3),(1,8),(1,12)])
        for j in range(8):
            x=104-j*26; y=s*53
            if j in [1,2,6] or (s==1 and j in [3,4,5]):continue
            # U-shaped revetments
            box(x,y+10*s,0,22,1.4,3.6,vary(olive))
            for a in [-1,1]:
                box(x+a*11,y,0,1.4,22,3.56,vary(olive))
                for i in range(-5,6): box(x+a*11,y+i*2,0,1.68,.12,3.7,metal)
            for i in range(-5,6): box(x+i*2,y+s*10,0,.12,1.69,3.7,metal)
    # Tank farm behind the field
    for x0,y0 in [(50,117),(-135,-208),(-734,234),(-1263,140),(-1540,-321)]:
        rect(x0,y0,68,51,asphalt,-.021)
        for i in range(3):
            for j in range(2):
                x=x0+(i-1)*21;y=y0+(j-.5)*21
                c=pick([silver,olive,concrete])
                cyl(x,y,0,8,9,c,13)
                cyl(x,y,8.7,8.16,.61,metal,13)
                cyl(x,y,9.3,8.07,1.61,c,13,.41)
                cyl(x,y,1.1,8.06,.44,scarlet,13)
                box(x-1,y-8,0,.78,.24,9.41,metal)
            pole((x,y0-19,2.16),(x,y0+19,2.16),.38,rust,6)
        pole((x0-21,y0-20,2.16),(x0+21,y0-20,2.16),.42,metal,6)
    fires.extend([(28,107,9.6,4.7),(-114,-197,7.6,4.6),(-735,215,4.3,5.5),(-1241,150,9.4,7.1)])
    def lattice(x,y,z,h,w):
        for i in range(7):
            c=scarlet if i%2==0 else chalk
            a=z+i*h/7; b=a+h/7
            for j in range(4):
                f=pi*j/2+pi/4
                g=f+pi/2
                r0=w*(1-.125*i); r1=w*(1-.125*(i+1))
                p=(x+r0*cos(f),y+r0*sin(f),a)
                p1=(x+r1*cos(f),y+r1*sin(f),b)
                p2=(x+r1*cos(g),y+r1*sin(g),b)
                pole(p,p1,w*.043,c,4)
                pole(p,p2,w*.027,c,3)
                pole(p1,p2,w*.035,c,3)
        cyl(x,y,z+h,.124,h*.13,metal,6)
        cyl(x,y,z+h*1.13,.166,.28,red,6)
        for j in range(3):
            f=tau*j/3
            pole((x,y,z+h*.71),(x+cos(f)*w*4,y+sin(f)*w*4,z),.021,metal,3)
    def tower(x,y):
        box(x,y,0,9.5,8.4,17.75,vary(concrete))
        box(x,y,0,13.8,10.7,4.93,concrete)
        for i in range(4):
            box(x,y,5.2+i*3.2,9.86,8.66,.22,metal)
            for j in range(-2,3):
                box(x+j*1.81,y,6.15+i*3.2,1.37,8.46,1.12,glass if r.random()>.16 else sunlit)
            box(x,y,6.15+i*3.2,9.61,4,1.12,glass)
        for s in [-1,1]:
            box(x+s*4.26,y,4.89,.43,8.94,12.89,chalk)
            box(x+s*4.75,y-3.61,0,.39,.39,17.45,metal)
        # Observation deck, weather lip and flared octagon glazing
        cyl(x,y,17.64,8.9,.78,metal,10)
        cyl(x,y,18.42,6.8,1.21,silver,10)
        cyl(x,y,19.63,6.8,2.94,glass,10,7.75,(59,82,87))
        cyl(x,y,22.57,8.74,.49,metal,10)
        cyl(x,y,23.06,8.28,.77,silver,10,5.66)
        for j in range(30):
            a=tau*j/30; b=tau*(j+1)/30
            def pt(t,rad,z): return x+cos(t)*rad,y+sin(t)*rad,z
            pole(pt(a,6.81,19.52),pt(a,7.78,22.71),.097,metal,5)
            pole(pt(a,8.5,18.42),pt(a,8.5,19.45),.052,metal,4)
            pole(pt(a,8.5,19.45),pt(b,8.5,19.45),.061,silver,4)
            if j%5==0:
                pole(pt(a,8.5,19.45),pt(a,8.5,19.61),.116,red,6)
            if j%3==0:
                pole(pt(a,7.27,20.95),pt(a,7.37,21.08),.121,lamp,6)
        for j in range(6):
            a=tau*j/6
            cyl(x+cos(a)*4.6,y+sin(a)*4.6,23.47,.08,u(.82,5.4),metal,5)
        box(x,y,23.58,5.2,4.7,1.7,concrete)
        cyl(x,y,25.28,.47,1.65,metal,7)
        # Louvered rotating-scan aerial
        for j in range(7):
            pole((x-3.66,y-1.83,26.33+j*.24),(x+3.66,y+1.83,26.33+j*.24),.086,silver,5)
        for j in range(-3,4): cyl(x+j*1.19,y+j*.595,26.17,.098,1.68,metal,5)
        cyl(x+3.57,y+1.79,27.95,.129,.19,red,6)
    tower(-46,53)
    lattice(-57,59,0,28,1.82)
    lattice(-96,114,0,43,2.35)
    lattice(89,56,0,35,2.44)
    lattice(-410,-173,0,47,3.1)
    lattice(-1403,207,0,85,5)
    lattice(-1774,-202,0,63,4)
    def dish(x,y,z,R):
        cyl(x,y,0,R*.87,z*.42,concrete)
        cyl(x,y,z*.42,R*.44,z*.47,metal)
        cyl(x,y,z*.45,R*.98,.51,silver)
        pole((x,y,z*.86),(x+R*.28,y-R*.44,z+R*.38),.41,metal)
        axis=unit((.3,-.75,.65))
        e=unit(cross(axis,(0,0,1))); f=cross(axis,e)
        def pt(i,w):
            a=i*tau/24
            return add((x,y,z),mul(add(mul(axis,.42*w*w),add(mul(e,cos(a)*w),mul(f,sin(a)*w))),R))
        for j in range(24):
            tri(pt(j,.3),pt(j+1,.3),(x,y,z),concrete)
            for i in range(3,10,2):
                a=i*.1; b=a+.16
                q(pt(j,a),pt(j,b),pt(j+1,b),pt(j+1,a),silver)
            pole(pt(j,1),pt(j+1,1),.088,metal,4)
            pole(pt(j,.12),pt(j,.94),.049,metal,4)
            if j%6==0: pole(pt(j,.97),add((x,y,z),mul(axis,R*1.1)),.073,metal,4)
        pole(add((x,y,z),mul(axis,R*1.1)),add((x,y,z),mul(axis,R*1.17)),.54,soot,7)
    dish(-167,126,18,8.8)
    dish(89,-114,11,6.3)
    dish(-623,189,24,11.2)
    dish(-1249,-170,31,9.8)
    # Perimeter floodlight banks; collapsed towers damaged at the base
    def flood(x,y,h,lean):
        a=cos(lean)*h
        b=sin(lean)*h
        side=1 if y>0 else -1
        box(x,y,0,1.39,1.39,1.06,concrete)
        pole((x,y,.4),(x+b,y,1+a),.22,metal,7,.11)
        box(x+b,y,1+a,4.97,.46,1.54,metal,True)
        for i in range(-2,3):
            for j in range(2):
                lit=lean==0 and r.random()>.23
                box(x+b+i*.941,y-side*.27,a+1.14+.71*j,.69,.14,.55,lamp if lit else soot)
        if lean==0: cyl(x,y,h+2.54,.133,.24,red,6)
    for i in range(-7,3): flood(i*73-13,36,u(10,16),1.43 if i==-3 else 0)
    for i in [-5,-3,-2,0,2,3]: flood(i*83+3,-60,u(11,16),1.44 if i==2 else 0)
    # Radar van and low twin-barrel AA mounts by the side taxiway
    def aaa(x,y):
        a=u(.1,.9)
        cyl(x,y,0,3.8,.45,concrete,9)
        cyl(x,y,.43,2.6,.62,olive,9)
        box(x,y,.89,3.1,3.51,1.46,olive)
        box(x,y,2.35,2.65,1.58,.78,rgb(olive,.85))
        for s in [-1,1]:
            p=x+s*.69
            box(p,y,1.49,.51,4.28,.68,metal)
            pole((p,y,1.98),(p,y+5*cos(a),1.98+5*sin(a)),.174,soot,7,.093)
            pole((p,y+4.81*cos(a),1.98+4.81*sin(a)),(p,y+5.48*cos(a),1.98+5.48*sin(a)),.159,metal,6)
        cyl(x+1,y-.66,2.45,.085,2.81,metal,5)
        for j in range(14):
            f=tau*j/14
            if j==10: continue
            cyl(x+cos(f)*5,y+sin(f)*5,0,1.2,u(.91,1.29),vary(dust),6,1.03)
    for x,y in [(-135,47),(12,47),(-237,53),(-320,-59),(-664,50),(-918,-79)]: aaa(x,y)
    # Motor pool, barrack roofs, shuttered workshops
    for x0,y0 in [(-226,137),(-530,215),(-767,363),(-1220,342),(-1040,155),(-1440,168),(-912,-160),(-1820,155)]:
        for i in range(5):
            x=x0+i*37
            y=y0+u(-4,4)
            w=u(17,30); d=u(28,40); h=pick([5,5.9,7.5,8.7])
            box(x,y,0,w,d,h,vary(concrete),False,metal)
            if r.random()<.5:
                box(x+3,y,h,w*.58,d*.81,1.31,metal)
                cyl(x-6,y-4,h,1.28,2.43,concrete,7)
            else:
                for s in [-1,1]:
                    q((x,y-d*.52,h+2.35),(x+s*w*.54,y-d*.52,h),(x+s*w*.54,y+d*.52,h),(x,y+d*.52,h+2.35),vary(olive))
                    tri((x-w*.5,y+s*d*.5,h),(x+w*.5,y+s*d*.5,h),(x,y+s*d*.5,h+2.35),concrete)
            for j in range(-2,3):
                box(x+j*w*.175,y,2,w*.113,d+.11,h*.38,glass if r.random()<.9 else sunlit)
            if x0==-226 and i==0: fires.append((x,y,h,3.3))
    for x,y in [(-1019,77),(-1464,92),(-901,-48),(-2040,109),(-301,153)]:
        fires.append((x,y,.6,u(3.6,6.1)))
    # Mixed industrial and residential grid. Scale kept consistent with the flight path.
    def avenue(x0,y0,x1,y1,w):
        stripe(x0,y0,x1,y1,w*1.24,dust,.06)
        stripe(x0,y0,x1,y1,w,asphalt,.09)
        stripe(x0,y0,x1,y1,w*.068,(117,113,99),.13)
    def stack(x,y,H):
        cyl(x,y,0,7,H,concrete,9,4)
        for i in range(3):
            t=.54+.17*i
            cyl(x,y,t*H,7.1-3*t,.09*H,scarlet,9,6.9-3*t)
        cyl(x,y,H,4.1,1.4,soot,9)
        cyl(x,y,H+1.4,1.27,1.18,red,6)
    def plant(x,y):
        box(x,y,0,182,68,26,dust,False,metal)
        for i in range(7):
            box(x+i*24-72,y,26,18,71,4,vary(silver))
            box(x+i*24-72,y,12,18,69,6,glass)
        for i in range(3):
            stack(x+i*57-57,y+44,u(93,122))
            X=x+92*i-92
            cyl(X,y-93,0,36,43,silver,14,21.5)
            cyl(X,y-93,43,21.5,18,concrete,14,19.5)
            cyl(X,y-93,61,19.5,24,silver,14,22.7)
            cyl(X,y-93,85,22.9,1.41,soot,32)
            cyl(X,y-93,86.4,22.91,.18,silver,32)
            cyl(X,y-93,86.58,21.89,.14,(31,30,29),32)
            for m in range(32):
                a=tau*m/32
                pole((X+36.2*cos(a),y-93+36.2*sin(a),1),(X+21.7*cos(a),y-93+21.7*sin(a),43),.25,concrete,4)
        for j in (-1,1):
            box(x+198*j,y-45,0,84,143,18,concrete,False,rgb(olive,1.15))
        fires.append((x-52,y+11,28,13))
    plant(-1830,620)
    plant(-3306,1150)
    plant(-4690,2410)
    avenue(-6300,340,380,340,23)
    avenue(-4650,-680,-4650,4930,24)
    avenue(-2400,-1210,-2400,4950,24)
    avenue(-5900,1880,-190,1880,31)
    avenue(-6170,3750,-390,3750,23)
    for j in [(-2400,340),(-4650,340),(-2400,1880),(-4650,1880),(-2400,3750)]:
        for d in [76,100]:
            for i in range(24):
                a,b=tau*i/24,tau*(i+1)/24
                stripe(j[0]+cos(a)*d,j[1]+sin(a)*d,j[0]+cos(b)*d,j[1]+sin(b)*d,12,asphalt,.19)
    # Staggered blocks, low ash-darkened rows and bright rooftop plant
    roof_rng=Random(259)
    def roof_detail(xx,yy,ww,dd,H,roof):
        # Parapets, cooling plants and roof service access, independent seed.
        if H<15 or xx>0 or yy>2500:return
        for k in (-1,1):
            box(xx+ww*.49*k,yy,H-.33,.46,dd,1.04,rgb(roof,1.24))
            box(xx,yy+dd*.49*k,H-.33,ww,.47,1.04,rgb(roof,1.18))
        for k in range(roof_rng.randint(1,3)):
            x=xx+roof_rng.uniform(-.23,.23)*ww
            y=yy+roof_rng.uniform(-.21,.21)*dd
            box(x,y,H,ww*.19,dd*.18,1.63,rgb(roof,1.41),False,rgb(roof,1.24))
            box(x,y,H+1.63,ww*.153,dd*.14,.15,rgb(roof,.66))
        if H>73:
            cyl(xx-ww*.35,yy+dd*.32,H,.30,H*.14,metal,5,.16)
    from ruins import Damage
    damage=Damage(tri,q,box,pole,rect,stripe,fires)
    def district(x,y,cols,rows,step):
        for i in range(cols):
            X=x+i*step
            stripe(X-step*.5,y-step*.5,X-step*.5,y+(rows-.5)*step,14,asphalt,.015)
            for j in range(rows):
                Y=y+j*step
                if not i: stripe(X-step*.5,Y-step*.5,X+step*(cols-.5),Y-step*.5,12,asphalt,.021)
                roll=r.random()
                if roll<.14:
                    rect(X,Y,step*.86,step*.87,vary((58,66,43)),.024)
                    continue
                rect(X,Y,step*.87,step*.86,vary((79,78,71)),.028)
                hbase=u(8,25) if roll<.82 else u(43,112)
                for v in [-1,1]:
                    for w in [-1,1]:
                        if r.random()<.14: continue
                        xx=X+v*step*u(.177,.25)
                        yy=Y+w*step*u(.181,.251)
                        ww=step*u(.17,.33)
                        dd=step*u(.17,.33)
                        H=hbase*u(.61,1.37)
                        colour=vary(pick([concrete,dust,(116,111,99),(75,82,84)]),.23)
                        roof=vary(pick([asphalt,(120,116,114),metal,olive]))
                        if damage.replace(xx,yy,ww,dd,H,colour):continue
                        box(xx,yy,0,ww,dd,H,colour,False,roof)
                        if H>46 or r.random()<.18:
                            box(xx,yy,H,ww*.67,dd*.71,H*.13,colour,False,roof)
                            roof_detail(xx,yy,ww*.67,dd*.71,H*1.13,roof)
                        else:roof_detail(xx,yy,ww,dd,H,roof)
                        if H>48:
                            for k in range(1,7):
                                z=H*k/7
                                q((xx-ww*.47,yy-dd*.5-.22,z),(xx+ww*.47,yy-dd*.5-.22,z),(xx+ww*.47,yy-dd*.5-.22,z+2.44),(xx-ww*.47,yy-dd*.5-.22,z+2.44),glass if r.random()>.065 else sunlit)
                            if H>92: cyl(xx,yy,H*1.13,.74,1.83,red,4)
                        if r.random()<.17:
                            rect(xx,yy,ww*.54,dd*.65,metal,H+.16)
                        if i%4==1 and j%4==2 and v==w==-1:
                            fires.append((X,Y,2,u(8,17)))
    district(-2210,954,11,6,144)
    district(-2210,2070,10,11,144)
    district(-4410,1420,13,3,148)
    district(-4410,2080,13,11,148)
    district(-4455,554,5,5,142)
    district(-3110,519,4,6,132)
    district(-6050,750,8,7,156)
    district(-6050,2130,6,9,168)
    district(-722,520,6,8,143)
    # Low, irregular field boundaries and broken scrub along the apron
    for i in range(830):
        x=u(-5460,330); y=u(-370,470)
        if -2100<x<280 and abs(y)<190: continue
        if -2410<x<-2390: continue
        rect(x,y,u(20,89),u(12,58),vary(pick([(74,78,53),(81,72,55),(65,66,56)]),.21),u(-.044,-.04))
    for i in range(975):
        x=u(-868,145)
        y=pick([1,-1])*u(24,33)
        a=u(.13,.57)
        c=vary(pick([dust,olive,(92,83,55)]))
        for j in range(3):
            tri((x-a,y,.01),(x+a,y+.07,.01),(x+u(-a,a),y+u(-a,a),u(.2,.77)*a),c)
            x+=u(.17,.47); y+=u(-.21,.44)
    damage.fallout()
    return fires
