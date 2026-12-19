"""Original orbital siege vessel. Coordinates in metres. Nose towards -X."""
from math import pi,sin,cos
from random import Random

def build(tri):
    r=Random(73191)
    u=r.uniform
    dark=(19,22,26)
    iron=(47,53,60)
    armour=(67,72,77)
    silver=(98,96,92)
    deep=(29,30,33)
    bronze=(81,65,53)
    glow=(255,89,21,4.7)
    slit=(255,146,48,6.6)
    hot=(255,161,57,15.)
    heat=(221,49,8,2.4)
    def tint(c,k):
        return tuple(max(0,min(255,round(v*k))) for v in c[:3])+c[3:]
    def quad(a,b,c,d,col):
        tri(a,b,c,col)
        tri(a,c,d,col)
    def cap(pts,c):
        for j in range(2,len(pts)):
            tri(pts[0],pts[j-1],pts[j],c)
    def loft(rings,c,palette=None):
        cap(rings[0][::-1],c)
        cap(rings[-1],c)
        for a,b in zip(rings,rings[1:]):
            for i in range(len(a)):
                j=(i+1)%len(a)
                quad(a[i],a[j],b[j],b[i],tint(c,palette[i]) if palette else c)
    def hull(rows,c):
        profiles=[]
        for x,y,w,b,t in rows:
            h=t-b
            profiles.append([(x,y+j*w,b+k*h) for j,k in [(-.74,0),(.74,0),(1,.32),(1,.76),(.68,1),(-.68,1),(-1,.76),(-1,.32)]])
        loft(profiles,c,[.59,.93,.8,1.22,1.12,1.24,.9,.77])
    def flank(poly,a,b,c):
        loft([[(x,y,z) for x,z in poly] for y in [a,b]],c)
    def box(x,y,z,a,b,d,c):
        flank([(x-a*.5,z-d*.5),(x+a*.5,z-d*.5),(x+a*.5,z+d*.5),(x-a*.5,z+d*.5)],y-b*.5,y+b*.5,c)
    # Axial truss and two pairs of split, forward-raked vanes
    hull([(-215,0,3,3,5),(-167,0,21,-1,10),(-64,0,46,-12,17),(35,0,55,-19,15),(122,0,44,-11,13),(225,0,15,2,9)],dark)
    hull([(-148,0,13,9,11),(-36,0,44,8,25),(41,0,42,15,30),(70,0,38,18,28),(106,0,19,14,19)],iron)
    hull([(-136,0,6,10,12),(-39,0,20,23,27),(-18,0,20,24,32),(31,0,20,27,34),(39,0,15,29,32)],armour)
    hull([(-28,0,14,30,32),(-5,0,13,31,37),(18,0,9,30,38),(22,0,8,29,34)],deep)
    for side in [-1,1]:
        s=side
        lead=-246 if s<0 else -215
        hull([(lead,s*25,2,3,5),(-184,s*31,12,0,12),(-108,s*45,30,-7,19),(-68,s*49,30,-8,19),(-27,s*54,19,-5,12)],iron)
        hull([(lead+7,s*29,2,5,6),(-137,s*40,16,10,18),(-67,s*52,22,15,23),(-48,s*51,18,14,23)],armour)
        hull([(-198,s*42,1,-3,-2),(-134,s*55,16,-12,4),(-79,s*62,19,-14,7),(-47,s*66,10,-14,2)],deep)
        hull([(-165,s*60,1,5,6),(-115,s*74,8,0,11),(-36,s*80,15,-6,11),(-17,s*79,14,-1,7)],armour)
        # Truncated flank and aft thrust spines. The breaks are real openings.
        hull([(-80,s*34,21,-11,10),(-37,s*40,29,-18,14),(53,s*44,29,-19,17),(81,s*48,34,-18,15),(104,s*43,26,-12,7)],deep)
        hull([(32,s*72,10,5,10),(45,s*78,21,-7,16),(94,s*82,18,-8,14),(159,s*83,8,-1,7),(175,s*82,5,2,4)],iron)
        hull([(20,s*49,16,11,17),(54,s*53,28,11,23),(100,s*55,26,10,21),(180,s*46,13,4,14),(216,s*43,4,3,6)],armour)
        hull([(50,s*48,15,-18,2),(99,s*59,22,-15,5),(172,s*42,21,-7,1),(216 if s<0 else 243,s*32,8,-6,0)],deep)
        hull([(45,s*24,13,-27,-10),(91,s*32,23,-23,-6),(127,s*41,19,-22,-5),(149,s*43,10,-17,-10)],iron)
        hull([(109,s*31,4,14,16),(142,s*30,6,13,18),(237,s*24,2,14,15)],deep)
        hull([(-119,s*29,4,-8,-5),(-37,s*34,23,-21,-8),(12,s*38,21,-26,-8),(42,s*31,18,-21,-9)],iron)
        # Angular tiles overlap the large surfaces
        def plate(a,b,P,c):flank(P,s*a,s*b,c)
        plate(48,69,[(-182,6),(-128,14),(-105,15),(-121,7),(-157,3)],armour)
        plate(60,85,[(-128,3),(-96,13),(-72,13),(-82,1),(-115,-3)],iron)
        plate(70,90,[(-91,12),(-64,15),(-24,14),(-12,9),(-65,7)],armour)
        plate(55,75,[(-112,-6),(-67,-3),(-32,-5),(-46,-12),(-85,-12)],iron)
        plate(64,81,[(-72,-11),(-45,-17),(-8,-18),(-15,-9)],armour)
        plate(64,79,[(-18,-17),(-1,-22),(37,-21),(49,-14),(14,-11)],deep)
        plate(43,91,[(-53,9),(-39,17),(15,19),(35,12),(23,6),(-22,6)],iron)
        plate(69,79,[(-27,-11),(-18,8),(40,6),(49,-11)],dark)
        plate(67,87,[(-36,-8),(-30,6),(-13,6),(-23,-11)],deep)
        plate(75,92,[(33,-8),(43,6),(93,4),(69,-7)],iron)
        plate(83,102,[(36,6),(52,17),(103,15),(118,11),(85,8)],armour)
        plate(79,99,[(58,-6),(72,-11),(126,-9),(139,-4)],deep)
        plate(52,85,[(88,16),(112,18),(157,15),(138,11),(129,10)],iron)
        plate(51,68,[(128,-9),(166,-7),(189,-8),(146,-13),(139,-14)],armour)
        # Central exposed reactor cavity, stepped aperture and serrated shutter
        plate(79,79.6,[(-21,1),(-12,5),(36,4),(24,-7),(-21,-6)],heat)
        plate(79.6,80,[(-16,1),(-11,3),(30,2),(23,-4),(-20,-4)],glow)
        plate(80,80.6,[(-4,1),(22,.4),(16,-2.6),(-9,-2.6)],hot)
        for x in [-17,-12,-7,23,28,33,38]:
            plate(80.7,82.7,[(x-6,-7),(x+1,5),(x+3,5),(x-4,-7)],deep)
        plate(77,94,[(-41,6),(-27,9),(37,9),(51,5),(40,4),(-13,5)],armour)
        plate(75,88,[(-30,-5),(35,-8),(31,-13),(-15,-12)],iron)
        # Tight grooves of glowing strips
        for x,y,z,d in [(-142,69,7,19),(-102,85,5,20),(-62,90,10,38),(-53,81,-12,15),(65,102,11.4,35),(81,99,-7.6,25),(111,85,14,18),(157,68,-10,12)]:
            box(x,s*(y+.25),z,d,.55,1.31,dark)
            box(x,s*(y+.60),z,d*.91,.24,.38,slit if u(0,1)<.5 else glow)
            for j in range(3):
                box(x+u(-.41,.41)*d,s*(y+.91),z,u(.45,1.3),.63,1.41,iron)
        for x,y,z,d in [(-90,76,0,43),(-6,68,17,48),(17,72,-14,35),(92,84,2,36),(117,43,-17,28)]:
            for j in range(22):
                w=u(1,8)
                box(x+u(-d,d),s*(y+u(-6,3)),z+u(-3,3),w,u(1.5,8),u(.48,2.45),r.choice([deep,iron,armour,bronze,dark]))
        for j in range(12):
            x=-74+j*3.5
            plate(78,94,[(x,-5),(x+1,-5),(x+5,6),(x+3,6)],iron if j%3 else bronze)
        for j in range(11):
            x=115+j*2.8
            plate(62,82,[(x,-3),(x+1,-3),(x+4,7),(x+2,7)],deep)
    # Belly aperture. Nested octagonal rings with radial vanes
    def disc(x,y,rad,z0,z1,c,n=12):
        loft([[(x+rad*cos(i*2*pi/n),y+rad*sin(i*2*pi/n),z) for i in range(n)] for z in [z0,z1]],c)
    for rad,z,c in [(35,-24,deep),(32,-25,bronze),(31,-25.5,dark),(27,-27,heat),(25,-28,iron),(21,-28.5,dark),(17,-29,heat),(11,-29.6,glow),(5,-30,hot)]:
        disc(7,0,rad,z,-14,c)
    for j in range(20):
        a=2*pi*j/20
        def rad(k,l,h):
            return (7+k*cos(a)-l*sin(a),k*sin(a)+l*cos(a),h)
        loft([[rad(k,-w,b),rad(k,w,b),rad(k,w,t),rad(k,-w,t)] for k,w,b,t in [(17,1.4,-30,-23),(29,3,-32,-20),(41,3,-24,-12)]],iron if j%2 else armour)
    # Pendant blades; the spines face aft as they descend.
    def blade(x,y,z,h,w):
        b=z-h
        flank([(x-w,z),(x+w,z+3),(x+w*.66,z-.33*h),(x+.5*w,b),(x-.26*w,b+.24*h)],y-.34*w,y+.34*w,iron)
        flank([(x-w,z),(x+.12*w,z),(x+.31*w,b+.13*h),(x-.55*w,b+.49*h)],y-.42*w,y+.42*w,deep)
        box(x-w*.12,y,z-.32*h,w*.52,w*.9,1.08,glow)
        flank([(x+.2*w,z),(x+.74*w,z),(x+.53*w,b-3)],y-.12*w,y+.12*w,armour)
    for v in [(-84,-40,-7,16,4),(-67,-37,-7,26,7),(-60,-34,-8,19,3),(-22,-58,-10,20,6),(-76,32,-5,19,4),(62,-42,-16,35,8),(73,-41,-15,27,5),(82,-40,-16,16,3),(96,34,-13,25,6),(112,39,-15,19,4),(129,44,-14,12,3)]:
        blade(*v)
    for j in range(93):
        x=u(-74,119)
        y=r.choice([-1,1])*u(20,52)
        if abs(x-7)<33 and abs(y)<33: continue
        z=-18-5*(x>0)
        w,h,b=u(3,15),u(1,5),z-u(1.5,3.5)
        box(x,y,(b-4)/2,w,h,-4-b,r.choice([dark,deep,iron]))
    for x,y,z in [(-36,15,25),(-6,-5,36),(55,32,21),(91,-55,17),(-72,-40,19)]:
        for j in range(5):
            d=u(2,8)
            box(x+u(-8,8),y+u(-4,4),z+d*.5-1,u(.3,1.7),u(.41,1.4),d+2,deep)

