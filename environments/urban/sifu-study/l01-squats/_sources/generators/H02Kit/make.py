"""H01: original mobile scene asset family. Run this file with Blender --background --factory-startup."""
import bpy, math, random, json, os, sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from math import sin,cos,pi
P=Path(__file__).resolve().parents[1]; KIT=P/'H02Kit'; OUT=P/'Godot/H02Assets'; Q=P/'QA/H02'; Q.mkdir(exist_ok=True); KIT.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0;SC=bpy.context.scene; SC.unit_settings.system='METRIC'; SC.render.engine='CYCLES'; SC.cycles.samples=4; SC.cycles.device='CPU'
def linear(s): return ((s+.055)/1.055)**2.4 if s>.04045 else s/12.92
def clr(h):return tuple(linear(int(h[i:i+2],16)/255.) for i in (0,2,4))+(1,)
mats={}
for n,h,metal,rough in [('paint','65746b',.32,.75),('edge','9c927b',.48,.64),('oxide','69584c',.33,.83),('glass','989986',.17,.55),('glass2','a8ab92',.17,.51),('putty','403f36',.04,.90),('wood','695c49',.02,.86),('forest','45584b',.22,.73),('ink','3f5048',.03,.85),('paper','bcbba0',0,.86),('kraft','ad9c77',0,.88),('cream','dedcc2',0,.86),('card','a3ab92',0,.85),('tape','b8a586',0,.83),('top','637365',.26,.72),('violet','78508f',0,.84),('plum','644773',0,.82),('fold','82628f',0,.86),('ochre','bbab77',0,.83),('sand','a6895d',0,.88),('lint','d0ba8b',0,.85),('inner','806d4d',0,.89),('print','715f43',0,.87),('white','d9d8ce',0,.75)]:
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
# Folded carton with a shaped rim and doubled lip. No downloaded geometry or branding.
def board(n,p,axis,ctr,th,mat):
 v=[];xy=[Vector((a,b,0)) for a,b in p];s=len(p)
 tri=tessellate_polygon([xy]);ix=[tuple(q if isinstance(q,int) else xy.index(q) for q in t) for t in tri]
 for k in [-th/2,th/2]:
  for a,b in p:v.append((a,ctr+k,b) if axis=='Y' else (ctr+k,a,b))
 # tessellator works in UV plane; X/Z and Y/Z normals have opposite orientation.
 fs=[tuple(reversed(t)) for t in ix]+[tuple(q+s for q in t) for t in ix]+[(i,(i+1)%s,(i+1)%s+s,i+s) for i in range(s)]
 if axis=='Y':fs=[tuple(reversed(f)) for f in fs]
 return mesh(n,v,fs,mat,[(a*2+.5,b*3) for _ in range(2) for a,b in p])
def carton(var):
 w,d=.53,.348; l=w/2-.008; b=d/2-.008;h=.132 if var=='RollCrate' else .159
 box('folded base',(0,0,.01),(w,d,.020),'sand',.003)
 for side in [-1,1]:
  cy=side*(d/2-.007);poly=[(-l, .014),(l,.014),(l,h+.012),(l-.051,h+.013),(l-.067,h-.005),(.165,h-.006),(.141,h-.041),(-.105,h-.042),(-.129,h-.009),(-l+.036,h-.008),(-l+.024,h+.009),(-l,h+.008)]
  if LV=='F':poly=[(-l,.014),(l,.014),(l,h),(.16,h),(.135,h-.032),(-.11,h-.032),(-.14,h),(-l,h)]
  board('cut rim with thumb notch',poly,'Y',cy,.012,'sand' if side<0 else 'kraft')
  for a,x in [(-l,-.14),(.17,l)]:
   if LV!='F':box('doubled lip',((a+x)/2,cy-side*.007,h-.011),(x-a,.012,.026),'lint',.001)
  if LV in ['HIGH','N']:
   for x in (-l+.035,l-.04):box('fold return vertical',(x,cy-side*.009,h*.56),(.034,.008,h*.86),'kraft',.002)
  if LV=='HIGH':
   for i in range(12):
    x=-.096+i*.020;box('exposed corrugation flute edge',(x,cy,h-.0425),(.006,.009,.002),'inner',0)
  if side==-1 and LV!='F':
   for i,ww in enumerate([.085,.063,.047]): box('colorless short dispatch bars',(-.156,cy-.0068,.050+i*.011),(ww,.002,.004),'print',0)
 for side in [-1,1]:
  cx=side*(w/2-.007);points=[(-b,.016),(b,.016),(b,h+.021),(.107,h+.028),(.091,h+.019),(.045,h+.021),(.011,h+.006),(-.075,h+.01),(-.105,h+.023),(-b,h+.023)]
  if LV=='F':points=[(-b,.016),(b,.016),(b,h+.022),(-b,h+.022)]
  board('return panel end fold',points,'X',cx,.012,'kraft'); 
  if LV!='F':box('inside lift tab',(cx-side*.009,0,h*.49),(.009,.196,h*.63),'inner',.001)
 # A tucked, skew kraft divider physically anchors the right-hand packet; top never obscures foreground.
 if var=='TwinCrate' and LV!='F':
  o=box('inner kraft partition',(0,.024,.104),(.009,.28,.16),'lint',.001);o.rotation_euler.z=.05
