"""Additional non-destructive J7FS rig. Distances in metres, 24 fps, frame 1 is t=0."""
import math, bpy
from math import sin,cos,pi,radians,exp
from mathutils import Vector, Matrix, Euler
V=Vector

def _empty(name, parent, collection, point):
    o=bpy.data.objects.new(name,None)
    collection.objects.link(o)
    o.empty_display_type='PLAIN_AXES'
    o.empty_display_size=.15
    o.parent=parent
    o.location=point
    return o

def _keys(o,channel,values,index=-1,linear=False):
    for t,v in values:
        if index<0: setattr(o,channel,v)
        else: getattr(o,channel)[index]=v
        o.keyframe_insert(data_path=channel,index=index,frame=1+24*t)
    action=o.animation_data.action
    action.name='J7FS | '+o.name
    for f in action.fcurves:
        if f.data_path==channel and (index<0 or f.array_index==index):
            for k in f.keyframe_points:
                if linear: k.interpolation='LINEAR'
                else:
                    k.interpolation='BEZIER'
                    k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    if index<0: setattr(o,channel,values[0][1])
    else: getattr(o,channel)[index]=values[0][1]

def _turn(o,index,times):
    base=o.rotation_euler[index]
    _keys(o,'rotation_euler',[(t,base+radians(a)) for t,a in times],index)

def _gear(coll):
    gear=bpy.data.objects['Landing_Gear']
    parts=list(gear.children)
    def piece(code,side=''):
        return next(m for m in parts if m.name.startswith(str(code)+' | ') and side in m.name)
    def cluster(name,point,codes,side=''):
        ctrl=_empty(name+side,gear,coll,point)
        for k in codes:
            m=piece(k,side)
            m.parent=ctrl
            m.location-=V(point)
        return ctrl
    def roll(wheel,r,t):
        # tyre deceleration as the weight leaves the aircraft
        v=12.6*(t-15)
        curve=[(15,0)]
        for i in range(1,230):
            u=15+i/24
            distance=6.3*(min(u,t)-15)**2+v*.61*(1-exp(-max(u-t,0)/.61))
            curve.append((u,-distance/r))
        _keys(wheel,'rotation_euler',curve,1,True)
    roll(piece(10),.244,20.52)
    nose=cluster('Nose strut • swing',(1.901,0,1.38),[10,11,12,13])
    _turn(nose,1,[(22.65,0),(22.95,8),(24.05,77),(24.48,95),(24.58,94.5)])
    for s,side in [(-1,'.L'),(1,'.R')]:
        roll(piece(20,side),.333,21.9)
        d=cluster('Nose petal',(1.18,s*.224,1.074),[14,15],side)
        _turn(d,0,[(22.7,0),(23.02,7*s),(24.03,7*s),(24.66,-97*s),(24.97,-128*s)])
        m=cluster('Main undercarriage • fold',(6.91,s*1.54,1.548),[20,21,22,23,24,25],side)
        _keys(m,'rotation_euler',[(t,tuple(map(radians,(-s*rx,0,-s*rz)))) for t,rx,rz in [
            (22.76,0,0),(23.15,10,5),(24.04,54,23),(24.86,87,29.8),(25.03,88.6,30)]])
        _keys(m,'location',[(22.76,(6.91,s*1.54,1.548)),(23.55,(6.91,s*1.54,1.548)),(25.03,(6.65,s*1.439,1.548))])
        # The axle swivels relative to the oleo so the tyre stows on edge.
        tyre=piece(20,side)
        swivel=_empty('Axle swivel'+side,m,coll,tyre.location.copy())
        swivel.rotation_mode='ZYX'
        tyre.parent=swivel
        tyre.location=(0,0,0)
        _keys(swivel,'rotation_euler',[(t,tuple(map(radians,(s*rx,0,s*rz)))) for t,rx,rz in [
            (22.76,0,0),(23.15,3,0),(24.04,35,10),(24.86,87,29.8),(25.03,88.6,30)]])
        sh=_empty('Trailing shield • stow'+side,m,coll,(0,0,0))
        for k in (24,25): piece(k,side).parent=sh
        _turn(sh,2,[(22.91,0),(23.65,21*s),(24.6,41*s),(25.02,42*s)])
        # The single original torque link mesh includes both scissors and the ram.
        # Local telescoping axis holds the ram against its bay as the trunnion folds.
        ram=_empty('Main drag link • collapse'+side,m,coll,(.04,-s*.013,-.61))
        sc=piece(22,side)
        sc.parent=ram
        sc.location-=ram.location
        _keys(ram,'scale',[(22.76,1),(23.34,.55),(24.11,.19),(24.94,.105)],1)
        door=cluster('Inboard fairing',(5.95,s*1.008,1.439),[26,27],side)
        _turn(door,0,[(22.62,0),(22.9,s*5.5),(24.3,s*5.5),(25.37,-s*50),(25.8,-s*66)])
        _keys(door,'location',[(24.3,(5.95,s*1.008,1.439)),(25.78,(5.95,s*.945,1.59))])
        hinge=_empty('Door actuator'+side,door,coll,(0,-s*.025,0))
        f=piece(27,side)
        f.parent=hinge
        f.location-=hinge.location
        _keys(hinge,'scale',[(24.32,1),(25.72,.25)],1)
        _turn(bpy.data.objects['Landing flap'+side],1,[(0,0),(8.1,0),(12.3,8.6),(23.3,8.6),(26.5,2.5),(27.85,0)])
        _turn(bpy.data.objects['Aileron'+side],1,[(t,s*x) for t,x in [(0,0),(9.4,0),(9.88,4.7),(10.5,-3.4),(11.16,0),
             (21.4,0),(21.89,2.9),(22.53,-1.7),(23.4,.4),(25.37,0),(26.5,3.8),(27.72,0),(28.3,-1.2),
             (29.85,2.9),(30.6,-3.4),(32.8,.4),(34.6,-2.8),(35.5,.5),(37.99,0),(39.53,3.6),(41,0),(42.6,-1.6),
             (43.46,2.2),(44.3,-1.9),(45.4,.4),(46.7,-1.6),(48.1,0)]])
        _turn(bpy.data.objects['Stabilator'+side],1,[(0,0),(9.55,0),(10.3,-2.8),(11.6,.3),(19.9,.3),(20.7,-6.2),(21.93,-2.25),
             (22.8,-4.25),(24.1,-1.42),(25.5,-1.67),(27.6,-.7),(29.57,-2.33),(31.7,-.7),(35.9,-1.4),(38,-.4),
             (39.8,-3.66),(42.31,-1.45),(44.31,-3.1),(45.5,-.74),(46.6,-3.2),(47.84,-1.05)])

