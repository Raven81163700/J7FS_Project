"""C1 • detached silhouette study. No station geometry or functional parts."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import *

assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
from studio import setup,view
with bpy.data.libraries.load(str(D/'Original'/'J7FS.blend')) as (a,b):
 b.materials=['Fairing','Steel','Graphite','Titanium','Off white','Joint','Satin alloy','Red oxide','Depth']
S=bpy.context.scene;S.name='C1 | Detached pod study';S.unit_settings.system='METRIC'
c=coll('C1 | Exterior')
def contour(x):
 return .214-.095*(1-step(x,-1.38,-.93))-.162*step(x,.74,1.45)
def surface(x,a,d=0):
 r=contour(x)+d
 return V((x,r*sin(a),-r*cos(a)*.95))
m=M(True)
cuts=[-1.38,-1.369,-1.36,-1.296,-1.284,-1.26,-1.245,-.91,-.906,-.9,-.16,-.155,.51,.518,.75,.76,1.13,1.14,1.45]
xx=[]
for a,b in zip(cuts,cuts[1:]):xx.extend(seq(a,b,max(1,round((b-a)/.022)))[:-1])
xx.append(cuts[-1])
def ma(i,j):
 x=xx[i]
 if x< -1.296:return 'Titanium'
 if -1.284<=x< -1.26:return 'Red oxide'
 if -.91<=x<-.9 or -.16<=x<-.155 or .51<=x<.518 or .75<=x<.76 or 1.13<=x<1.14:return 'Steel'
 return 'Off white' if -.9<=x<.51 else 'Fairing'
aa=seq(0,tau,80)[:-1]
m.grid(xx,aa,surface,ma,closed=True)
m.grid([0,1,2,3],aa,lambda i,a:surface(-1.38,a,[0,-.003,-.009,-.010][i])+X*[0,-.003,.003,.078][i],lambda i,j:'Steel' if i<2 else 'Graphite',True,True)
m.lathe(-1.334*X,X,[(0,.116),(.02,.116)],'Depth',64,True)
m.lathe(1.44*X,X,[(0,.052),(.018,.049),(.024,.044)],'Titanium',48,True)
m.done('C1 | 01 Enamel shell',c)
m=M()
for i in [-1,1]:
 p=Y*(i*.051)-Z*.016
 prof=[(-1.424,.017),(-1.53,.019),(-1.54,.021),(-1.54,.025),(-1.537,.027),(-1.522,.028),(-1.518,.026),(-1.45,.026),(-1.445,.031),(-1.337,.031),(-1.329,.037)]
 m.lathe(p,X,prof,lambda j,k:'Depth' if j<2 else 'Titanium' if j in [3,4,5,7] else 'Steel',48)
 m.lathe(p-X*1.437,X,[(0,.021),(.006,.023)],'Depth',32,True)
m.done('C1 | 02 Twin recessed caps',c)
m=M(True)
for s in [-1,1]:
 for x in (-.94,-.86,-.195,.475,.548,.88):
  for a in seq(.25,2.87,10):m.screw(surface(x,a*s),surface(x,a*s)-x*X,.0045)
 for x,a,w,h in [(-.45,1.55,.6,.215),(.182,1.42,.39,.15),(.943,1.64,.204,.112)]:
  edge=rounded(x,a*.21,w,h,.021)
  pts=[surface(blend(j,j2,t),s*blend(k,k2,t)/.21,.0011) for (j,k),(j2,k2) in zip(edge,edge[1:]+edge[:1]) for t in seq(0,1,max(1,round(math.hypot(j-j2,k-k2)/.009)))[:-1]]
  m.line(pts,.0016,'Joint',7,True)
  for z in seq(x-w*.43,x+w*.43,4):
   for f in [-1,1]:
    p=surface(z,(a+h*f*1.96)*s);m.screw(p,p-X*z,.0046)
 for x in seq(-.726,-.57,7):
  m.grid(seq(0,.011,2),seq(1.31,1.78,10),lambda u,a:surface(x+.026*(a-1.31)+u,s*a,.00092),'Graphite',s<0)
 m.grid(seq(-.4,-.2,12),seq(1.72,1.75,3),lambda x,a:surface(x,s*a,.0012),'Red oxide',s<0)
m.done('C1 | 03 Service doors',c)
c.asset_mark();c.asset_data.description='C1 • unattached visual study'
setup();view((-3.45,-4.76,1.63),(-.21,0,0),69)
S.render.filepath='//../Renders/Pod.png';S.render.resolution_x=2400;S.render.resolution_y=1350;S.cycles.samples=32
S['Intent']='Detached silhouette study only'
for o in S.objects:
 if o.type!='MESH':o.hide_set(True)
save(D/'Modeling'/'C1_Study.blend')
