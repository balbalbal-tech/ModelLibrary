"""Original, non-figurative two-lantern/paper projection. No source imagery is traced or composited."""
from pathlib import Path
import numpy as np
from PIL import Image
S=Path(__file__).resolve().parent;W,H=1024,512;y,x=np.mgrid[0:H,0:W];u=(x+.5)/W;v=(y+.5)/H
def smooth(a,b,t):
 k=np.clip((t-a)/(b-a),0,1);return k*k*(3-2*k)
def field(cx,cy,sx,sy):return np.exp(-((u-cx)/sx)**2-((v-cy)/sy)**2)
# Matte surface lit by overlapping broad gels. The offset paper image has softened, irregular boundaries.
light=field(.58,.43,.52,.71);left=field(.18,.36,.18,.51);edge=(np.sin(u*np.pi)*np.sin(v*np.pi))**.31
base=np.array([114.,138.,119.])[None,None,:]+light[:,:,None]*np.array([64.,51.,22.])+edge[:,:,None]*np.array([16.,13.,10.])
side=(smooth(.01,.05,u)*(1-smooth(.16,.27,u+.04*np.sin(v*12))))*field(.13,.48,.24,.65)
base+=side[:,:,None]*np.array([1.,7.,6.])
doc=smooth(.644,.669,u+.004*np.sin(v*11))*(1-smooth(.789,.81,u+.003*np.sin(v*9)))*smooth(.453,.485,v)*(1-smooth(.695,.73,v+.008*u))
base+=doc[:,:,None]*np.array([38.,32.,25.]);sh=field(.39,.60,.25,.18);base+=sh[:,:,None]*np.array([-4.,.7,1.3])
# Broad imperfect bands resemble layered paper, not screen typography or a copied film frame.
crease=np.exp(-((v-(.19+.24*u+.038*np.sin(u*13)))/.041)**2)*field(.28,.34,.35,.32)
base+=crease[:,:,None]*np.array([5.,4.,1.]);grain=(.53*np.sin(3*y/H+21*x/W)+.5*np.cos(11*x/W-15*y/H)+.22*np.sin(101*x/W+9*y/H))
Image.fromarray(np.uint8(np.clip(base+grain[:,:,None],0,255))).save(S/'Projection_original.png',optimize=True)
