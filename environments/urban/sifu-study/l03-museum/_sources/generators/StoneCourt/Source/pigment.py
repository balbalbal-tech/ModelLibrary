from pathlib import Path
import numpy as np
from PIL import Image
S=Path(__file__).resolve().parent;s=512;j,i=np.mgrid[0:s,0:s]*2*np.pi/s
# Tileable, broad, brushed mineral passes. No photos, no tiny pore noise.
v=2.6*np.sin(2*i+j+0.44*np.sin(j*2))+1.55*np.cos(i-3*j)+.6*np.sin(2*i+7*j)+.34*np.cos(9*i-3*j)
vein=np.maximum(0,1-np.abs(np.sin(i+2*j+0.42*np.sin(j-i)))*14)**2
px=np.stack([231+v-3*vein,231+v-3.5*vein,221+.87*v-2.5*vein],axis=-1).astype('uint8');Image.fromarray(px).save(S/'Limestone.png',optimize=True)