def _palette():
    pal={}
    for key,desc,c,metal,rough in [
        ('olive','Enamel • dark olive',(83,94,67),.36,.39),
        ('olive2','Enamel • dry sage',(112,122,95),.35,.36),
        ('coal','Black oxide',(33,37,37),.58,.44),
        ('steel','Gunmetal',(102,111,116),.76,.33),
        ('silver','Nickel',(184,180,163),.81,.27),
        ('hot','Heat tint',(105,77,55),.71,.42),
        ('ochre','Warning bands',(238,165,56),.24,.37),
        ('stencil','Stencil',(224,219,183),.14,.54),
        ('void','Graphite throat',(13,15,14),.17,.64),
        ('green','Flight suit',(75,90,77),.02,.75),
        ('harness','Harness',(120,111,87),.02,.7),
        ('shell','Bone helmet',(213,209,196),.17,.29),
        ('red','Helmet trim',(160,42,28),.23,.34),
        ('visor','Smoke visor',(21,36,42),.46,.09),
        ('rubber','Mask',(42,52,46),.03,.61),
        ('glove','Glove',(53,41,34),.04,.73)]:
        m=bpy.data.materials.new('139 | '+desc)
        m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF')
        col=tuple((v/255)**2.2 for v in c)+(1.0,)
        bs.inputs['Base Color'].default_value=col
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        m.diffuse_color=col
        m.roughness=rough
        m.metallic=metal
        pal[key]=m
    return pal

