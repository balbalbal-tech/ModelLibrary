"""Rebuild the T21/T22 authored bell at 1 unit=1 metre. CLI Blender 4.3+. Base transform T22."""
import bpy,sys,math,json,os,bmesh,time
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi,exp,sqrt
P=Path(__file__).resolve().parent; ROOT=P.parent.parent; DEST=ROOT/'Godot/hd_bell'; S=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
ZA,ZB=-2.25,1.68
# Circumferential half section. Mouth bead, paired turned lines, waist, round shoulder.
base=[(-2.25,1.505),(-2.225,1.553),(-2.175,1.585),(-2.115,1.582),(-2.073,1.547),(-2.02,1.522),(-1.957,1.503),(-1.90,1.481),(-1.85,1.472),(-1.817,1.485),(-1.783,1.491),(-1.753,1.470),(-1.65,1.428),(-1.55,1.394),(-1.13,1.312),(-.53,1.221),(-.02,1.126),(.428,1.017),(.742,.933),(1.03,.833),(1.262,.728),(1.437,.590),(1.555,.431),(1.63,.303),(1.68,.265)]
def rad(z):
 if z<=base[0][0]:return base[0][1]
 for i in range(len(base)-1):
  z0,r0=base[i];z1,r1=base[i+1]
  if z<=z1:
   s=(z-z0)/(z1-z0);zprev,rprev=base[max(i-1,0)];zn,rn=base[min(i+2,len(base)-1)]
   m0=(r1-rprev)/(z1-zprev);m1=(rn-r0)/(zn-z0)
   return (2*s**3-3*s*s+1)*r0+(s**3-2*s*s+s)*(z1-z0)*m0+(-2*s**3+3*s*s)*r1+(s**3-s*s)*(z1-z0)*m1
 return base[-1][1]
def relief(a,z):
 t=(z-ZA)/(ZB-ZA)
 lozen=cos(a*10);angle=abs((a*5/pi+.5)%1-.5)*2
 # relief cast into two non-lettered friezes and broad arched bays; intentionally original.
 v=.012*exp(-((t-.175)/.012)**2)+.016*exp(-((t-.666)/.014)**2)+.012*exp(-((t-.759)/.01)**2)
 zv=.204+.050*(1-angle);v+=.025*exp(-((t-zv)/.012)**2)
 zv=.686+.046*(1-angle);v+=.024*exp(-((t-zv)/.013)**2)
 if .25<t<.68:
  zv=.57+.062*max(0.,1-angle**1.65)
  v+=.025*exp(-((t-zv)/.011)**2)
  fade=min(1,(t-.25)/.08,max(0,(.592-t)/.038))
  v+=.015*exp(-((angle-.91)/.057)**2)*max(0,fade)
 # a maker's raised seal in the middle of each bay; larger simple shape, not decipherable text.
 if .277<t<.59:
  q=(angle/.40)**2+((t-.433)/.041)**2
  v+=.018*exp(-((q-1)/.36)**2)+.016*max(0,1-q)
 return v
def col(name):
 c=bpy.data.collections.new(name);S.collection.children.link(c);return c
MATS={}
def mat(name,rgba,metal,rough,tex=False):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgba,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgba,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
 if tex:
  n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/'bronze_paint.png'),check_existing=True);n.image.pack();m.node_tree.links.new(n.outputs['Color'],b.inputs['Base Color'])
 MATS[name]=m;return m
exthi=mat('Cast bronze | source',(.16,.125,.078),.42,.55,True)
ext=mat('Cast bronze | game',(.16,.125,.078),.42,.55,True)
inside=mat('Recess • dark cast bronze',(.065,.047,.029),.31,.78)
bright=mat('Worn rim • brass',(.34,.245,.13),.52,.43)
iron=mat('Suspension • burnished iron',(.091,.074,.060),.46,.65)
shells={};objs={};measure={}
def make_obj(c,name,V,F,UV,ma,smooth=True):
 me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);c.objects.link(ob);me.materials.append(ma)
 uv=me.uv_layers.new(name='CastUV'); 
 for poly,uvs in zip(me.polygons,UV):
  poly.use_smooth=smooth
  for li,u in zip(poly.loop_indices,uvs):uv.data[li].uv=u
 return ob
