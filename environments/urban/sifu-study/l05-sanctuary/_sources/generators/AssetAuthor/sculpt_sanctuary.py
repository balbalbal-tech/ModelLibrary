"""Hand-built original abstract earthen marker, meter units, Blender 4.3+ CPU; paths local to this asset."""
import bpy,math,sys,json,os
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi,sqrt
R=Path(__file__).resolve().parents[1]; OUT=R/'Runtime';OUT.mkdir(exist_ok=True);AUTH=R/'AssetAuthor';PR=R/'Proof'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1
seg={'HI':[(224,88),(128,70),(100,50)],'LOD0':[(64,24),(32,20),(28,16)],'LOD1':[(38,14),(20,12),(16,9)],'LOD2':[(24,9),(12,9),(10,7)]}
slots={'torso':(.025,.975,.025,.622),'head':(.027,.575,.682,.972),'pebble':(.625,.972,.670,.974)}
def raw(part,u,v,detail):
 t=2*pi*u
 if part=='torso':
  p=2*pi*v;c,s=cos(t),sin(t)
  # The hollow body is wider through the lap, narrowing into two rising shoulders.
  # Exact zero is the small contact surface, never a paper-thin two-sided disc.
  ox=.51*c*(1-.14*s)+.023*s;oz=.661+.675*s
  if oz<.205:
   h=max(0.,oz/.205);oz=.009+.196*h**3.1
  ix=.178*c*(1+.15*s)-.006;iz=.649+.277*s
  f=(1+cos(p))*.5
  x=ix+(ox-ix)*f;y=.207*sin(p)*(.94-.12*s+.06*c)+.022*s+.008*c;z=iz+(oz-iz)*f
  z=.012+.5*(z+sqrt(z*z+.019**2))
  dx=(ox-ix)*cos(p);dz=(oz-iz)*cos(p);dy=sin(p)*.36
 else:
  lat=pi*(v-.5);rad=cos(lat);sl=sin(lat)
  if part=='head':
   x=.141*rad*(1+.17*sl)*cos(t)+.023+.011*sl;y=.121*rad*sin(t)+.017-.014*sl;z=1.445+.17*sl
  else:
   # The little echo inside the hole is seated IN the left rim, not a loose ball in midair.
   x=-.191+.107*rad*cos(t);y=-.071+.087*rad*sin(t);z=.756+.092*sl
  dx=rad*cos(t);dy=rad*sin(t);dz=sl
 if detail:
  ln=sqrt(dx*dx+dy*dy+dz*dz) or 1;w=(.63*sin(12*x+9*z-2*y)*sin(11*z-7*y)+.22*sin(59*z+17*x+2.1*sin(11*x))+.13*sin(85*x+40*y+18*z))
  # Shallow polished-sandstone undulations; avoid faces, inscriptions and invented ridges.
  amp=.0040 if part=='torso' else .0017
  x+=dx/ln*w*amp;y+=dy/ln*w*amp;z+=dz/ln*w*amp
 return (x,y,z)
def make(part,kind,N,M):
 verts=[];faces=[];us=[];a,b,c,d=slots[part]
 def add(f,uv):faces.append(f);us.append([(a+t*(b-a),c+q*(d-c)) for t,q in uv])
 if part=='torso':
  for i in range(N):
   for j in range(M):verts.append(raw(part,i/N,j/M,kind=='HI'))
  def idx(i,j):return (i%N)*M+j%M
  for i in range(N):
   for j in range(M):
    pts=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];add([idx(x,y) for x,y in pts],[(x/N,y/M) for x,y in pts])
 else:
  verts=[raw(part,0,0,kind=='HI'),raw(part,0,1,kind=='HI')]+[raw(part,i/N,j/M,kind=='HI') for j in range(1,M) for i in range(N)]
  def idx(i,j):return 2+(j-1)*N+i%N
  for i in range(N):
   u=i/N;v=(i+1)/N
   add([0,idx(i+1,1),idx(i,1)],[((u+v)/2,0),(v,1/M),(u,1/M)])
   for j in range(1,M-1):add([idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)],[(u,j/M),(v,j/M),(v,(j+1)/M),(u,(j+1)/M)])
   add([idx(i,M-1),idx(i+1,M-1),1],[(u,(M-1)/M),(v,(M-1)/M),((u+v)/2,1)])
 me=bpy.data.meshes.new(kind+'_'+part);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(kind+' / '+part,me);cols[kind].objects.link(ob)
 uv=me.uv_layers.new(name='BakedDetail')
 for poly,uvs in zip(me.polygons,us):
  poly.use_smooth=True
  for li,xy in zip(poly.loop_indices,uvs):uv.data[li].uv=xy
 # Parameterized torus surface ordering is inward. Force exterior normals before every bake/export.
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 return ob
def mat(n):
 m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.315,.172,.128,1);bs.inputs['Roughness'].default_value=.74;bs.inputs['Specular IOR Level'].default_value=.26;return m
