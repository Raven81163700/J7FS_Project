from refs import *
a={u['url'] for p in old.glob('refs*/meta.json') for u in json.loads(p.read_text(encoding='utf-8-sig'))}
hsh={hashlib.md5(p.read_bytes()).hexdigest() for p in old.glob('refs*/r*') if p.is_file()}
imgs={}
for k,inds in [('f.jpg',[3,4,6,7,8,11,12,13,15,22,23,25,26,28,31,33,42,43,49,52,53,62]),('f2',[0,9,10,12,13]),('c',[0,2,5,6,9,12,14,18,21,22,23,28,32]),('b',[0,1,2,3,6,7,8,10,13,19,31,34]),('m',[0,2,3,4,5,10,15,21,26,32])]:
 data=json.loads((base/f'js_{k}.json').read_text(encoding='utf8'))['list']
 for j in inds:
  if j>=len(data):continue
  i=data[j];u=i['img']
  if u not in a:
   imgs[k.split('.')[0]+'_'+str(j)]=i;a.add(u)
def run(it):
 key,d=it
 path=base/(key+'.jpg')
 if path.is_file():return path
 for t in ('img','thumb'):
  try:
   url=d[t]
   if not re.match(r'^https?://[a-zA-Z0-9-]+\.[a-zA-Z0-9.-]+\.[a-zA-Z]+/',url):continue
   b=fetch(url); val=hashlib.md5(b).hexdigest()
   if val in hsh:return None
   im=Image.open(io.BytesIO(b)).convert('RGB')
   hsh.add(val); im.thumbnail((2200,2200)); im.save(path,'JPEG',quality=96)
   return path
  except Exception:continue
 return None
def sheet(li,name,n=4,w=300,h=186):
 out=Image.new('RGB',(w*n,((len(li)+n-1)//n)*h),(30,32,36));dr=ImageDraw.Draw(out)
 for j,f in enumerate(li):
  im=Image.open(f);sz=im.size; im.thumbnail((w-5,h-20));x,y=j%n*w,j//n*h;out.paste(im,(x,y));dr.text((x,y+h-18),f.stem+'  '+str(sz))
 out.save(base/name,quality=90)
if __name__=='__main__':
 with ThreadPoolExecutor(6) as pool: li=[p for p in pool.map(run,imgs.items()) if p]
 print(len(li));sheet(li,'new.jpg')
 with ThreadPoolExecutor(3) as pool: list(pool.map(search,{'bing2.html':bing('歼-7FS'),'bing3.html':bing('J-7FS'),'bing4.html':bing('歼7II 起落架'),'info.html':so('歼-7II 翼展 7.15 机身长 高 机长 三角翼')}.items()))
