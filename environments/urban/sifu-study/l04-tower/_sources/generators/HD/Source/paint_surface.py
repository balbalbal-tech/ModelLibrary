"""Original paint atlas from metal/verdigris colour fields. No source image pixels."""
import numpy as np
from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parent
N,H=1024,512
y,x=np.mgrid[0:H,0:N]; a=np.pi*2*(x+.5)/N; t=1-(y+.5)/H
d=np.sin(a*3+t*3.3)+.68*np.sin(6*a-6*t+1.3)+.43*np.sin(7*a+t*15)+.3*np.cos(15*a-20*t)
flow=np.sin(13*a+2.6*np.sin(t*6.8)+t*8)+.34*np.cos(30*a+4*t)
def soft(v,k=1):return np.clip(v*k,0,1)
base=np.array([102.,88.,63.])[None,None,:]+(8*np.tanh(d)*.8 +3*np.tanh(flow*2))[:,:,None]*np.array([1,.95,.91])
tarnish=soft(.4+d*.47,1.1)*soft(.58+.5*flow)*(.36+.35*np.sin(np.pi*t)**2)
base=base*(1-tarnish[:,:,None]*.54)+np.array([53,77,72])*tarnish[:,:,None]*.54
edge=(np.exp(-((t-.024)/.019)**2)*.9+np.exp(-((t-.123)/.009)**2)*.46+np.exp(-((t-.692)/.008)**2)*.27)
base=base*(1-edge[:,:,None]*.75)+np.array([180,151,94])*edge[:,:,None]*.75
# sharp broad breaks in the cast surface; no unstructured full-screen grit.
base+=((flow>1.07)*1.7+(d<-.93)*-3.)[:,:,None]
Image.fromarray(np.clip(base,0,255).astype('uint8')).save(P/'bronze_paint.png',optimize=True)
