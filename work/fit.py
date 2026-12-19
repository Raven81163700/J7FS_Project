import numpy as np
from math import sin,cos,tan,atan2,pi
from PIL import Image,ImageDraw
# x aft positive; y + starboard, z upward, metre
def project(p,x,y,z):
 X,Y,P,S,K,D,U=p
 return 1000+(X-1000+P*(x-S*y))/(1+K*(S*x+y)), 662+ (Y-662+D*x+U*y-z*P*(1+S*S)**.5)/(1+K*(S*x+y))
def unproj(p,A,B,y=0):
 X,Y,P,S,K,D,U=p
 x=(A-X+(A-1000)*K*y+P*S*y)/(P-(A-1000)*K*S)
 z=(D*x+U*y+Y-B-(B-662)*K*(S*x+y))/(P*(1+S*S)**.5)
 return round(float(x),3),round(float(z),3)
p=[397,1008,123,.54,.037,-4,10]
# station data from simple drawing + scale by 7.15
pts=[(0,0,2.11,398,700,5),(0,-.395,1.735,396,748,28),(2.02,0,.25,647,953,9),(6.84,-1.36,.338,1287,930,6),(6.84,1.36,.338,1121,908,6),(4.04,-.59,1.59,900,775,14),(11.94,0,1.59,1673,791,10),(12.73,0,4.02,1731,577,9),(12,0,4.1,1633,562,20),(3.46,0,2.68,800,634,10),(9.0,-3.56,1.445,1682,803,19),(13.1,-1.815,1.54,1870,793,10)]
def fun(p):
 out=[]
 for x,y,z,a,b,w in pts:
  l,r=project(p,x,y,z)
  out.extend([(l-a)/w,(r-b)/w])
 return np.array(out)
def optimize(p):
 p=np.array(p,dtype=float)
 for i in range(30):
  r=fun(p)
  J=np.stack([(fun(p+t*.00001)-r)/.00001 for t in np.eye(len(p))],axis=1)
  dp=np.linalg.lstsq(J,r,rcond=None)[0]
  p=min([p-a*dp for a in [1,.5,.25,.1,.01,.001,0]],key=lambda t:np.linalg.norm(fun(t)))
 return p
p=optimize(p)
if __name__=='__main__':
 print('params',p)
 for x,y,z,a,b,w in pts:print((x,y,z),*np.round(project(p,x,y,z),1),a,b,unproj(p,a,b,y))
 print('reference stations')
 for label,a,b,y in [('needle',74,730,0),('cone',184,738,0),('base top',398,700,0),('side base',396,748,-.385),('lower radome',370,798,0),('lip',358,847,0),('waist',394,782,-.33),('top',586,677,0),('wind bow',701,636,0),('wind base',726,684,-.385),('roof',780,631,0),('aft frame',840,677,-.385),('aft top',853,639,0),('aerial',964,599,0),('spine',929,660,0),('spine aft',1312,686,0),('red edge',1385,717,-.42),('tail LE',1620,565,0),('TE',1731,578,0),('TE lower',1622,718,0),('chute end',1664,735,0),('ventral',1356,852,0),('ventral bottom',1420,894,0),('ventral tip',1570,867,0),('tailcone',1580,836,0),('139 start',690,733,-.563),('139 end',786,795,-.59),('aft duct',802,793,-.61),('gun',988,824,-.45),('bottom nose',641,847,0),('belly',1220,858,0),('gear overlap',1130,905,-.93),('LE',910,774,-.595),('LE tip',1388,793,-3.57),('TE tip',1670,805,-3.57),('tailplane tip',1850,793,-1.84)]:print(label,unproj(p,a,b,y))