hipig=mat('Earthstone / author sculpt');mobile=mat('Earthstone / mobile fired-clay slip')
cols={};group={};states={}
for k,parts in seg.items():
 col=bpy.data.collections.new(k);sc.collection.children.link(col);cols[k]=col;group[k]=[]
 for part,(N,M) in zip(slots,parts):
  ob=make(part,k,N,M);ob.data.materials.append(hipig if k=='HI' else mobile);group[k].append(ob)
 states[k]=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in group[k])
# Original UV paint: broad russet slip, graphite flecks and slightly softer polished lip; no original sample pixels.
import numpy as np
N=512;Y,X=np.mgrid[:N,:N];X=X/N;Y=Y/N
tone=.96+.034*np.sin(14*X+17*Y)+.024*np.cos(25*X-11*Y)+.01*np.sin(102*X+54*Y)
rgba=np.ones((N,N,4),dtype='float32');rgba[:,:,:3]=np.stack([.64*tone,.47*tone,.397*tone],axis=2);rgba[:,:,:3]=np.clip(rgba[:,:,:3],0,1)
def newimg(n,buf,data):
 im=bpy.data.images.new(n,width=N,height=N,alpha=False);im.colorspace_settings.name='Non-Color' if data else 'sRGB';im.pixels.foreach_set(buf.ravel());im.filepath_raw=str(OUT/(n+'.png'));im.file_format='PNG';im.save();im.pack();return im
al=newimg('WarmStone_BaseColor',rgba,False);rr=np.ones_like(rgba);rr[:,:,1]=np.clip(.72+.1*np.sin(6*X+8*Y)+.025*np.cos(75*Y),.54,.9);rr[:,:,0]=1;rr[:,:,2]=0;orm=newimg('WarmStone_ORM',rr,True)
nor=bpy.data.images.new('WarmStone_TangentNormal',width=N,height=N,alpha=False);nor.colorspace_settings.name='Non-Color';temp=np.ones_like(rgba);temp[:,:,0:2]=.5;nor.pixels.foreach_set(temp.ravel())
nt=mobile.node_tree;bs=nt.nodes.get('Principled BSDF');tn=nt.nodes.new('ShaderNodeTexImage');tn.image=nor;tn.name='Baked normal';nt.nodes.active=tn
def show(kind):
 for c,co in cols.items():
  co.hide_viewport=c!=kind;co.hide_render=c!=kind
# Bake pairs independently into separate UV islands; no projection between mating parts.
for o in bpy.context.selected_objects:o.select_set(False)
for g in ['LOD1','LOD2']:cols[g].hide_render=True;cols[g].hide_viewport=True
for hi,lo in zip(group['HI'],group['LOD0']):
 for o in bpy.context.selected_objects:o.select_set(False)
 hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
 bpy.ops.object.bake(type='NORMAL',use_selected_to_active=True,use_clear=False,cage_extrusion=.006,max_ray_distance=.038,margin=5,normal_space='TANGENT')
