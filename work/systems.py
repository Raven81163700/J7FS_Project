from toolkit import *
import dashboard as dash
from landing import conduit
from fittings import normal,B,rivet
from hood import bow,outward,head
def panel():
 q=Mesh();p=dash.panel;ax=dash.normal;u=dash.up;anns=Mesh()
 # Close the edges of the combing with scalloped side cheeks and the two return rails.
 for s in SIDES:
  for z in [1.836,1.954,2.052,2.112]:
   q.bolt(p(.331*s,z,.001),ax,.0041,'Machined',True)
  for y,z in [(.168,2.15),(.139,2.226),(.235,2.185)]:
   q.bolt(p(y*s,z,.0005),ax,.0036,'Machined',True)
  q.rod(p(s*.323,1.822,.001),p(s*.326,2.084,.0014),.0036,'Steel',10)
  if s>0:q.rod(p(s*.152,2.227,.001),p(s*.19,2.225,.0014),.0036,'Graphite',10)
  for i in range(4):
   c=V((2.571,.091*s,2.234+.034*i))
   q.ring(c+ex*.015,ex,.00965,.0008,'Titanium',20,5)
   for a in seq(0,2*pi,16)[:-1]:
    v=V((0,sin(a),cos(a)))*.01
    q.rod(c+v+ex*.0085,c+v+.02*ex,.00067,'Steel',5)
   q.box(c+.021*ex+ez*.004,(.00057,.0018,.0064),'Panel')
   q.bolt((2.548,s*.103,2.212+i*.047),ex,.0037,'Titanium')
  # Retainer strap and screws along the projector body.
  q.rod((2.399,.082*s,2.396),(2.534,.082*s,2.396),.004,'Steel',9)
  q.rod((2.419,.099*s,2.374),(2.539,.099*s,2.374),.006,'Bakelite',10)
  q.rod((2.447,.117*s,2.554),(2.427,.116*s,2.584),.005,'Steel',8)
  # A compression fitting at the end of the projector supply lead.
  conduit(q,[(2.407,.089*s,2.379),(2.375,.109*s,2.361),(2.334,.118*s,2.351),(2.338,.148*s,2.337),(2.353,.166*s,2.323)],.0047,'Hose','Steel')
  n=V((.022,.57*s,.824)).normalized()
  v=V((2.353,.166*s,2.323))
  q.rod(v-n*.024,v+n*.002,.010,'Bakelite',16)
  q.rod(v-n*.004,v+n*.002,.0075,'Titanium',12)
  # Directional air vents at the instrument-panel shoulders
  c=V((2.522,s*.274,2.224));d=V((.942,-.20*s,-.225)).normalized()
  q.lathe(c,d,[(-.023,.014),(-.008,.017),(.004,.015),(.009,.014),(.011,.011),(.003,.009),(-.008,.010)],'Steel',24,False,True)
  q.rod(c-.004*d,c,.012,'Graphite',16)
  for j in [-.006,0,.006]:
   q.rod(c+ey*j+ex*.005-ez*.008,c+ey*j+ex*.005+ez*.007,.00085,'Cool grey',6)
 # Small steel tabs, toggle levers and trim in the spaces around the main instruments.
 for z in [1.819,2.145]:
  for y in [-.315,-.069,-.002,.007,.15,.317]:
   if z>2 and abs(y)>.305:continue
   q.bolt(p(y,z,.001),ax,.003,'Titanium')
 for j in range(4):
  c=p(.047+.027*j,2.119,.009)
  q.rod(c-ax*.01,c,.009,'Steel',14)
  q.rod(c,c+ax*.006,.007,'Bakelite',12)
  q.rod(c+ax*.003,c+ax*.019+u*.007,.0023,'Titanium',9)
  q.rod(c+ax*.017+u*.006,c+ax*.022+u*.008,.0033,'Ivory' if j!=2 else 'Indicator',8)
  q.box(c+u*.012-ax*.007,(.001,.010,.002),'Wiring',(0,dash.TY,0))
 for j in range(3):
  c=p(.023+.025*j,1.88,.004)
  q.rod(c-ax*.004,c+ax*.005,.0115,'Panel',18)
  q.rod(c+ax*.004,c+.014*ax,.0087,'Bakelite' if j!=2 else 'Red oxide',14)
  q.beam(c+.014*ax-.004*u,c+.014*ax+.006*u,.002,.002,'Ivory',ey)
 q.box(p(.102,2.084,.004),(.006,.105,.019),'Panel',(0,dash.TY,0))
 for j in range(2):dash.label(anns,p(.075+.053*j,2.084,.0076),ey,u,.049,.012,44+j)
 # Thin brow rail across the warning cluster and recessed lamp retaining rings
 for j in range(4):
  for k in range(3):
   spot=p(.175+.037*j,2.095+.0198*k,.0225)
   for i in [-1,1]:q.box(spot+ey*(.0159*i)+ax*.002,(.005,.0015,.017),'Machined',(0,dash.TY,0))
 for j in range(7):q.ring(p(.022+j*.018,1.837,.017),ax,.0067,.00085,'Machined',16,5)
 q.finish('25 | Recessed toggles and sight trim','Cockpit').location.z-=.018
 anns.finish('26 | Switch legends','Cockpit').location.z-=.018