def ringmesh(c,name,rings,n,ma,rel=False,reverse=False,smooth=True,period=False,xyz=(0,0,0)):
 V=[];F=[];UV=[];ymin=min(z for z,r in rings);ymax=max(z for z,r in rings)
 for j,(z,r) in enumerate(rings):
  for i in range(n):
   a=2*pi*i/n;rr=r+(relief(a,z) if rel else 0.)
   V.append((xyz[0]+rr*cos(a),xyz[1]+rr*sin(a),xyz[2]+z))
 for j in range(len(rings) if period else len(rings)-1):
  jj=(j+1)%len(rings);t0=(rings[j][0]-ymin)/max(.00001,ymax-ymin);t1=(rings[jj][0]-ymin)/max(.00001,ymax-ymin)
  for i in range(n):
   ii=(i+1)%n;f=[j*n+i,j*n+ii,jj*n+ii,jj*n+i];u=[(i/n,t0),((i+1)/n,t0),((i+1)/n,t1),(i/n,t1)]
   if reverse:f=f[::-1];u=u[::-1]
   F.append(f);UV.append(u)
 return make_obj(c,name,V,F,UV,ma,smooth)
def cap(c,name,z,r,n,ma,up,xyz=(0,0)):
 V=[(xyz[0]+r*cos(2*pi*i/n),xyz[1]+r*sin(2*pi*i/n),z) for i in range(n)]+[(xyz[0],xyz[1],z)]
 F=[];UV=[]
 for i in range(n):
  f=[n,i,(i+1)%n];f=f if up else list(reversed(f));F.append(f);UV.append([(.5+(V[k][0]-xyz[0])/(2*r),.5+(V[k][1]-xyz[1])/(2*r)) for k in f])
 return make_obj(c,name,V,F,UV,ma,False)
def tube(c,name,pts,r,seg,ma,loop=False):
 V=[];F=[];UV=[];N=len(pts)
 for i,v in enumerate(pts):
  tangent=(Vector(pts[(i+1)%N] if loop else pts[min(N-1,i+1)])-Vector(pts[(i-1)%N] if loop else pts[max(0,i-1)])).normalized()
  cross=tangent.cross(Vector((0,1,0)) if abs(tangent.y)<.93 else Vector((1,0,0))).normalized();cross2=tangent.cross(cross)
  for k in range(seg):
   a=2*pi*k/seg;V.append(tuple(Vector(v)+r*(cross*cos(a)+cross2*sin(a))))
 for i in range(N if loop else N-1):
  for k in range(seg):
   kw=(k+1)%seg;j=(i+1)%N;F.append([i*seg+k,i*seg+kw,j*seg+kw,j*seg+k]);UV.append([(k/seg,i/(N-1)),((k+1)/seg,i/(N-1)),((k+1)/seg,(i+1)/(N-1)),(k/seg,(i+1)/(N-1))])
 if not loop:
  for j in [0,N-1]:
   f=[j*seg+k for k in range(seg)];f=f[::-1] if j==0 else f;F.append(f);UV.append([(.5+.5*cos(k*2*pi/seg),.5+.5*sin(k*2*pi/seg)) for k in (range(seg-1,-1,-1) if j==0 else range(seg))])
 return make_obj(c,name,V,F,UV,ma)