# Bake actual local ambient occlusion on the LOD under neutral sky, with all other representation levels disabled.
# Use the three pieces in one camera-independent set to catch the head joint and inset pebble contact.
show('LOD0');bpy.ops.object.select_all(action='DESELECT')
for ob in group['LOD0']:ob.select_set(True)
bpy.context.view_layer.objects.active=group['LOD0'][0]
aoim=bpy.data.images.new('Stone_AO_local',width=N,height=N,alpha=False);aoim.colorspace_settings.name='Non-Color';aoim.pixels.foreach_set(np.ones_like(rgba).ravel())
an=nt.nodes.new('ShaderNodeTexImage');an.image=aoim;nt.nodes.active=an
sc.cycles.samples=24;bpy.ops.object.bake(type='AO',use_selected_to_active=False,use_clear=False,margin=5)
ag=np.empty(N*N*4,dtype='float32');aoim.pixels.foreach_get(ag);ag=ag.reshape((N,N,4))[:,:,0].clip(0.,1.)
# Transfer broad occlusion plus a restrained hand-glazed patina along the INSIDE of the bore.
# Canonical parametrization maps v=.5 to the inside face; the front shoulders and inset pebble stay lighter.
vv=(Y-.025)/(.622-.025);uu=(X-.025)/(.975-.025)
body=(X>=.025)&(X<=.975)&(Y>=.025)&(Y<=.622)
inside=np.clip(-np.cos(2*np.pi*vv),0.,1.)**1.15
inside*=body; left_shoulder=body*np.maximum(0.,-np.cos(2*np.pi*uu))*.35
rgba[:,:,:3]*=(.78+.22*ag)[:,:,None]
rgba[:,:,:3]*=(1.-.43*inside)[:,:,None]
rgba[:,:,0]*=1.-.025*inside;rgba[:,:,2]*=1.+.045*inside
al.pixels.foreach_set(rgba.ravel());al.save();al.pack()
rr[:,:,0]=ag;orm.pixels.foreach_set(rr.ravel());orm.save();orm.pack()
nt.nodes.remove(an);bpy.data.images.remove(aoim)
print('AO_COVERAGE',float(ag[body].min()),float(ag[body].mean()),float(np.mean(ag[body]<.92)))
nor.filepath_raw=str(OUT/'WarmStone_TangentNormal.png');nor.file_format='PNG';nor.save();nor.pack()
color=nt.nodes.new('ShaderNodeTexImage');color.image=al;nt.links.new(color.outputs['Color'],bs.inputs['Base Color'])
data=nt.nodes.new('ShaderNodeTexImage');data.image=orm;sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(data.outputs['Color'],sep.inputs[0]);nt.links.new(sep.outputs['Green'],bs.inputs['Roughness']);nt.links.new(sep.outputs['Blue'],bs.inputs['Metallic'])
norm=nt.nodes.new('ShaderNodeNormalMap');norm.uv_map='BakedDetail';norm.inputs['Strength'].default_value=.85;nt.links.new(tn.outputs['Color'],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
# Match unbaked source to mobile palette via the same UV pigment. High remains a genuinely displaced surface.
hh=hipig.node_tree;cc=hh.nodes.new('ShaderNodeTexImage');cc.image=al;hh.links.new(cc.outputs['Color'],hh.nodes['Principled BSDF'].inputs['Base Color'])
for kind in ['LOD0','LOD1','LOD2']:
 show(kind);bpy.ops.object.select_all(action='DESELECT')
 for o in group[kind]:o.select_set(True)
 bpy.context.view_layer.objects.active=group[kind][0]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('SanctuaryStone_'+kind+'.glb')),export_format='GLB',use_selection=True,export_tangents=True,export_materials='EXPORT',export_animations=False,export_yup=True)
# The glTF exporter correctly wires metallic/roughness; bind its packed red AO explicitly to the same texture.
# This avoids a Blender-version-specific exporter helper node. JSON padding is regenerated; embedded BIN stays byte-for-byte.
import struct
for kind in ['LOD0','LOD1','LOD2']:
 z=OUT/('SanctuaryStone_'+kind+'.glb');buf=z.read_bytes();jl=struct.unpack_from('<I',buf,12)[0];meta=json.loads(buf[20:20+jl]);pbr=meta['materials'][0];pbr['occlusionTexture']={'index':pbr['pbrMetallicRoughness']['metallicRoughnessTexture']['index'],'strength':.72};pbr['doubleSided']=False
 txt=json.dumps(meta,separators=(',',':')).encode();txt+=b' '*((-len(txt))%4);rest=buf[20+jl:];z.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(txt)+len(rest))+struct.pack('<I4s',len(txt),b'JSON')+txt+rest)
show('HI');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(AUTH/'SanctuaryStone_Master_HI_and_LODs.blend'),compress=True)
report={'triangles':states,'mapsize':[N,N],'axis':'Blender Z-up / GLB Y-up','units':'metres','seed':923,'base':[-5.12,35.43,.76],'uv':'BakedDetail: distinct chest, head and inner pebble islands; OpenGL normal +Y; ORM R=real 24-sample Cycles object AO, G=roughness, B=0 metallic; AO also influences artistic base pigment by up to 22%.'}
(PR/'asset_specs.json').write_text(json.dumps(report,indent=2));print('SCULPT_PUBLISH',json.dumps(report))