def form(name,center,L,rY,rZ,kind,rot=.0,band=False):
 # Asymmetric cloth-like packet: ellipse with a flattened seat and broad kraft sleeve, no in-game art pasted on.
 sec={'HIGH':64,'N':24,'M':15,'F':9}[LV];n={'HIGH':52,'N':19,'M':11,'F':6}[LV] if not band else {'HIGH':13,'N':6,'M':4,'F':2}[LV];cx,cy,cz=center
 start,end=(-1.,1.) if not band else (-.23,.25)
 v=[];uv=[];fs=[];uvals=[]
 for i in range(n+1):
  t=start+(end-start)*i/n;bulge=.78+.22*math.sqrt(max(0,1-t*t));tight=1-.05*math.exp(-((t-.01)/.25)**6);end_tuck=((abs(t)-.7)/.3)**2 if abs(t)>.7 else 0
  for j in range(sec):
   a=2*pi*j/sec
   wrinkle=.038*math.sin(5*a+.5*kind+2*t)+.019*math.sin(8*a-2.2*t)+.105*end_tuck*math.sin(6*a+t+kind)
   if LV=='F':wrinkle*=.4
   rr=bulge*tight*(1+wrinkle)+(.029 if band else 0);rawz=sin(a)*rr;rawz=max(-.805,rawz)
   yy=rY*cos(a)*rr+.009*t+.005*sin(3*t+kind);zz=rZ*rawz+.003*cos(3*t+1.2*kind)
   xx=t*.5*L+(.0055*sin(3*a+kind)*end_tuck if not band else .002*cos(2*a));v.append((cx+xx*cos(rot)-yy*sin(rot),cy+xx*sin(rot)+yy*cos(rot),cz+zz));uv.append((i/n,j/sec));uvals.append((i,j,a))
 for i in range(n):
  for j in range(sec):q=i*sec+j;q1=i*sec+(j+1)%sec;fs.append((q,q1,q1+sec,q+sec))
 ends=[]
 if band:
  ends=[tuple(range(sec-1,-1,-1)),tuple(n*sec+j for j in range(sec))]
 else:
  # Shallow radial tucks pull each end of the packing inward. Real facets replace rectangular changes of paint.
  for sign,first in [(-1,0),(1,n*sec)]:
   prev=[first+j for j in range(sec)];axis=.5*L*sign;ax=cx+axis*cos(rot);ay=cy+axis*sin(rot);az=cz
   for frac,depth in [(.62,-.004),(.23,-.009)]:
    nxt=[]
    for j in range(sec):
     v0=v[first+j];a=2*pi*j/sec;pleat=sin(6*a+.72*kind+sign*.25);dr=frac*(1+.075*pleat);dd=sign*(depth+(.003 if frac>.3 else .0014)*pleat)
     nxt.append(len(v));v.append((ax+(v0[0]-ax)*dr+dd*cos(rot),ay+(v0[1]-ay)*dr+dd*sin(rot),az+(v0[2]-az)*dr));uv.append((.5+.47*frac*cos(a),.5+.47*frac*sin(a)))
    for j in range(sec):
     q=(j+1)%sec;ff=(prev[j],prev[q],nxt[q],nxt[j]);ends.append(ff if sign>0 else tuple(reversed(ff)))
    prev=nxt
   center=len(v);v.append((ax-.012*sign*cos(rot),ay-.012*sign*sin(rot),az-.003));uv.append((.5,.5))
   for j in range(sec):
    ff=(prev[j],prev[(j+1)%sec],center);ends.append(ff if sign>0 else tuple(reversed(ff)))
 ob=mesh(name,v,fs+ends,'ochre' if band else ('violet' if kind%2==0 else 'plum'),uv)
 if not band:
  ob.data.materials.append(mats['fold'])
  for idx,f in enumerate(ob.data.polygons):
   if idx<len(fs):
    i,j,a=uvals[idx];t=start+(end-start)*(i+.5)/n
    f.use_smooth=True
    pass  # broad folds are modeled and lit; no rectangular printed highlight
 else:
  for f in ob.data.polygons[:-2]:f.use_smooth=True
