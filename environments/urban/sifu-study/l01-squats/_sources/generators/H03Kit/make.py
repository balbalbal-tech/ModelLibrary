"""H03: original mobile scene asset family. Run this file with Blender --background --factory-startup."""
import bpy, math, random, json, os, sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from math import sin,cos,pi
P=Path(__file__).resolve().parents[1]; KIT=P/'H03Kit'; OUT=P/'Godot/H03Assets'; Q=P/'QA/H03'; Q.mkdir(exist_ok=True); KIT.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0;SC=bpy.context.scene; SC.unit_settings.system='METRIC'; SC.render.engine='CYCLES'; SC.cycles.samples=4; SC.cycles.device='CPU'
def linear(s): return ((s+.055)/1.055)**2.4 if s>.04045 else s/12.92
def clr(h):return tuple(linear(int(h[i:i+2],16)/255.) for i in (0,2,4))+(1,)
mats={}
for n,h,metal,rough in [('paint','65746b',.32,.75),('edge','9c927b',.48,.64),('oxide','69584c',.33,.83),('glass','989986',.17,.55),('glass2','a8ab92',.17,.51),('putty','403f36',.04,.90),('wood','695c49',.02,.86),('forest','45584b',.22,.73),('ink','3f5048',.03,.85),('paper','bcbba0',0,.86),('kraft','ad9c77',0,.88),('cream','dedcc2',0,.86),('card','a3ab92',0,.85),('tape','b8a586',0,.83),('top','637365',.26,.72),('violet','78508f',0,.84),('plum','644773',0,.82),('fold','82628f',0,.86),('ochre','bbab77',0,.83),('sand','a6895d',0,.88),('lint','d0ba8b',0,.85),('inner','806d4d',0,.89),('print','715f43',0,.87),('moss','56645b',0,.91),('moss2','617067',0,.91),('shadowfabric','39483f',0,.91),('faded','758078',0,.92),('leather','545e52',0,.77),('welt','47564c',0,.86),('tobacco','877353',0,.81),('tobaccoDark','78684f',0,.85),('olive','4b5646',0,.89),('fiber','8a8e79',0,.91),('white','d9d8ce',0,.75)]:
 m=bpy.data.materials.new(n);m.diffuse_color=clr(h);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=clr(h);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;mats[n]=m
collections={}; CUR=None;LV='HIGH';ids=0
def col(name):
 c=bpy.data.collections.new(name);SC.collection.children.link(c);collections[name]=c;return c
def give(o,name,material):
 global ids
 ids+=1;o.name=name+'_%04d'%ids
 for c in list(o.users_collection):c.objects.unlink(o)
 CUR.objects.link(o);o.data.materials.append(mats[material]);return o
def mesh(n,v,f,mat,uv=None):
 m=bpy.data.meshes.new(n);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(n,m);give(o,n,mat)
 l=m.uv_layers.new(name='UV0')
 for face in m.polygons:
  normal=face.normal;drop=max(range(3),key=lambda i:abs(normal[i]));a,b=[k for k in range(3) if k!=drop]
  for q in face.loop_indices:
   k=m.loops[q].vertex_index;u,vv=(uv[k] if uv is not None else (m.vertices[k].co[a]*.65,m.vertices[k].co[b]*.65));l.data[q].uv=(u,vv)
 return o
def box(n,center,dim,mat,r=.009):
 x,y,z=[q/2 for q in dim];v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 o=mesh(n,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat);o.location=center
 seg={'HIGH':4,'N':2,'M':1,'F':0}[LV]
 if seg and r and (LV=='HIGH' or r >= .004):
  mod=o.modifiers.new('Fabricated edge radius','BEVEL');mod.width=min(r,min(dim)*.26);mod.segments=seg;mod.limit_method='ANGLE';mod.harden_normals=True
  if seg>=2:
   no=o.modifiers.new('Face-weighted normals','WEIGHTED_NORMAL');no.keep_sharp=True
 return o
def stick(n,a,b,w,d,mat='paint',r=.006):
 a=Vector(a);b=Vector(b);o=box(n,(a+b)*.5,(w,d,(b-a).length),mat,r);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def cyl(n,xyz,radius,height,mat):
 cnt={'HIGH':18,'N':8,'M':6,'F':4}[LV];v=[];faces=[]
 for z in (-height/2,height/2):
  for i in range(cnt):v.append((radius*cos(i*2*pi/cnt),radius*sin(i*2*pi/cnt),z))
 faces=[tuple(reversed(range(cnt))),tuple(range(cnt,2*cnt))]+[(i,(i+1)%cnt,cnt+(i+1)%cnt,cnt+i) for i in range(cnt)]
 o=mesh(n,v,faces,mat);o.location=xyz;return o
