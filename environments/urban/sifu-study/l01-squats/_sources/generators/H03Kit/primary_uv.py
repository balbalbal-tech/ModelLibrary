"""Place the upholstery swatches on UV0 for Godot Compatibility. Keep the modeling UV as UV1."""
from pathlib import Path
import json,struct
P=Path(__file__).resolve().parents[1]
for f in (P/'Godot/H03Assets').glob('*.glb'):
 b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);tex=j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']
 if tex.get('texCoord',0)==0:continue
 assert tex['texCoord']==1;tex['texCoord']=0
 for m in j['meshes']:
  for prim in m['primitives']:
   a=prim['attributes'];a['TEXCOORD_0'],a['TEXCOORD_1']=a['TEXCOORD_1'],a['TEXCOORD_0']
 s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);chunks=struct.pack('<I4s',len(s),b'JSON')+s+b[20+n:];f.write_bytes(struct.pack('<4sII',b'glTF',2,len(chunks)+12)+chunks)
