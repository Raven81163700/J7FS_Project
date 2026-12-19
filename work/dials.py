from paint import *
# Illustrated mechanical faces and legends. All artwork generated at 2x.
fontbase=Path('C:/Windows/Fonts')
@lru_cache(None)
def font(sz,ch=False):return ImageFont.truetype(str(fontbase/('simhei.ttf' if ch else 'ARIALNB.TTF')),sz)
def instruments():
 n=640;out=Image.new('RGB',(5*n,4*n),(20,24,24))
 white=(224,227,200);ivory=(208,204,165);amber=(216,157,69);red=(205,63,43);dull=(128,149,140);green=(145,203,160)
 names=['空速','姿态','高度','转速','时钟','升降','航向','温度','油量','电压','液压','气压','过载','罗盘','速度','燃油','氧气','米','倾斜','压力']
 for i,lab in enumerate(names):
  im=Image.new('RGB',(n,n),(22,27,29));d=ImageDraw.Draw(im)
  def disk(cx,cy,r,c,edge=None,w=1):d.ellipse((cx-r,cy-r,cx+r,cy+r),c,outline=edge,width=w)
  def text(x,y,txt,sz,co=white,ch=False):d.text((x,y),txt,font=font(sz,ch),fill=co,anchor='mm')
  def line(a,b,c=white,w=4):d.line([a,b],fill=c,width=w)
  def coord(a,r):return (320+sin(a)*r,320-cos(a)*r)
  def tick(a,r,h,m=white,w=4):line(coord(a,r),coord(a,r+h),m,w)
  disk(320,320,313,(14,19,21));disk(320,320,289,(27,33,34),(115,130,126),3)
  if i==1:
   disk(320,320,249,(56,107,132))
   d.pieslice((71,71,569,569),0,180,(76,61,49))
   line((71,320),(569,320),white,7)
   for j in range(-5,6):
    if j==0:continue
    z=320+34*j;size=84 if j%2==0 else 42
    line((320-size,z),(320+size,z),white,6)
    if j%2==0:text(202,z,str(abs(j*5)),27);text(438,z,str(abs(j*5)),27)
   for j in range(-8,9):tick(j*pi/18,229,43 if j%3==0 else 24,white,6)
   d.line([(87,325),(190,325),(204,352),(253,352)],fill=amber,width=14)
   d.line([(553,325),(450,325),(436,352),(387,352)],fill=amber,width=14)
   d.polygon([(307,90),(333,90),(320,126)],fill=amber)
   disk(320,320,13,amber)
  elif i==18:
   disk(320,320,262,(12,22,24))
   for t in range(25):tick(pi*t/24-pi*.5,208,26 if t%3 else 46,amber,7)
   for j in range(-2,3):line((320+88*j,161),(320+88*j,249),amber,7)
   line((103,319),(537,319),amber,6)
   line((222,372),(222,461),amber,8);line((418,372),(418,461),amber,8)
  else:
   compass=i in (6,13);clock=i==4
   nn=12 if compass or clock else [12,10,10,11,12,8,8,10,6,6,15,15,10,10,7,8,9,10,8,8][i]
   def angle(t):return pi*2*t if compass or clock else pi*(-.821+1.64*t)
   if i in (3,7,9,10,11,12,15,16,19):
    for t1,t2,c in [(.03,.13,amber),(.64,.806,green),(.88,.971,red)]:
     d.arc((44,44,596,596),math.degrees(angle(t1))-90,math.degrees(angle(t2))-90,fill=c,width=13)
   for j in range(nn*5+1):
    a=angle(j/(5*nn))
    if j%5==0:
     tick(a,225,49,white,8)
     t=j//5
     if clock:title=str(t if t else 12)
     elif compass:title=('北','3','6','东','12','15','南','21','24','西','30','33')[t%12]
     else:title=str(t*[1,1,1,10,1,5,1,1,5,5,1,1,1,1,2,2,1,10,1,2][i])
     text(*coord(a,186),title,43,white,compass)
    else:tick(a,249,19,ivory,4)
   text(320,211,lab,34,ivory,True)
   if not compass and not clock:
    text(320,433,['km/h','', '×100','%','','m/s','','℃','×100','V','×10','×10','g','','×10','×10','×10','×100','','×10'][i],28,dull)
    if i in (0,2,8,15,17):
     d.rounded_rectangle((241,483,399,535),radius=5,fill=(10,13,14),outline=dull,width=2)
     text(320,511,['0 0 0 0','0 0 3 1','1 0 1 3'][i%3],33,white)
   if compass:
    d.polygon([(320,118),(291,349),(344,349)],fill=white);d.polygon([(320,501),(291,331),(344,331)],fill=red)
    line((207,320),(433,320),amber,10)
   else:
    a=angle([.03,.0,.018,.047,.613,.50,.41,.089,.025,.153,.01,.03,.167,.431,.115,.648,.38,.04,.13,.16][i])
    if clock or i in (2,8,12,15):
     d.line([coord(a+.867,158),coord(a+.867,-41)],fill=amber,width=17)
    d.line([coord(a,252),coord(a,-62)],fill=(14,16,17),width=24)
    d.line([coord(a,249),coord(a,-62)],fill=ivory,width=10)
    d.line([coord(a,218),coord(a,86)],fill=white,width=18)
   disk(320,320,29,(74,78,71),(11,13,13),7);disk(320,320,13,(158,153,122))
  out.paste(im,((i%5)*n,(i//5)*n))
 out.resize((2000,1600),Image.Resampling.LANCZOS).save(DIR/'J7FS_Instruments.png')
def service():
 W=720;H=212;im=Image.new('RGB',(4*W,14*H),(224,224,217));d=ImageDraw.Draw(im)
 # Labels are legible only in close-up. Neutral, conventional maintenance legends.
 labs=['注意  进气口','注意  高温','禁止踩踏','起  吊','加  油','静压孔','此处顶起','开  锁','注意  弹射座椅','座舱盖','蓄电池','液压油','氧  气','检  查','接  地','冷  气','无线电','高度表','电  源','航  行','照  明','起落架','主  伞','紧  急','燃油量','调  节','告  警','通  话','电台  一','电台  二','座舱  通风','安全销']
 labs+=['发电机','低油压','起落架','超  温','液压低','燃油少','滑油压','座舱盖','氧  气','减速板','副油箱','蓄电池','着陆灯','电  瓶','总  电','备  用']
 for i,lab in enumerate(labs):
  x=i%4*W;y=i//4*H
  co=(45,47,46);bg=(225,226,222)
  if i in [0,1,2,8]:co=(148,44,37)
  if i>=16:co=(212,215,195);bg=(39,47,48)
  if 32<=i<44:
   bg=[(125,42,31),(128,98,46),(74,87,63),(107,40,35)][(i-32)%4];co=(239,223,195)
  if i in [23,26,31]:co=(244,212,166);bg=(133,43,35)
  d.rectangle((x,y,x+W,y+H),fill=bg)
  if i in [0,1,2,8] or i>=16:d.rounded_rectangle((x+18,y+18,x+W-18,y+H-18),radius=10,outline=co,width=5)
  sz=min(133 if 32<=i<44 else 109,round((W-90)/len(lab)))
  d.text((x+W//2,y+H//2),lab,fill=co,font=font(sz,True),anchor='mm')
 for i,ch in enumerate('00000000'):
  x=i%4*W;y=(12+i//4)*H
  d.rectangle((x,y,x+W,y+H),fill=(21,24,26))
  tile=Image.new('RGB',(116,H),(21,24,26))
  ImageDraw.Draw(tile).text((58,H//2),ch,fill=(230,223,195),font=font(182),anchor='mm')
  im.paste(tile.resize((W,H),Image.Resampling.LANCZOS),(x,y))
 im.resize((2048,2100),Image.Resampling.LANCZOS).save(DIR/'J7FS_Service.png')
if __name__=='__main__':instruments();service()