def build(level,n):
 nm=['HIGH','LOD0','LOD1','LOD2'][level];c=col(nm+' • originals in metres');h=level==0
 if h: zs=sorted({round(v,6) for v in [z for z,r in base]+[ZA+(ZB-ZA)*j/205 for j in range(206)]})
 elif level==1: zs=[z for z,r in base]
 elif level==2: zs=[base[k][0] for k in (0,2,3,5,7,9,11,13,15,17,19,20,21,23,24)]
 else:zs=[base[k][0] for k in (0,2,5,11,15,18,20,22,24)]
 ob=ringmesh(c,nm+'_01 | hollow casting exterior',[(z,rad(z)) for z in zs],n,exthi if h else ext,rel=h);shells[nm]=ob
 ri=[(-2.25,1.42),(-2.11,1.403),(-1.71,1.305),(-.60,1.127),(.29,.938),(.95,.740),(1.34,.532),(1.45,.30),(1.48,.20)]
 if level>=2:ri=ri[::2]
 inn=ringmesh(c,nm+'_02 | hollow bell inner',ri,n,inside,reverse=True)
 # Wound lip bridges interior/exterior and reflects gold on the bottom-facing bevel.
 rz=[(-2.25,1.42),(-2.28,1.442),(-2.297,1.472),(-2.279,1.499),(-2.25,1.505)]
 ringmesh(c,nm+'_03 | brass rolled lip',rz,n,bright,reverse=False)
 cap(c,nm+'_04 | top of shoulder',1.68,.265,n,exthi if h else iron,True)
 cap(c,nm+'_05 | crown interior',ri[-1][0],ri[-1][1],n,inside,False)
 xsect=[(-2.285,.071),(-2.252,.172),(-2.145,.28),(-2.01,.338),(-1.865,.347),(-1.741,.315),(-1.656,.228),(-1.49,.129),(-1.37,.082)]
 ringmesh(c,nm+'_06 | working clapper',xsect,max(10,n//3),bright)
 ringmesh(c,nm+'_06a | iron clapper stem',[(-1.37,.082),(1.47,.067),(1.49,.075)],max(10,n//3),iron)
 cap(c,nm+'_07 | striker tip',-2.285,.071,max(10,n//3),bright,False);cap(c,nm+'_08 | striker head',1.49,.075,max(10,n//3),iron,True)
 # Shaped bronze crown with two foot plates; actual open negative space above cast shoulder.
 count=[50,24,16,10][level];seg=[18,12,8,6][level]
 pts=[(.303*cos(j*pi/count),0.,1.594+.405*(sin(j*pi/count)**.72)) for j in range(count+1)]
 tube(c,nm+'_09 | bridge crown',pts,.102,seg,bright)
 for j,x in enumerate((-.286,.286)):
  foot=[(1.542,.145),(1.569,.169),(1.632,.142),(1.668,.106)]
  ringmesh(c,nm+f'_10.{j} | runner pad',foot,seg*2,iron,xyz=(x,0,0));cap(c,nm+f'_11.{j} | pad top',1.668,.106,seg*2,iron,True,(x,0));cap(c,nm+f'_12.{j} | pad base',1.542,.145,seg*2,iron,False,(x,0))
 link=[(0,.158*cos(2*pi*j/count),2.049+.196*sin(2*pi*j/count)) for j in range(count)]
 tube(c,nm+'_13 | cross link',link,.043,seg,iron,loop=True)
 # The game does not establish a visible ceiling attachment in phase 2. Do not invent a chain to the sky.
 objs[nm]=list(c.objects)
 return c
cc=[build(i,n) for i,n in enumerate([224,64,36,18])]
# real selected-to-active Cycles bake only for raised friezes and arch relief of outer casting.
S.render.engine='CYCLES';S.cycles.samples=2;S.cycles.device='CPU'
im=bpy.data.images.new('HD_cast_relief_1k',width=1024,height=512,alpha=False);im.colorspace_settings.name='Non-Color'
nd=ext.node_tree.nodes.new('ShaderNodeTexImage');nd.image=im;ext.node_tree.nodes.active=nd;nd.select=True
bpy.ops.object.select_all(action='DESELECT');src=shells['HIGH'];dst=shells['LOD0'];src.select_set(True);dst.select_set(True);bpy.context.view_layer.objects.active=dst
bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT',use_selected_to_active=True,cage_extrusion=.063,max_ray_distance=.15,margin=3)
im.filepath_raw=str(P/'cast_relief.png');im.file_format='PNG';im.save();im.pack()
nor=ext.node_tree.nodes.new('ShaderNodeNormalMap');nor.inputs['Strength'].default_value=.86;ext.node_tree.links.new(nd.outputs['Color'],nor.inputs['Color']);ext.node_tree.links.new(nor.outputs['Normal'],ext.node_tree.nodes.get('Principled BSDF').inputs['Normal'])
# Export LODs as single mesh instances (four intentional material surfaces).
for idx,lvl in enumerate(['LOD0','LOD1','LOD2'],1):
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs[lvl]:o.select_set(True)
 bpy.context.view_layer.objects.active=shells[lvl];bpy.ops.object.join();game=bpy.context.object;game.name='CastBell_'+lvl
 bm=bmesh.new();bm.from_mesh(game.data); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(game.data);bm.free();game.data.update()
 game.data.calc_loop_triangles();measure[lvl]={'tris':len(game.data.loop_triangles),'verts':len(game.data.vertices),'dims':list(game.dimensions)}
 bpy.ops.export_scene.gltf(filepath=str(DEST/(lvl+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_tangents=True,export_normals=True,export_yup=True)
hi=objs['HIGH']; total=0
for o in hi:o.data.calc_loop_triangles();total+=len(o.data.loop_triangles)
measure['HIGH']={'tris':total,'editable_parts':len(hi)}
for c in cc[1:]:c.hide_viewport=True;c.hide_render=True
S.world=bpy.data.worlds.new('Cold studio grey');S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.22,.25,.31,1);S.world.node_tree.nodes.get('Background').inputs[1].default_value=.60
S['source']='Original cast study from T22 silhouette: public recording AYwV0TxzD9M at 32:30. Frieze and mounting design are original interpretations.'
S['scale']='1 m per Blender unit, pivot at current in-scene bell body centre; world orientation is separate.'
bpy.ops.object.select_all(action='DESELECT');src.select_set(True);bpy.context.view_layer.objects.active=src
bpy.ops.wm.save_as_mainfile(filepath=str(P/'T22_CastBell_High_3LODs.blend'),compress=True)
(P/'metrics.json').write_text(json.dumps(measure,ensure_ascii=False,indent=2));print('METRICS',measure,flush=True)
