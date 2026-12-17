from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;J,I=np.mgrid[0:192,0:256]; x=I/256*2*np.pi;y=J/192*2*np.pi
def wr(n,base,ac,t):
 a=np.clip(np.array(base)[None,None,:]+t[:,:,None]*np.array(ac)[None,None,:],0,255).astype('uint8');Image.fromarray(a).save(P/(n+'.png'),optimize=True)
v=.65*np.sin(y+2*x+.30*np.sin(3*x))+.35*np.sin(3*y-4*x);m=np.exp(-((v+.17)/.08)**2)
wr('limestone',[176,163,140],[1.,.93,.80],2.4*v-5.5*m)
wr('walnut',[79,55,39],[1.,.87,.64],3.6*np.cos(5*y+.8*np.sin(2*x))+.8*np.sin(17*y+.5*np.cos(x)))
wr('upholstery',[103,96,81],[1.,.91,.80],3*np.sin(x*4+y*3)+1.0*np.sin(26*y)*np.cos(31*x)+1*np.sin(8*x-4*y))
wr('brushed_brass',[143,104,51],[1.,.85,.58],1.9*np.sin(17*y+.2*np.sin(x))+2.7*np.sin(x+2*y))
