"""H01: original mobile scene asset family. Run this file with Blender --background --factory-startup."""
import bpy, math, random, json, os, sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from math import sin,cos,pi
P=Path(__file__).resolve().parents[1]; KIT=P/'HeroKit'; OUT=P/'Godot/H01Assets'; Q=P/'QA/H01'; Q.mkdir(exist_ok=True); KIT.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0;SC=bpy.context.scene; SC.unit_settings.system='METRIC'; SC.render.engine='CYCLES'; SC.cycles.samples=4; SC.cycles.device='CPU'
def linear(s): return ((s+.055)/1.055)**2.4 if s>.04045 else s/12.92
def clr(h):return tuple(linear(int(h[i:i+2],16)/255.) for i in (0,2,4))+(1,)
mats={}
for n,h,metal,rough in [('paint','65746b',.32,.75),('edge','9c927b',.48,.64),('oxide','69584c',.33,.83),('glass','989986',.17,.55),('glass2','a8ab92',.17,.51),('putty','403f36',.04,.90),('wood','695c49',.02,.86),('forest','45584b',.22,.73),('ink','3f5048',.03,.85),('paper','bcbba0',0,.86),('kraft','ad9c77',0,.88),('cream','dedcc2',0,.86),('card','a3ab92',0,.85),('tape','b8a586',0,.83),('top','637365',.26,.72),('white','d9d8ce',0,.75)]:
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
def planez(y):return .12+(y+1.43)*.295
def pane(n,poly,mat):
 # Closed, double-sided solid etched glass; sharp negative space remains transparent through geometry alone.
 vs=[Vector((x,y,0)) for x,y in poly];ind=[(k if isinstance(k,int) else vs.index(k)) for t in tessellate_polygon([vs]) for k in t];a=len(poly);v=[(x,y,planez(y)+z) for z in (-.015,.015) for x,y in poly];faces=[]
 for j in range(0,len(ind),3):
  t=ind[j:j+3];faces.extend([tuple(reversed(t)),tuple(k+a for k in t)])
 for i in range(a):faces.append((i,(i+1)%a,(i+1)%a+a,i+a))
 return mesh(n,v,faces,mat)
