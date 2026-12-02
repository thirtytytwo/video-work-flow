"""Inspect changes in the same lens, exposure and time, before caption compositing."""
from pathlib import Path
from fractions import Fraction
import av,numpy as np,json
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent;ev=here.parent/'证据'
def get(c,n):
    v=c.streams.video[0];c.seek(int(Fraction(n,60)/v.time_base),stream=v)
    f=next(f for f in c.decode(v) if round(f.pts*f.time_base*60)>=n)
    return f.reformat(width=960,height=540,format='rgb24').to_image()
def count(im,box,threshold):
    return int(np.count_nonzero(np.array(im.crop(box).convert('L'))>threshold))
rows=[(656,'手机侧边'),(1350,'两个人的距离'),(2300,'收尾时的注意力')]
board=Image.new('RGB',(1120,3*310+42),'#171511');draw=ImageDraw.Draw(board)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
draw.text((8,8),'同一帧的初剪与定稿      左为初剪，右为定稿',font=font,fill='#eccc8c')
values={}
with av.open(str(here/'初剪底片.mp4')) as a,av.open(str(here/'金线底片.mp4')) as b:
    for i,(n,label) in enumerate(rows):
        src=[get(c,n) for c in [a,b]]
        for j,im in enumerate(src):
            board.paste(im.resize((500,281)),(108+j*502,42+i*310))
        draw.text((10,55+i*310),f'{n/60:.2f} 秒',font=font,fill='#ece4d4')
        draw.text((110,324+i*310),label,font=font,fill='#c9a35b')
        if n==656:values['phone_pixels']=[count(im,(351,175,614,278),85) for im in src]
        if n==2300:values['right_pot_pixels']=[count(im,(720,169,953,378),60) for im in src]
board.save(ev/'三处回改.jpg',quality=92)
(ev/'回改测量.json').write_text(json.dumps(values,indent=2),'utf8')
print(values)
