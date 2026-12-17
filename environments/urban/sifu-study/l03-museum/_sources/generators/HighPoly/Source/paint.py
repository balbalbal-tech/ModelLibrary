"""Original pigment, not sampled or traced from the video game. Face UV from -1..1 forehead/jaw."""
from PIL import Image
import numpy as np
from pathlib import Path
p=Path(__file__).parent;s=768;y,x=np.mgrid[0:s,0:s];x=(x+.5)/s*2-1;z=1-(y+.5)/s*2
def blend(k,col):
 global rgb
 k=np.clip(k,0,1)[:,:,None];rgb=rgb*(1-k)+np.array(col)*k
rgb=np.broadcast_to(np.array([63.,100.,78.]),(s,s,3)).copy()
curve=np.abs(x+.045*np.sin(4*z+1)+.035*np.sin(z*12))
blend((.76-z)*1.15,[35,69,58]);blend(np.clip((.33-z)*7,0,1)*(curve<.28),[161,119,41])
blend(np.clip((.26-z)*8,0,1)*(curve<.135),[93,126,54]);blend((curve>.49)*(z<.28)*(z>-.91)*np.clip((1-curve)*4,0,1),[151,63,54])
blend(((curve>.39)&(curve<.445)&(z<.23)&(z>-.68)),[207,148,70])
# two broad hand-shaped cheek ribbons, subtly offset on opposite halves
blend((np.abs(z+.46-.18*curve)<.018)*(curve>.52),[224,156,93]);blend((np.abs(z+.82-.12*curve)<.018)*(curve<.7),[102,124,87])
# forehead and temples kept quieter than cheeks
blend(np.clip((z-.42)*2.6,0,1)*np.clip((.87-curve)*2.1,0,1),[64,94,66])
grain=(1.1*np.sin(x*89+z*17)+.6*np.sin(x*119-z*31)+1.1*np.sin(x*27+z*9)+.7*np.sin(x*84+z*128))
Image.fromarray(np.uint8(np.clip(rgb+grain[:,:,None],0,255))).save(p/'Pigment.png', optimize=True)