def roof():
 for y in (-1.46,1.46):
  box('continuous seated curb',(0,y,.045),(3.82,.112,.09),'oxide',.01)
  box('flashed toe',(0,y+.044,.064),(3.84,.22,.028),'edge')
 for x in (-1.865,1.865):
  box('perimeter curb',(x,0,.045),(.11,2.91,.09),'oxide');box('side foot flashing',(x,0,.07),(.185,2.97,.032),'edge')
 for x in [-1.82,-.93,.87,1.82]:
  stick('main rafter web',(x,-1.442,planez(-1.442)),(x,1.442,planez(1.442)),.059,.09,'paint',.006)
  if LV!='F':
   stick('raised folded pressure cap',(x,-1.43,planez(-1.43)+.052),(x,1.43,planez(1.43)+.052),.084,.027,'edge',.008)
   if LV in ['HIGH','N']:
    for dx in [-.047,.047]:stick('glazing gasket',(x+dx,-1.42,planez(-1.42)+.024),(x+dx,1.42,planez(1.42)+.024),.014,.018,'putty',.002)
  if LV in ['HIGH','N']:
   for y in (-1.3,-.52,.30,1.23):cyl('washer cap',(x,y,planez(y)+.077),.013 if LV=='N' else .017,.012,'oxide')
 for y in (-1.43,1.42,1.065):
  box('ridge or eave seam',(0,y,planez(y)+.022),(3.72,.07,.089),'paint');box('edge return',(0,y,planez(y)+.077),(3.75,.093,.022),'edge')
 # Clear centre in both axes at gameplay drop origin; broken bays have a jagged, legible silhouette.
 polys=[
 [(-1.78,-1.37),(-.98,-1.37),(-.98,-.98),(-1.15,-.88),(-1.10,-.69),(-1.38,-.75),(-1.49,-.41),(-1.55,-.52),(-1.78,-.32)],
 [(-1.78,1.028),(-1.78,.11),(-1.59,.27),(-1.48,.05),(-1.36,.34),(-1.19,.31),(-1.05,.55),(-.98,.48),(-.98,1.028)],
 [(-.884,1.026),(-.884,.57),(-.63,.68),(-.58,.44),(-.405,.75),(-.27,.69),(-.05,.93),(.12,.83),(.30,1.026)],
 [(.32,1.026),(.51,.73),(.61,.88),(.73,.59),(.816,.64),(.816,1.026)],
 [(.932,-1.37),(.932,-1.08),(1.06,-.88),(1.18,-.96),(1.26,-.53),(1.42,-.66),(1.48,-.26),(1.69,-.41),(1.77,-.11),(1.77,-1.37)],
 [(.924,1.028),(.924,.67),(1.01,.71),(1.10,.41),(1.29,.55),(1.35,.34),(1.63,.40),(1.77,.15),(1.77,1.028)]]
 for i,p in enumerate(polys):
  if LV=='F':p=[p[k] for k in sorted(set([0,1,len(p)//2,len(p)-2,len(p)-1]))]
  pane('fractured opaque glazing bay '+str(i),p,'glass' if i%3 else 'glass2')
 for a,b in [(-1.77,-.974),(-.882,.009),(.065,.815),(.928,1.765)]:
  pane('upper clerestory strip',[(a,1.115),(b,1.115),(b,1.37),(a,1.37)],'glass')
 # Anchored split mullion and a single bent, detached nib; keep free lane.
 for pts in [[(.86,.83),(.70,.49),(.46,.28)],[(-1.7,-.65),(-1.48,-.45),(-1.29,-.32)]]:
  for (x,y),(xx,yy) in zip(pts,pts[1:]):stick('buckled narrow glazing bead',(x,y,planez(y)+.027),(xx,yy,planez(yy)+.03),.028,.042,'edge')
 for x in (-1.80,1.80):
  stick('standing jamb',(x,1.43,.08),(x,1.43,planez(1.43)),.07,.08,'oxide')
  stick('gable end brace',(x,-1.40,.09),(x,1.40,.87),.04,.052,'paint')
  if LV!='F':
   box('anchor cleat front',(x,-1.39,.110),(.18,.22,.045),'paint')
 for x in (-1.63,-.82,.03,.86,1.64):
  box('back flashing folded step',(x,1.46,planez(1.46)+.048),(.68,.12,.057),'edge')
def height(x,y):
 z=.0018*(1-((abs(x)/.82)**7))+.0022*math.exp(-((abs(y)-.349)/.013)**2)
 for qx,qy,r,a in [(-.56,-.18,.057,-.0024),(.47,.14,.052,-.002),(.28,-.21,.023,-.0018),(-.05,.22,.043,.0009)]:z+=a*math.exp(-((x-qx)**2+(y-qy)**2)/r**2)
 for t in (-.48,.27):z-=.0009*math.exp(-((y+.16+.21*x-t*.2)/.012)**2-((x-t)/.23)**6)
 return z
def surface(hi,material='top'):
 nx,ny=(146,70) if hi else (1,1);v=[];uv=[];f=[]
 for j in range(ny+1):
  for i in range(nx+1):
   x=(i/nx-.5)*1.606;y=(j/ny-.5)*.798;v.append((x,y,.88+(height(x,y) if hi else 0)));uv.append((i/nx,j/ny))
 for j in range(ny):
  for i in range(nx):
   a=j*(nx+1)+i;f.append((a,a+1,a+nx+2,a+nx+1))
 return mesh('pressed worktop skin',v,f,material,uv)
def desk():
 # Neutral physical proxy: T-feet and dark folding frame under the work surface, reference 71.
 box('folded slab',(0,0,.845),(1.63,.82,.068),'forest',.019)
 for y in (-.405,.405):box('rolled edge reveal',(0,y,.856),(1.625,.018,.035),'edge',.008)
 top=surface(LV=='HIGH')
 for x in (-.645,.645):
  box('transverse shoe',(x,0,.048),(.075,.626,.069),'forest',.015)
  for y in (-.268,.268):box('wear pad',(x,y,.021),(.093,.105,.04),'putty')
  for y in (-.16,.16):stick('splayed hairpin frame',(x,y*.26,.081),(x,y,.782),.053,.045,'forest')
  box('underslung pressed bracket',(x,0,.784),(.125,.56,.04),'paint')
  if LV!='F':
   stick('locking diagonal',(x,.08,.20),(x-.18*(1 if x>0 else -1),.16,.79),.022,.029,'edge')
   for y in (-.13,.13):
    o=cyl('leg pivot',(x+.034,y,.64),.026,.022,'oxide');o.rotation_euler.y=pi/2
 stick('long cross rail',(-.65,.03,.265),(.65,.03,.265),.047,.052,'forest')
 # A raised rear shelf within the old table's x/y bounds to preserve navigation and fit table angle.
 for x in (-.73,.73):
  box('display scaffold upright',(x,.302,1.10),(.025,.041,.48),'forest',.003)
  stick('shelf knee',(x,.295,.955),(x,.145,1.287),.023,.022,'oxide')
 box('rear correspondence shelf',(0,.26,1.298),(1.58,.29,.035),'wood')
 box('raised shelf painted fascia',(0,.12,1.294),(1.58,.022,.048),'forest',.003)
 # Shallow archive folios on the upper shelf: a single pale silhouette reads at ordinary distance.
 for g,(x,w,depth,count) in enumerate([(-.48,.40,.202,5),(-.018,.36,.181,3),(.448,.425,.194,6)]):
  slices=count if LV in ['HIGH','N'] else (2 if LV=='M' else 1)
  for k in range(slices):
   th=count*.024/slices;z=1.317+k*th+th*.5;off=(k%3-1)*.009;xx=x+off;yy=.247+(k%2)*.007
   o=box('pressed stack of off-white folios',(xx,yy,z),(w,depth,th-.002 if slices>1 else th),'paper' if (k+g)%3 else 'cream',.0022);o.rotation_euler.z=(k%2-.5)*.023
   if LV=='HIGH' or (k in (0,slices-1) and LV=='N'):
    o=box('kraft spine or folded rim',(xx-.02,yy-depth*.5-.002,z-.003),(w*.83,.008,.009),'kraft',.001);o.rotation_euler.z=(k%2-.5)*.023
 return top
def cash():
 rng=random.Random(16001);g=[(-.58,-.18,3,1),(-.37,-.15,3,2),(-.18,-.20,1,1),(.41,.00,3,1),(.63,-.01,4,2),(-.53,.24,2,2)]
 for j,(x,y,tiers,num) in enumerate(g):
  for k in range(tiers if LV!='F' else 1):
   thick=.044 if LV!='F' else tiers*.044
   a=rng.uniform(-.13,.13);h=thick*(k+.5)
   o=box('rounded paper brick',(x,y,h),(.178,.091,thick),'card' if (j+k)%3 else 'paper',.0036);o.rotation_euler.z=a
   if LV in ['HIGH','N']:
    for dz in ([-.013,0,.011] if LV=='HIGH' else [0]):
     o=box('visible paper-edge contour',(x,y-.001,h+dz),(.180,.092,.0018),'cream' if k%2 else 'ink',.0004);o.rotation_euler.z=a
   o=box('kraft bank wrapper',(x+.017,y,h),(.031,.095,thick+.003),'kraft',.002);o.rotation_euler.z=a
 for j in range(5 if LV!='F' else 2):
  x=-.02+j*.084;y=.002+.04*sin(j*1.5);o=box('fanned loose paper',(x,y,.004+j*.0016),(.136,.076,.002),'paper' if j%2 else 'cream',.001);o.rotation_euler.z=-.26+j*.10
 # Offset sorting trays original unprinted.
 for y in (.11,.232):
  box('sorting tray bottom',(.39,y,.024),(.36,.108,.039),'forest',.006)
  for xx in (.213,.567):box('tray folded end',(xx,y,.053),(.012,.114,.036),'paint',.003)
  for yy in (y-.05,y+.05):box('tray folded rim',(.39,yy,.056),(.36,.013,.042),'paint',.004)
# Baker operates before desktop/renders. One physically authored original heightfield, selected to active.
CUR=col('_bake');LV='HIGH';hi=surface(True);lo=surface(False);bm=mats['top'].copy();lo.data.materials[0]=bm
im=bpy.data.images.new('Pressed steel - tangent +Y',width=512,height=256,alpha=False);im.colorspace_settings.name='Non-Color';nodes=bm.node_tree.nodes;tx=nodes.new('ShaderNodeTexImage');tx.image=im;nodes.active=tx
bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
SC.render.bake.use_selected_to_active=True;SC.render.bake.cage_extrusion=.012;SC.render.bake.max_ray_distance=.03;SC.render.bake.margin=3;SC.render.bake.normal_space='TANGENT';bpy.ops.object.bake(type='NORMAL')
im.filepath_raw=str(KIT/'pressed_steel_normal.png');im.file_format='PNG';im.save();im.pack();bm.user_clear() if False else None
bpy.data.objects.remove(hi,do_unlink=True);bpy.data.objects.remove(lo,do_unlink=True);bpy.data.collections.remove(CUR)
node=mats['top'].node_tree.nodes.new('ShaderNodeTexImage');node.image=im;nm=mats['top'].node_tree.nodes.new('ShaderNodeNormalMap');nm.uv_map='UV0';nm.inputs['Strength'].default_value=.83;links=mats['top'].node_tree.links;links.new(node.outputs['Color'],nm.inputs['Color']);links.new(nm.outputs['Normal'],mats['top'].node_tree.nodes['Principled BSDF'].inputs['Normal'])
def select_list(objs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
def bbox(objs):
 pts=[o.matrix_world@Vector(p) for o in objs for p in o.bound_box];return [[round(min(p[k] for p in pts),5) for k in range(3)],[round(max(p[k] for p in pts),5) for k in range(3)]]
stats={}
for tag,func in [('Skylight',roof),('CashDesk',desk),('SortedPaper',cash)]:
 for LV in ['HIGH','N','M','F']:
  CUR=col(tag+'_'+LV);func();objs=list(CUR.objects);bpy.context.view_layer.update()
  for o in objs:
   for m in list(o.modifiers):
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name)
  t=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs)
  bad=sum(sum(p.area<1e-12 for p in o.data.polygons) for o in objs)
  stats[tag+'_'+LV]=dict(tri=t,parts=len(objs),bbox=bbox(objs),degenerate=bad)
  if bad:print('DEGENERATES',tag,LV,bad)
  if LV!='HIGH':
   for ob in objs:
    bpy.context.view_layer.objects.active=ob;tm=ob.modifiers.new('Explicit triangles for tangent frame','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tm.name)
   # One imported mesh per kit per LOD. Material slots may become multiple draw calls.
   select_list(objs);bpy.ops.object.join();merged=bpy.context.active_object;merged.name=tag+'_'+LV
   bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
   bpy.ops.export_scene.gltf(filepath=str(OUT/(tag+'_'+LV+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_tangents=True,export_yup=True)
# Place source collections separately for readable default viewport: masters visible, mobile variants hidden until chosen.
for name,c in collections.items():
 if name=='_bake':continue
 asset,lod=name.split('_',1)
 off={'Skylight':(-2.40,0,0),'CashDesk':(1.50,0,0),'SortedPaper':(1.50,0,.883)}[asset]
 if lod!='HIGH':c.hide_render=True;c.hide_viewport=True
 for o in c.objects:o.location+=Vector(off)
SC.render.film_transparent=False
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_distance=6.4;ar.spaces.active.region_3d.view_location=(-.45,0,.5);ar.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(KIT/'Edit_High_and_LODs.blend'),compress=True)
(KIT/'mesh_budget.json').write_text(json.dumps(stats,indent=2));print('H01_MESHES',json.dumps({k:v['tri'] for k,v in stats.items()}))

