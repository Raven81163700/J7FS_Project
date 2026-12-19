from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import re,json,html,sys,hashlib,io
base=Path(__file__).parent/'references'
old=Path(r'C:\Users\Administrator\Documents\Codex\2026-12-17\7fs-7fs-j-7fs-7-7fs\work')
def fetch(url):
 req=Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36','Accept-Language':'zh-CN,zh;q=0.9,en;q=0.7'})
 with urlopen(req,timeout=15) as r: return r.read(16*1024*1024)
def search(it):
 key,url=it
 try:
  p=base/key
  if not p.is_file(): p.write_bytes(fetch(url))
  print(key,p.stat().st_size,p.read_bytes()[:65])
 except Exception as ex:print('error',key,str(ex))
def img(q):return 'https://image.so.com/j?q='+quote(q)+'&sn=0&pn=50'
def bing(q):return 'https://cn.bing.com/images/search?q='+quote(q)
def so(q):return 'https://www.so.com/s?q='+quote(q)
s={'js_f.jpg.json':img('歼7FS 下颌进气'),'bingf.html':bing('Chengdu J-7FS 139 prototype'),'js_c.json':img('歼7 座舱 仪表'),'js_m.json':img('歼7 起落架 机轮'),'js_f2.json':img('歼-7FS 试飞 进气口'),'js_b.json':img('歼7II 三视图'),'fsweb.html':so('歼7FS 139 下颌进气 进气道 机身 三角翼'),'wiki.html':'https://en.wikipedia.org/wiki/Chengdu_J-7','jun.html':'https://zh.wikipedia.org/wiki/'+quote('歼-7'),'js_t.json':img('歼七 战斗机 喷口 尾部')}
if __name__=='__main__': 
 with ThreadPoolExecutor(5) as pool: list(pool.map(search,s.items()))
