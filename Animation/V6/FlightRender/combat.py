from flight import *
from battery import hits, sams, sampos, descent, draw_battle, missile_matrix, build_missile, build_launcher
from formation import escort, wingman, draw_formation
ships=[((-1260,1330,387),1.25,.58),((-920,2870,375),.61,-.13),((1360,1990,475),1.2,-.61),((-4380,1190,1295),1.51,.73),((-4200,2480,1272),1.64,.5),((-4882,3480,911),.76,.44)]
def vessel(i,t):
 (x,y,z),s,a=ships[i]
 return matrix(rot(.058*sin(i),.072*cos(i),a)*s,v(x-3*t,y+1.8*t,z+8*sin(.096*t+i)))