def contents(var):
 if var=='RollCrate':values=[((-.012,-.005,.14),.434,.142,.116,0,-.035)]
 else:values=[((-.128,.008,.126),.276,.099,.094,1,1.48),((.116,-.004,.139),.294,.103,.106,2,1.57)]
 for c,l,ry,rz,k,r in values:
  form('folded violet packing stock',c,l,ry,rz,k,r);form('broad kraft band',c,l,ry,rz,k,r,True)
  if LV in ['HIGH','N']:
   # The band stays broad; one small fold on the exposed top, not UI graphics.
   xx,y,z=c;o=box('kraft fold on sleeve',(xx+.009,y+.007,z+rz*.969),(.055,.011,.005),'lint',.001);o.rotation_euler.z=r+.12
def select_list(a):
 bpy.ops.object.select_all(action='DESELECT')
 for o in a:o.select_set(True)
 bpy.context.view_layer.objects.active=a[0]
def bbox(a):
 pts=[o.matrix_world@Vector(v) for o in a for v in o.bound_box];return [[round(min(t[k] for t in pts),5) for k in range(3)],[round(max(t[k] for t in pts),5) for k in range(3)]]
stats={}
for tag in ['RollCrate','TwinCrate']:
 for LV in ['HIGH','N','M','F']:
  CUR=col(tag+'_'+LV);carton(tag);contents(tag);obs=list(CUR.objects);bpy.context.view_layer.update()
  for o in obs:
   bpy.context.view_layer.objects.active=o
   for m in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=m.name)
  tri=sum(sum(len(t.vertices)-2 for t in o.data.polygons) for o in obs);stats[tag+'_'+LV]={'tri':tri,'parts':len(obs),'bbox':bbox(obs)}
  if LV!='HIGH':
   for o in obs:
    bpy.context.view_layer.objects.active=o;mt=o.modifiers.new('GLB explicit triangulation','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mt.name)
   select_list(obs);bpy.ops.object.join();ob=bpy.context.active_object;ob.name=tag+'_'+LV;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
   bpy.ops.export_scene.gltf(filepath=str(OUT/(tag+'_'+LV+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_tangents=True,export_yup=True)
for c in collections.values():
 tag,lv=c.name.split('_');off=Vector((-.34 if tag=='RollCrate' else .34,0,0))
 for o in c.objects:o.location+=off
 if lv!='HIGH':c.hide_render=True;c.hide_viewport=True
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_distance=1.7;a.spaces.active.region_3d.view_location=(0,0,.12);a.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(KIT/'Z23_Cartons_High_and_LODs.blend'),compress=True)
(KIT/'mesh_budget.json').write_text(json.dumps(stats,indent=2));print('CARTON_BUILD',json.dumps({k:v['tri'] for k,v in stats.items()}))