# Numeric surface with an asymmetric sitting depression, a sloped back, and a rolled piping path.
def select(obs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
def padded(n,loc,W,D,H,kind,material,seed=0,rot=0):
 # rounded superellipse drawn over a welded six-face grid, all dimensions in metres.
 cnt={'HIGH':(30,22,14),'N':(8,6,5),'M':(5,4,3),'F':(3,3,2)}[LV];vv=[];ff=[];lookup={}
 def point(q):
  xx,yy,zz=q;p=5.25 if kind=='seat' else (4.6 if kind=='back' else 5.5);norm=(abs(xx)**p+abs(yy)**p+abs(zz)**p)**(1/p);x,y,z=xx/norm,yy/norm,zz/norm
  if kind=='seat':
   weight=max(z,0)**2;bias=.12*sin(seed*1.8)
   z-=weight*(.19*math.exp(-((x-bias)/.54)**2-((y-.02)/.59)**2)+.038*math.exp(-((y+.39+.18*x)/.10)**2-((x-.11)/.74)**4))
   y+=.023*(1-abs(z))*sin(2.9*x+seed)*(.4+.6*abs(y));z+=.013*sin(3*x+.42*seed)*max(z,0)
  elif kind=='back':
   w=max(-y,0)**2
   y+=w*(.14*math.exp(-((x-.06*sin(seed))/.51)**2-((z+.12)/.57)**2)+.038*math.exp(-((z+.45-.20*x)/.13)**2-((x+.07)/.77)**4))
   y+=.22*z
  else:
   z+=.17*y; y+=.02*z; x*=1+.025*z
  return (x*W/2,y*D/2,z*H/2)
 # Face winding set using coordinate orientation, seam vertices shared by quantized cube coordinates.
 for axis in range(3):
  u=(axis+1)%3;v=(axis+2)%3;nu,nv=cnt[u],cnt[v]
  for sg in [-1,1]:
   indices=[]
   for j in range(nv+1):
    row=[]
    for i in range(nu+1):
     q=[0.,0.,0.];q[axis]=sg;q[u]=2*i/nu-1;q[v]=2*j/nv-1;key=tuple(round(m,7) for m in q)
     if key not in lookup:lookup[key]=len(vv);vv.append(point(q))
     row.append(lookup[key])
    indices.append(row)
   for j in range(nv):
    for i in range(nu):
     plate=(indices[j][i],indices[j][i+1],indices[j+1][i+1],indices[j+1][i]);ff.append(plate if sg>0 else tuple(reversed(plate)))
 o=mesh(n,vv,ff,material);o.location=loc;o.rotation_euler.z=rot
 for f in o.data.polygons:f.use_smooth=True
 return o
def sweep(n,pts,r,mat,cyclic=True):
 # Actual circular-section sewn welt; only near and master keep individual seams.
 v=[];f=[];sides=7 if LV=='HIGH' else 4;nr=len(pts)
 for i,pt in enumerate(pts):
  prev=Vector(pts[(i-1)%nr] if cyclic else pts[max(i-1,0)]);nxt=Vector(pts[(i+1)%nr] if cyclic else pts[min(nr-1,i+1)]);tan=(nxt-prev).normalized();base=Vector((0,0,1)) if abs(tan.z)<.91 else Vector((0,1,0));e1=tan.cross(base).normalized();e2=tan.cross(e1).normalized();p=Vector(pt)
  for j in range(sides):v.append(tuple(p+r*(cos(2*pi*j/sides)*e1+sin(2*pi*j/sides)*e2)))
 for i in range(nr if cyclic else nr-1):
  for j in range(sides):
   ii=(i+1)%nr;jj=(j+1)%sides;f.append((i*sides+j,ii*sides+j,ii*sides+jj,i*sides+jj))
 if not cyclic:f.extend([tuple(reversed(range(sides))),tuple((nr-1)*sides+k for k in range(sides))])
 ob=mesh(n,v,f,mat)
 for g in ob.data.polygons:g.use_smooth=True
 return ob
def loopseat(cx,cy,cz,w,d,seed):
 cnt=72 if LV=='HIGH' else 22;pts=[];ex=2/5.3
 for i in range(cnt):
  a=i*2*pi/cnt;u=math.copysign(abs(cos(a))**ex,cos(a));v=math.copysign(abs(sin(a))**ex,sin(a));pts.append((cx+u*w*.492,cy+v*d*.495,cz+.018+.0015*sin(3*a+seed)))
 return pts
def sofa(w,ns):
 cash=w>2.5
 # All modeled room variants preserve A06 seating envelope; legs set under the arm rather than stretching the floor.
 for x in [-w*.413,w*.413]:
  for y in [-.34,.32]:
   box('tapered foot block',(x,y,.063),(.075,.09,.115),'wood',.010)
   if LV!='F':box('rubber foot pad',(x,y,.016),(.081,.096,.023),'putty',.004)
 box('inner frame plinth',(0,0,.203),(w-.052,.843,.208),'shadowfabric',.036)
 box('visible front apron',(0,-.382,.311),(w-.060, .124,.239),'tobaccoDark' if cash else 'moss',.026)
 if LV!='F':box('shadow line below seat',(0,-.428,.394),(w-.070,.019,.020),'welt',.004)
 box('continuous back frame',(0,.352,.492),(w-.068,.178,.672),'shadowfabric',.045)
 for sign in [-1,1]:
  px=sign*(w/2-.102);padded('sloping padded arm',(px,-.011,.485 if cash else .437),.199,.85,.525 if cash else .371,'arm','tobaccoDark' if cash else 'leather',12+sign)
 totalW=w-.419;cw=totalW/ns
 for i in range(ns):
  cx=(i-(ns-1)/2)*cw;cy=-.089+.005*sin(i*2.4+w);cz=.447-.006*(i%2)
  padded('individually compressed seat',(cx,cy,cz),cw-.018,.663,.183,'seat',('tobacco' if i%2==0 else 'tobaccoDark') if cash else ('moss2' if i%2==0 else 'moss'),i+2)
  padded('reclined broad cushion',(cx,.273,.686+.007*(i%2)),cw-.019,.239,.472,'back','olive' if cash else ('moss' if i%2==0 else 'moss2'),i+7)
  if LV in ['HIGH','N']:
   sweep('stitched seat edge',loopseat(cx,cy,cz,cw-.018,.663,i),.0034,'welt')
def bbox(obs):
 pts=[o.matrix_world@Vector(q) for o in obs for q in o.bound_box];return [[round(min(p[k] for p in pts),5) for k in range(3)],[round(max(p[k] for p in pts),5) for k in range(3)]]
# One small sRGB swatch texture, one runtime surface. The near mesh retains its geometric UV0 as well.
import struct,zlib
pal=['wood','putty','moss','moss2','shadowfabric','faded','leather','welt','fiber','tobacco','tobaccoDark','olive']
w=96;h=8
colors=[tuple(round(255*(1.055*pow(v,1/2.4)-.055 if v>.0031308 else 12.92*v)) for v in list(mats[n].diffuse_color)[:3]) for n in pal]
raw=b''.join(bytes([0])+b''.join(bytes(colors[x//8]) for x in range(w)) for y in range(h))
def chunk(key,data):return struct.pack('>I',len(data))+key+data+struct.pack('>I',zlib.crc32(key+data))
pf=KIT/'Upholstery_palette.png';pf.write_bytes(bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
im=bpy.data.images.load(str(pf));im.name='Upholstery_palette';im.pack()
vm=bpy.data.materials.new('Shared mobile upholstery');vm.use_nodes=True;nt=vm.node_tree;vb=nt.nodes['Principled BSDF'];vb.inputs['Roughness'].default_value=.87;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';uvn=nt.nodes.new('ShaderNodeUVMap');uvn.uv_map='UpholsteryPalette';nt.links.new(uvn.outputs['UV'],t.inputs['Vector']);nt.links.new(t.outputs['Color'],vb.inputs['Base Color'])
def packcolors(o):
 me=o.data;uv=me.uv_layers.new(name='UpholsteryPalette')
 for pg in me.polygons:
  m=me.materials[pg.material_index].name
  # Three-quarters of each texel strip are gutter to adjacent tone patches.
  u=(pal.index(m)+.5)/len(pal)
  for k in pg.loop_indices:uv.data[k].uv=(u,.5)
  pg.material_index=0
 me.materials.clear();me.materials.append(vm)
stats={};assets=[('Bench195',1.95,2),('Bench230',2.30,3),('Bench275',2.75,3)];offset=[-2.62,0,2.93]
for tag,width,n in assets:
 for LV in ['HIGH','N','M','F']:
  CUR=col(tag+'_'+LV);sofa(width,n);obs=list(CUR.objects);bpy.context.view_layer.update()
  for o in obs:
   bpy.context.view_layer.objects.active=o
   for md in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=md.name)
  tri=sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in obs);stats[tag+'_'+LV]={'tri':tri,'components':len(obs),'bounds':bbox(obs),'nominal_width':width,'seats':n}
  if LV!='HIGH':
   for o in obs:
    bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('explicit tangent topology','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mod.name)
   select(obs);bpy.ops.object.join();o=bpy.context.active_object;o.name=tag+'_'+LV;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
   packcolors(o)
   bpy.ops.export_scene.gltf(filepath=str(OUT/(tag+'_'+LV+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_tangents=True,export_yup=True)
for c in collections.values():
 tag,lv=c.name.split('_');off=offset[[a[0] for a in assets].index(tag)]
 for o in c.objects:o.location+=Vector((off,0,0))
 if lv!='HIGH':c.hide_render=True;c.hide_viewport=True
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_distance=9.;a.spaces.active.region_3d.view_location=(0,0,.43);a.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(KIT/'Upholstery_High_and_LODs.blend'),compress=True);(KIT/'mesh_budget.json').write_text(json.dumps(stats,indent=2));print('H03_FAMILY',json.dumps({n:s['tri'] for n,s in stats.items()}))

import runpy;runpy.run_path(str(KIT/'primary_uv.py'))