def canopy():
 # The fixed part of the front arch carries small hardware and a seal.
 q=Mesh()
 for s in SIDES:
  points=[]
  for a in seq(.289,.994,33):
   v=a*s
   points.append(V(hood(bow(v)+.038,v))-outward(v)*.035)
  q.tube(points,.0043,'Wiring',8)
  for i in [1,5,13,18,23,29]:
   p=points[i];d=outward((.289+.705*i/32)*s)
   q.ring(p,points[i+1]-points[i-1],.0061,.0014,'Steel',12,5)
   q.rod(p+d*.002,p+d*.012,.0033,'Titanium',8)
  # Hinge and release catches
  for x in [2.67,2.98,3.23,3.483]:
   p=V(rail(x,s))-ey*s*.031-ez*.042
   q.box(p,(.041,.022,.033),'Tub')
   q.rod(p-ey*.016,p+ey*.016,.009,'Steel',14)
   q.bolt(p-ey*.016*s,-ey*s,.0052,'Machined')
  for x in [2.546,3.297]:
   p=V(rail(x,s))-ey*.058*s-ez*.098
   q.rod(p-ex*.021,p+ex*.021,.012,'Titanium',18)
   q.rod(p-ex*.013,p+ex*.012,.013,'Bakelite',12)
   q.rod(p,p+ey*s*.058,.007,'Cool grey',10)
  # braided shield along the rear bulkhead
  for j in range(3):
   conduit(q,[(3.742,.268*s,2.07+j*.017),(3.647,.276*s,2.104+j*.012),(3.648,.263*s,2.326+j*.011),(3.661,.207*s,2.462+j*.017),(3.593,.17*s,2.511+j*.017)],.0048,['Hose','Wiring','Hose'][j])
 q.finish('01E | Interior catches and braided loom','Canopy')
def seat():
 q=Mesh()
 # Exposed attachment eyes on the padded head rest and guide shoes.
 for s in SIDES:
  q.rod((3.51,s*.129,2.654),(3.457,s*.129,2.637),.013,'Cool grey',16)
  for yi in range(3):
   y=s*(.029+.046*yi)
   q.bolt((3.534,y,2.664),ez,.0048,'Machined',True)
  for z in [2.088,2.172,2.239,2.306]:
   q.bolt((3.422,s*.209,z),ey*s,.006,'Aluminum')
  for i in range(6):
   a=V((3.474,s*.158,2.455+.015*i))
   q.rod(a-ex*.012,a+.017*ex,.00184,'Steel',6)
  clip=V((3.323,s*.102,2.394))
  q.rod(clip-.04*ey,clip+.04*ey,.005,'Steel',12)
  for y0 in [-.033,.033]:q.rod(clip+ey*y0,clip+ey*y0+ez*.029+ex*.017,.0032,'Machined',9)
  # locking bushings
  q.rod((3.299,.203*s,1.826),(3.299,.223*s,1.826),.023,'Bakelite',14)
  q.bolt((3.299,.218*s,1.826),ey*s,.013,'Titanium')
  q.rod((3.159,.198*s,1.742),(3.263,.198*s,1.747),.009,'Panel',10)
 q.finish('27 | Seat restraint fittings','Cockpit')
def build():
 panel();canopy();seat()
