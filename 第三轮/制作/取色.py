"""Generate the visual assets from the installed Vibe Knowledge Video skill."""
from pathlib import Path
import sys,json,base64,io
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
project=here.parents[1]
skill=Path.home()/'.codex/skills/vibe-knowledge-video'
sys.path.insert(0,str(skill/'scripts'))
import vkit
config=json.loads((here/'风格选择.json').read_text('utf8'))
colors={key:'#'+''.join(f'{v:02x}' for v in getattr(vkit,key)) for key in config['colorTokens']}
yy,xx=np.mgrid[0:900,0:1600]
spot=np.exp(-((xx-808)/630)**2-((yy-390)/380)**2)
grain=np.random.default_rng(1956).normal(0,1.35,xx.shape)
pix=np.clip(np.array(vkit.BG)+spot[...,None]*[17,14,10]+grain[...,None],0,255).astype('uint8')
buf=io.BytesIO();Image.fromarray(pix).save(buf,format='JPEG',quality=88)
asset={'colors':colors,'surface':'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()}
(here/'画纸.json').write_text(json.dumps(asset),'utf8')
print(colors)