class _Batch:
    """Local-space mesh components, one object per material."""
    def __init__(self,origin):
        self.origin=V(origin)
        self.groups={}
    def add(self,key,v,f,smooth=False):
        verts,faces,shade=self.groups.setdefault(key,([],[],[]))
        offset=len(verts)
        verts.extend([V(x)-self.origin for x in v])
        faces.extend([tuple(i+offset for i in tri) for tri in f])
        if isinstance(smooth,list): shade.extend(smooth)
        else: shade.extend([smooth]*len(f))
    def profile(self,key,p,d,lathe,n=40):
        a=V(d).normalized()
        b=a.orthogonal().normalized()
        c=a.cross(b).normalized()
        ring=[cos(2*pi*i/n)*b+sin(2*pi*i/n)*c for i in range(n)]
        verts=[V(p)+a*u+vec*r for u,r in lathe for vec in ring]
        faces=[];smooth=[]
        for j in range(len(lathe)-1):
            axial=abs(lathe[j+1][0]-lathe[j][0])>.0001
            for i in range(n):
                k=j*n+i;l=j*n+(i+1)%n
                faces.append((k,l,l+n,k+n));smooth.append(axial and n>=12)
        self.add(key,verts,faces,smooth)
    def rod(self,key,a,b,r,n=16,end=None):
        v=V(b)-V(a);e=end if end is not None else r
        self.profile(key,a,v,[(0,.0001),(0,r),(v.length,e),(v.length,.0001)],n)
    def box(self,key,p,dim,orient=None):
        mat=orient if orient is not None else Matrix.Identity(3)
        self.add(key,[V(p)+mat@V((dim[0]*x*.5,dim[1]*y*.5,dim[2]*z*.5)) for z in (-1,1) for y in(-1,1) for x in (-1,1)],
            [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
    def ball(self,key,p,size,n=20,m=12,orient=None):
        mat=orient if orient is not None else Matrix.Identity(3)
        verts=[]; faces=[]
        for j in range(m+1):
            phi=pi*(j/m-.5)*.9999
            for i in range(n):
                t=2*pi*i/n
                verts.append(V(p)+mat@V((size[0]*cos(phi)*cos(t),size[1]*cos(phi)*sin(t),size[2]*sin(phi))))
                if j<m:
                    k=j*n+i;l=j*n+(i+1)%n
                    faces.append((k,l,l+n,k+n))
        self.add(key,verts,faces,True)
    def finish(self,collection,parent,palette,label):
        for k,(v,f,shade) in self.groups.items():
            mesh=bpy.data.meshes.new(label+' • '+k)
            mesh.from_pydata(v,[],f)
            mesh.materials.append(palette[k])
            mesh.polygons.foreach_set('use_smooth',shade)
            mesh.update()
            o=bpy.data.objects.new(mesh.name,mesh)
            collection.objects.link(o)
            o.parent=parent

def _drop(center,s,jettison):
    """Integrate in the world, bake back into the root's animated local space."""
    from flight import aircraft
    def pose(t): return Matrix(aircraft(t).tolist())
    initial=pose(jettison)
    p=initial@center
    basis=initial.to_3x3()
    vel=(pose(jettison+.02)@center-pose(jettison-.02)@center)*25
    vel+=basis@V((.61,s*(1.13 if s>0 else 1.06),-1.96))
    drag=.00049 if s<0 else .00054
    dt=1./96
    track=[]; angles=[]
    prev=Euler((0,0,0))
    impact=None
    for i in range(math.ceil((48-jettison)*24)+1):
        t=i/24.; stamp=t+jettison
        if i:
            for j in range(4):
                if impact is None:
                    vel+=dt*(V((0,0,-9.81))-drag*vel.length*vel)
                    p+=vel*dt
                else:
                    vel*=exp(-3.8*dt)
                    p+=vel*dt
        if impact is None:
            u=t/(1+.22*t)
            free=Euler((s*(.51*t+1.07*u*t),(-1.05 if s<0 else -1.13)*t*(.34+.87*u),s*(.16*t+.2*u*t)))
            world=basis@free.to_matrix()
            clearance=.235+abs(world[2][0])*1.10
            if p.z<=clearance:
                impact=t
                vel.z=0
                vel*=.43
                landed=world.to_euler()
                p.z=clearance
        else:
            u=min(1.,(t-impact)*2.5)
            w=landed.copy()
            w.y*=1-u*u*(3-2*u)
            w.x+=s*.88*u
            world=w.to_matrix()
            p.z=.235+abs(world[2][0])*1.10
        local=pose(stamp).inverted()
        if i:
            prev=(local.to_3x3()@world).to_euler('XYZ',prev)
        track.append((stamp,local@p if i else center.copy()))
        angles.append((stamp,tuple(prev)))
    return track,angles

def _bottle(s,root,collection,palette):
    side='.L' if s<0 else '.R'
    center=V((9.445,s*.842,1.1592))
    shell=_empty('RATO • release'+side,root,collection,center)
    b=_Batch(center)
    axis=V((1,0,0)); pos=V((0,s*.842,1.1592))
    def ax(k,prof,n=44):
        b.profile(k,pos,axis,prof,n)
    def band(k,x,w,r,t=.005):
        ax(k,[(x-w,.213),(x-w,r-t),(x-w+t,r),(x+w-t,r),(x+w,r-t),(x+w,.213)])
    ax('olive',[(8.492,.0001),(8.496,.048),(8.516,.091),(8.541,.125),(8.582,.164),
            (8.632,.194),(8.708,.215),(8.782,.221),(10.014,.221),(10.079,.211),
            (10.134,.182),(10.17,.148),(10.18,.124),(10.18,.0001)])
    ax('steel',[(8.484,.0001),(8.484,.027),(8.49,.038),(8.502,.038)])
    ax('olive2',[(8.611,.185),(8.655,.205),(8.707,.219),(8.744,.222),(8.768,.222)])
    band('ochre',8.814,.034,.222,.001)
    band('stencil',8.872,.006,.223,.001)
    band('ochre',9.982,.018,.223,.001)
    band('ochre',10.029,.009,.222,.001)
    for x in (8.971,9.836):
        band('coal',x,.069,.228)
        band('steel',x,.055,.234)
        for delta in (-.047,.047):
            band('silver',x+delta,.006,.238,.002)
        b.box('steel',(x,s*1.074,1.158),(.144,.022,.067))
        for dx in (-.044,.044):
            b.rod('silver',(x+dx,s*1.081,1.158),(x+dx,s*1.094,1.158),.014,6)
        for i in range(11):
            t=2*pi*(i+.5)/11
            a=V((0,s*cos(t),sin(t)))
            b.rod('silver',pos+axis*x+.229*a,pos+axis*x+.24*a,.01,6)
    b.rod('steel',(8.941,s*.991,1.324),(9.883,s*.991,1.324),.014)
    for x in (9.037,9.266,9.535,9.796):
        b.rod('silver',(x-.009,s*.991,1.324),(x+.009,s*.991,1.324),.017)
    # Curved stencil paint conforms to the shell, with tiny instruction register lines.
    def patch(k,xa,xb,a1,a2,r=.2222):
        p=lambda x,t:pos+V((x,s*r*cos(t),r*sin(t)))
        verts=[p(xa,a1),p(xa,a2),p(xb,a2),p(xb,a1)]
        b.add(k,verts,[(0,1,2,3) if s==1 else (3,2,1,0)])
    alpha=['111 111 111','100 001 101','111 011 111','101 001 001','111 111 001']
    for i,row in enumerate(alpha):
        for j,v in enumerate(row):
            if v=='1':
                x=9.168+.019*(j if s<0 else 10-j)
                patch('stencil',x,x+.017,.143-.087*i,.22-.087*i)
    for i in range(7):
        patch('stencil',9.46,9.46+.156-(i%3)*.021,.174-i*.052,.192-i*.052)
    for x in (9.108,9.68):
        for t in (-.345,.335):
            patch('ochre',x,x+.043,t,t+.075)
    # The internal bell is an open, flared two-sided lathe with a recessed throat.
    d=V((1,s*.145,-.198)).normalized()
    mouth=V((10.56,s*.90,1.08))
    def nozzle(k,prof):
        b.profile(k,mouth,d,prof,44)
    nozzle('steel',[(-.452,.155),(-.399,.167),(-.36,.166),(-.331,.138),(-.286,.113),(-.264,.114)])
    nozzle('silver',[(-.395,.166),(-.392,.172),(-.363,.172),(-.358,.165)])
    nozzle('coal',[(-.301,.117),(-.285,.123),(-.242,.122),(-.226,.106),(-.211,.102)])
    nozzle('hot',[(-.245,.107),(-.218,.105),(-.162,.114),(-.131,.124),(-.017,.168),(0,.17)])
    nozzle('silver',[(-.022,.161),(-.022,.171),(-.018,.174),(-.001,.174),(.001,.17),(.001,.165)])
    nozzle('void',[(0,.166),(-.124,.115),(-.203,.098),(-.312,.085),(-.312,.0001)])
    for u,r in [(-.311,.132),(-.265,.123),(-.104,.136),(-.076,.147)]:
        nozzle('steel',[(u-.007,r-.005),(u-.006,r+.004),(u+.006,r+.005),(u+.008,r-.004)])
    b.finish(collection,shell,palette,'RATO'+side)
    # The fixed rail stays under the fuselage after the two bottles separate.
    bracket=_Batch((0,0,0))
    bracket.box('steel',(9.421,.54*s,1.26),(1.34,.086,.112))
    bracket.box('coal',(9.421,.575*s,1.301),(1.285,.062,.041))
    for x in (8.971,9.836):
        bracket.box('steel',(x,.594*s,1.212),(.21,.114,.147))
        bracket.box('silver',(x,.632*s,1.217),(.124,.066,.19))
        for a in (-1,1):
            bracket.rod('steel',(x+.045*a,.64*s,1.261),(x+.216*a,.428*s,1.361),.047,10)
            bracket.rod('silver',(x+.045*a,.64*s,1.263),(x+.216*a,.428*s,1.363),.027,10)
        for xx in (-.075,.075):
            bracket.rod('coal',(x+xx,s*.624,1.202),(x+xx,s*.658,1.202),.022,6)
    bracket.finish(collection,root,palette,'Ejector'+side)
    jettison=25.4+(.065 if s>0 else 0)
    track,angles=_drop(center,s,jettison)
    _keys(shell,'location',track,linear=True)
    _keys(shell,'rotation_euler',angles,linear=True)
    return shell

def _bay_skirts(root,collection,pal):
    # The source aircraft's lower doors do not include the telescopic skins.
    # Each inner fairing carries a curved extension, the leg recess a sliding shutter.
    paint=dict(pal)
    paint['white']=pal['shell']
    for s,side in [(-1,'.L'),(1,'.R')]:
        pivot=V((6.0,s*1.136,1.45))
        door=_empty('Bay | sliding lower skin'+side,root,collection,pivot)
        sheet=_Batch(pivot)
        path=[(.66*sin(radians(t)),1.614-.66*cos(radians(t))) for t in [17.6,18,24,30,36,42,48,54,60,66,72,75]]
        path.extend([(.691,1.444),(.813,1.444),(1.133,1.458)])
        for i,((y0,z0),(y1,z1)) in enumerate(zip(path,path[1:])):
            sheet.add('white',[(x,y*s,z) for x in (5.365,6.628) for y,z in ((y0,z0),(y1,z1))],
                      [(0,1,3,2) if s>0 else (2,3,1,0)],True)
        for x in (5.394,6.597):
            for y,z in path[2::2]:
                sheet.ball('steel',(x,s*y,z),(.004,.003,.003),8,4)
        sheet.finish(collection,door,paint,'Bay | lower skin'+side)
        _turn(door,0,[(22.62,s*58.5),(23,s*64),(24.36,s*64),(25.51,s*8),(25.89,0)])
        _keys(door,'location',[(24.35,(6,s*.969,1.626)),(25.66,pivot)])
        shutter=_empty('Bay | shutter'+side,root,collection,(6.939,1.166*s,1.465))
        b=_Batch((0,0,0))
        b.box('white',(0,0,0),(.639,1.096,.017))
        for dx in (-.295,.295):
            for j in range(12): b.rod('steel',(dx,(j-5.5)*.091,-.008),(dx,(j-5.5)*.091,-.009),.004,6)
        b.finish(collection,shutter,paint,'Bay | leg shutter'+side)
        _keys(shutter,'location',[(24.74,(6.193,1.166*s,1.565)),(25.53,(6.939,1.166*s,1.544)),(25.89,(6.939,1.166*s,1.464))])

def _pilot(root,collection,palette):
    suit=_Batch((0,0,0))
    suit.ball('green',(3.046,0,2.127),(.139,.196,.286),26)
    suit.ball('rubber',(3.028,0,2.365),(.123,.135,.096))
    for s in (-1,1):
        suit.rod('green',(3.049,.093*s,1.902),(2.604,.127*s,1.992),.102,18,.088)
        suit.rod('green',(2.604,.127*s,1.992),(2.228,.14*s,1.59),.088,18,.066)
        suit.ball('green',(3.021,.178*s,2.277),(.092,.078,.1))
        elbow=V((3.031,.203*s,2.052))
        hand=V((2.732,-.023,2.021)) if s<0 else V((2.786,.278,1.994))
        suit.rod('green',(3.023,.182*s,2.283),elbow,.078,18,.064)
        suit.ball('green',elbow,(.068,.065,.069))
        suit.rod('green',elbow,hand,.062,18,.038)
        suit.ball('glove',hand,(.053,.05,.058))
        suit.rod('harness',(3.069,.116*s,2.377),(2.941,.099*s,2.365),.031)
        suit.rod('harness',(2.947,.099*s,2.369),(2.893,.055*s,2.149),.032)
        suit.box('steel',(2.917,.078*s,2.279),(.057,.069,.044))
        suit.box('silver',(2.887,.078*s,2.279),(.013,.06,.016))
    suit.finish(collection,root,palette,'Pilot | suit')
    origin=V((3.028,0,2.386))
    head=_empty('Pilot | sight line',root,collection,origin)
    b=_Batch(origin)
    b.ball('rubber',(3.037,0,2.456),(.108,.098,.118))
    b.ball('shell',(3.038,0,2.551),(.149,.135,.165),40,24)
    b.ball('coal',(2.938,0,2.551),(.106,.133,.091),36,18)
    b.ball('visor',(2.925,0,2.553),(.101,.131,.083),36,18)
    b.ball('rubber',(2.896,0,2.468),(.092,.084,.079),28,16)
    b.rod('rubber',(2.863,0,2.451),(2.825,0,2.422),.041,22,.036)
    b.rod('silver',(2.837,0,2.433),(2.828,0,2.425),.039,22)
    for s in (-1,1):
        b.ball('shell',(3.031,.119*s,2.507),(.063,.033,.087))
        b.rod('steel',(3.002,.129*s,2.559),(3.002,.154*s,2.559),.022,20)
        b.rod('coal',(3.002,.153*s,2.559),(3.002,.159*s,2.559),.011,10)
        b.rod('coal',(2.909,.077*s,2.48),(3.025,.14*s,2.467),.011)
        b.rod('harness',(2.918,.078*s,2.474),(3.039,.139*s,2.454),.009)
        b.ball('red',(3.042,.117*s,2.612),(.058,.008,.017))
    b.finish(collection,head,palette,'Pilot | helmet')
    _turn(head,1,[(0,-2),(7,-2),(9.9,-6),(11.2,-15),(13.6,1.75),(15.2,4.3),(16.01,.6),(21.26,2.1),(26.5,0),(29.8,-2),(31,5),(34,0),(45,3),(48,0)])
    _turn(head,2,[(0,0),(7.35,0),(8.72,17),(10.14,1),(12.78,-6),(13.78,0),(24,0),(26.14,12),(28.65,-2),(29.95,-9),(31.23,2),(37,0),(42.1,6),(44.8,0)])
    # Separate flexible dark hose between mask socket and regulator.
    hose=_Batch((0,0,0))
    prev=None
    for i in range(41):
        u=i/40
        q=V((2.83-.125*sin(pi*u)+.14*u*u,.16*u,2.43-.29*u))
        if prev is not None:
            hose.rod('rubber' if i%2 else 'coal',prev,q,.022 if i%2 else .025,10)
        prev=q
    hose.finish(collection,root,palette,'Pilot | regulator')

def rig():
    root=bpy.data.objects['J7FS']
    def coll(name):
        c=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        return c
    p=_palette()
    gear=coll('139 | Retraction & undercarriage controls')
    _gear(gear)
    _bay_skirts(root,gear,p)
    launch=coll('139 | RATO • twin detachable packs')
    rockets=[_bottle(s,root,launch,p) for s in (-1,1)]
    _pilot(root,coll('139 | Flight crew'),p)
    bpy.context.scene.frame_set(1)
    return rockets
