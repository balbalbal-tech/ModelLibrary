"""Blender 4.3 CLI. All coordinates metres, +Z up, mask faces -Y. All mesh work original.
High, playnear and far are independent topology. Bake front relief separately; no projection from museum or gear assets."""
import bpy,bmesh,math,json,sys,re
from collections import Counter
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp,sqrt
S=Path(__file__).parent;P=S.parent;R=P.parent;GAME=R/'Godot/HP01';PROOF=P/'Proof'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
def rgb(t):
 def tr(a):
  z=int(a,16)/255;return z/12.92 if z<.04045 else ((z+.055)/1.055)**2.4
 return [tr(t[i:i+2]) for i in (0,2,4)]+[1]
def material(n,h,r,m):
 a=bpy.data.materials.new(n);a.use_nodes=True;b=a.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=rgb(h);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;a.diffuse_color=rgb(h);return a
mat={k:material(k,*v) for k,v in {'PIGMENT':('527354',.62,.18),'Back metal':('263b33',.65,.27),'Oxide bronze':('837652',.52,.42),'Green enamel':('466c57',.59,.24),'Warm lip':('a86653',.58,.20),'Graphite':('232b32',.54,.22),'Rebate':('141b20',.73,.12),'Label':('cbbd9d',.78,.03)}.items()}
pimg=bpy.data.images.load(str(S/'Pigment.png'));pimg.pack()
def color_tex(a,im):
 nd=a.node_tree.nodes;N=nd.new('ShaderNodeTexImage');N.image=im;a.node_tree.links.new(N.outputs['Color'],nd.get('Principled BSDF').inputs['Base Color'])
color_tex(mat['PIGMENT'],pimg)
ss={}; col=None; lv='';st=[];targs={};B={};TR={}
OFF=Vector((-.08,-.065,1.246))
def make(n,v,f,idx=None,mt=('Back metal',),smooth=False,uv=None,weld=True):
 global st
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(n,me);col.objects.link(ob)
 for k in mt:me.materials.append(mat[k])
 if uv:
  lay=me.uv_layers.new(name='Face_chart')
  for q in me.polygons:
   for l in q.loop_indices:lay.data[l].uv=uv[me.loops[l].vertex_index]
 for i,q in enumerate(me.polygons):
  q.use_smooth=smooth
  if idx:q.material_index=idx[i]
 bm=bmesh.new();bm.from_mesh(me)
 if weld:bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 ob['part']=n;ob['level']=lv
 st.append(ob);return ob
def shape(u,w,detail):
 # Parameters are a flat paint chart; z-contours produce a jaw taper and a raked temporal arch.
 a=abs(u);h=(w+1)*.5;sm=lambda q:max(0,min(1,q))
 width=.078+.066*math.sin(pi*(.12+.77*h))+.012*h-.019*max(0,(-w-.68)/.32)
 x=u*width
 z=.016+.361*h+.013*a*a*(1-h)**5+.019*(1-a*a)*h**4-.022*a**3*h**4
 back=.075*a**2.35
 nose=.032*exp(-(u/.18)**2-((w-.0)/.39)**2)+.023*exp(-(u/.24)**2-((w+.16)/.10)**2)
 cheek=.013*exp(-((a-.54)/.23)**2-((w+.13)/.28)**2)
 eye=.013*exp(-((a-.43)/.27)**2-((w-.34)/.14)**2)
 y=-.048+back+.013*(w-.05)**2-nose-cheek+eye
 if detail:
  # fine paired incisions in forehead and stepped cheek engraving; intentionally absent as geometry in play meshes
  q=abs(w-(.77-.47*(a-.32)**2-.08*sin(a*10)))
  e=exp(-(q/.018)**2)*(.5+.5*cos(u*3))
  f=exp(-((abs(w+.27+.19*cos((a-.55)*4))-.032)/.014)**2)*sm((a-.23)*6)
  g=sin((a*20+w*9)*pi)*.00042*exp(-((w+.24)/.46)**4)
  y+=.0020*e+.00135*f+g
 return Vector((x,y,z))+OFF
def facegrid(N,K,name,back=True,detail=False):
 vv=[];ff=[];ix=[];uv=[]
 def point(p,u,w):vv.append(tuple(p));uv.append((.025+.95*(u+1)*.5,.025+.95*(w+1)*.5));return len(vv)-1
 def rev(ids):return [ids[0],*ids[:0:-1]]
 def add(ids,idx=0):
  # Explicit same diagonals on front and back: triangulating two nonplanar nose quads independently can put a visible fold through its own thin return.
  if len(ids)==4:ff.extend([[ids[0],ids[1],ids[2]],[ids[0],ids[2],ids[3]]]);ix.extend([idx,idx])
  else:ff.append(ids);ix.append(idx)
 for side in [-1,1]:
  layers=[]
  for j in range(K+1):
   a=j/K;ring=[]
   for i in range(N):
    th=2*pi*i/N;co=cos(th);si=sin(th)
    # quadrant regular samples, square far border; far border centerline closes mirrored seam
    t=1/max(abs(co),abs(si),1e-6);ou=.5+.5*t*co;ow=t*si
    iu=.435+.258*co;iw=.355+.092*si*(.66+.34*abs(si))+.046*co
    u=side*((1-a)*iu+a*ou);w=(1-a)*iw+a*ow
    ring.append((u,w,point(shape(u,w,detail),u,w)))
   layers.append(ring)
  for j in range(K):
   for i in range(N):
    h=(i+1)%N;ids=[layers[j][i][2],layers[j+1][i][2],layers[j+1][h][2],layers[j][h][2]];add(ids if side==1 else rev(ids))
  if back:
   bl=[]
   for j in range(K+1):
    cur=[]
    for u,w,_ in layers[j]:
     v=shape(u,w,False);v.y+=.0085;cur.append(point(v,u,w))
    bl.append(cur)
   for j in range(K):
    for i in range(N):
     h=(i+1)%N;ids=[bl[j][i],bl[j+1][i],bl[j+1][h],bl[j][h]];add(rev(ids) if side==1 else ids,1)
   for j in (0,K):
    for i in range(N):
     h=(i+1)%N
     if j==K and abs(layers[j][i][0])+abs(layers[j][h][0])<1e-6:continue
     add([layers[j][i][2],layers[j][h][2],bl[j][h],bl[j][i]],1)
 return make(name,vv,ff,ix,('PIGMENT','Back metal'),True,uv)
def sweep(name,pts,rad,segments,mt,cyclic=False):
 vv=[];ff=[];k=len(pts)
 for i,p in enumerate(pts):
  d=(pts[(i+1)%k] if i<k-1 or cyclic else pts[-1])-(pts[(i-1)%k] if i>0 or cyclic else pts[0]);d.normalize()
  t=d.cross(Vector((0,1,0)));t.normalize();b=d.cross(t);b.normalize();rr=rad[i] if isinstance(rad,list) else rad
  for j in range(segments):vv.append(tuple(p+rr*(cos(2*pi*j/segments)*t+sin(2*pi*j/segments)*b)))
 for i in range(k if cyclic else k-1):
  n=(i+1)%k
  for j in range(segments):
   l=(j+1)%segments;ff.append([i*segments+j,n*segments+j,n*segments+l,i*segments+l])
 if not cyclic:ff += [list(range(segments)),list(range((k-1)*segments,k*segments))[::-1]]
 return make(name,vv,ff,mt=(mt,),smooth=True)
def pt(u,w,dy=0):
 v=shape(u,w,False);v.y+=dy;return v
def curve(n,uvs,r,mt,nseg,steps=1):
 pts=[pt(*v) for v in uvs]
 return sweep(n,pts,r,nseg,mt)
def horn(n,side,rows,segs,mt):
 v=[];f=[]
 for i,(x,y,z,rx,ry) in enumerate(rows):
  for j in range(segs):
   a=2*pi*j/segs;v.append(tuple(OFF+Vector((side*(x+rx*cos(a)),y+ry*sin(a),z))))
 for i in range(len(rows)-1):
  for j in range(segs):k=(j+1)%segs;f.append([i*segs+j,i*segs+k,(i+1)*segs+k,(i+1)*segs+j])
 f.extend([list(range(segs))[::-1],list(range(len(v)-segs,len(v)))]);return make(n,v,f,mt=(mt,),smooth=True)
def block(n,center,dim,bevel,seg,mt):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);ob=bpy.context.object;ob.name=n
 for c in tuple(ob.users_collection):c.objects.unlink(ob)
 col.objects.link(ob);ob.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 ob.data.materials.append(mat[mt]);mod=ob.modifiers.new('Machined radius','BEVEL');mod.width=bevel;mod.segments=seg
 bpy.ops.object.modifier_apply(modifier=mod.name);mod=ob.modifiers.new('Weighted corners','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier=mod.name)
 ob['part']=n;ob['level']=lv;st.append(ob);return ob
def build(kind):
 global lv,col,st
 lv=kind;col=bpy.data.collections.new(kind);s.collection.children.link(col);st=[];hi=kind=='SCULPT';far=kind=='LOD1';N,K=(160,36) if hi else (24,4) if far else (48,8);sides=(12 if hi else 4 if far else 7)
 core=facegrid(N,K,'01 | double pierced face, cast return',True,hi);targs[kind]=core
 for side in (-1,1):
  suff='L' if side==-1 else 'R';N2=80 if hi else 18 if far else 36
  loop=[]
  for k in range(N2):
   a=k*2*pi/N2;co=cos(a);si=sin(a);loop.append(pt(side*(.435+.269*co),.355+.099*si*(.66+.34*abs(si))+.046*co,-.0027))
  sweep('02 | rolled eye rim '+suff,loop,[.00155+.0029*abs(sin(2*pi*k/N2))**.9 for k in range(N2)],sides,'Oxide bronze',True)
  n=46 if hi else 8 if far else 19;arr=[];rs=[]
  for i in range(n):
   t=i/(n-1);u=.035+.950*t;w=.46+.17*sin(pi*t)**.78+.055*t;arr.append(pt(side*u,w,-.004));rs.append(.003+.009*max(0,sin(pi*t))**.56)
  sweep('03 | forked eyebrow '+suff,arr,rs,sides,'Green enamel')
  arr=[];rs=[]
  for i in range(n):
   t=i/(n-1);arr.append(pt(side*(.82-.46*t),.19-.84*t,-.0032));rs.append(.002+.007*sin(pi*t)**.88)
  sweep('04 | carved cheek band '+suff,arr,rs,sides,'Green enamel')
  horn('05 | temple crest '+suff,side,[(.106,.003,.33,.022,.016),(.121,.005,.365,.021,.013),(.143,.006,.382,.015,.010),(.158,.013,.400,.002,.0018)],sides,'Back metal')
  horn('06 | inward crest '+suff,side,[(.068,-.018,.348,.022,.019),(.085,-.018,.385,.018,.012),(.102,-.012,.393,.009,.007),(.106,-.004,.401,.0015,.0014)],sides,'Green enamel')
  # Concentric low brow relief follows the domed forehead, not a row of generic horns.
  n3=32 if hi else 6 if far else 12
  arr=[pt(side*(.08+.66*t),.56+.22*sin(pi*t)**.72+.15*t,-.001) for t in [i/(n3-1) for i in range(n3)]]
  sweep('07a | eyebrow overfold '+suff,arr,[.0014+.0048*sin(pi*i/(n3-1))**.8 for i in range(n3)],sides,'Green enamel')
  if not far:
   arr=[pt(side*(.305+.385*t),.79+.096*sin(pi*t)-.06*t,-.0025) for t in [i/(n3-1) for i in range(n3)]]
   sweep('07b | cast crest incision '+suff,arr,.0022,sides,'Oxide bronze')
  if not far:
   arr=[pt(side*(.14+.44*t),-.30-.06*sin(pi*t),-.004) for t in [i/(n-1) for i in range(n)]]
   sweep('07 | fine cheek cut '+suff,arr,.0023,sides,'Oxide bronze')
 n=31 if hi else 7 if far else 13
 arr=[pt(-.49+.98*i/(n-1),-.54+.027*cos(2*pi*i/(n-1)),-.006) for i in range(n)]
 sweep('08 | heavy mouth seam',arr,[.0025+.0045*sin(pi*i/(n-1)) for i in range(n)],sides,'Back metal')
 arr=[pt(-.40+.8*i/(n-1),-.68+.065*(2*i/(n-1)-1)**2,-.002) for i in range(n)]
 sweep('09 | lower lip',arr,[.002+.0045*sin(pi*i/(n-1)) for i in range(n)],sides,'Warm lip')
 # Lower stand preserves the exact 2.23 x 1.07 x .78m physical obstacle.
 seg=8 if hi else 1 if far else 3
 block('10 | recessed toe', (0,0,.030),(2.16,1.00,.060),.005,seg,'Rebate')
 block('11 | graphite counter', (0,0,.401),(2.23,1.07,.682),.013,seg,'Graphite')
 block('12 | reveal', (0,0,.751),(2.20,1.04,.018),.003,seg,'Rebate')
 block('13 | top lip', (0,0,.770),(2.23,1.07,.020),.004,seg,'Graphite')
 block('14 | narrow riser',(-.08,0,1.009),(.53,.50,.458),.007,seg,'Graphite')
 block('15 | riser crown',(-.08,0,1.249),(.526,.496,.022),.003,seg,'Rebate')
 # A real hidden two-tine rear yoke joins the perforated shell to the riser, visible in profile/back view.
 for sg in (-1,1):
  p1=Vector((-.08+sg*.034,-.067,1.251));p2=Vector((-.08+sg*.034,-.05,1.300));p3=shape(sg*.37,-.49,False)+Vector((.0,.006,.0))
  sweep('15b | rear conservation yoke '+str(sg),[p1,p2,p3],.0038,max(4,sides),'Back metal')
 # plaque is outside the mask assembly's physics shell, never an added blocker
 block('16 | label plinth',(.79,-.050,.789),(.171,.096,.018),.002,seg,'Rebate')
 o=block('17 | sloped inventory label',(.79,-.050,.843),(.168,.011,.114),.003,seg,'Label');o.rotation_euler.x=-.21
 ss[kind]=st.copy();return col
for kind in ('SCULPT','LOD0','LOD1'):build(kind)
# Bake only the matched face surface. The back and fittings deliberately use their own materials, not this chart.
for a in ss.values():
 for ob in a:ob.hide_render=True
lv='Baking';col=bpy.data.collections.new('TEMP bake');s.collection.children.link(col);st=[]
hi=facegrid(160,36,'Relief source',False,True);lo=facegrid(48,8,'Relief target',False,False)
for ob in (lo,hi):
 # open surface recalculation may leave either sign in Blender; normalize the front toward facing -Y
 me=ob.data;avg=sum(q.normal.y*q.area for q in me.polygons)
 if avg>0:me.flip_normals()
bmat=material('Bake receiver','708075',.5,.1);lo.data.materials[0]=bmat
im=bpy.data.images.new('M15 Face tangent normal',width=512,height=512,alpha=False);im.colorspace_settings.name='Non-Color'
nd=bmat.node_tree.nodes.new('ShaderNodeTexImage');nd.image=im;bmat.node_tree.nodes.active=nd
s.render.engine='CYCLES';s.cycles.samples=4;s.render.bake.use_selected_to_active=True;s.render.bake.cage_extrusion=.0035;s.render.bake.max_ray_distance=.010;s.render.bake.margin=8
bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT');im.filepath_raw=str(S/'Face_Normal.png');im.file_format='PNG';im.save();im.pack()
for o in (lo,hi):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(col)
facemat=mat['PIGMENT'].copy();facemat.name='Paint over cast relief (mobile)';N=facemat.node_tree.nodes;tx=N.new('ShaderNodeTexImage');tx.image=im;nm=N.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.72;facemat.node_tree.links.new(tx.outputs['Color'],nm.inputs['Color']);facemat.node_tree.links.new(nm.outputs['Normal'],N.get('Principled BSDF').inputs['Normal'])
for kind,a in ss.items():
 for ob in a:ob.hide_render=kind!='SCULPT'
 targs[kind].data.materials[0]=mat['PIGMENT'] if kind=='SCULPT' else facemat
 for o in a:
  if o.name.split(' |')[0].isdigit():o.name=kind+' '+o.name
def triangles(ob):return sum(len(p.vertices)-2 for p in ob.data.polygons)
for k,a in ss.items():
 coords=[o.matrix_world@Vector(v.co) for o in a for v in o.data.vertices]
 TR[k]={'components':len(a),'triangles':sum(triangles(o) for o in a),'bbox':[list(min(v[i] for v in coords) for i in range(3)),list(max(v[i] for v in coords) for i in range(3))]}
for k in ('LOD0','LOD1'):bpy.data.collections[k].hide_viewport=True;bpy.data.collections[k].hide_render=True
bpy.ops.object.select_all(action='DESELECT');s.name='M15 Bronze lacquer | high plus game LODs';bpy.ops.wm.save_as_mainfile(filepath=str(S/'M15_BronzeMask_Master.blend'),compress=True)
for k in ('LOD0','LOD1'):
 c=bpy.data.collections[k];c.hide_viewport=False;c.hide_render=False
 for ob in ss[k]:ob.hide_render=False
 bpy.ops.object.select_all(action='DESELECT')
 for ob in ss[k]:ob.select_set(True)
 bpy.context.view_layer.objects.active=targs[k];bpy.ops.object.join();ob=bpy.context.object
 # origin at bench center/floor; otherwise Godot's distance switch would use the exhibition hall origin.
 bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');ob.name='M15_Exhibit_'+k
 # exporter tangent requirement: supply planar UV deterministically to fittings that use plain PBR
 if not ob.data.uv_layers:ob.data.uv_layers.new(name='Face_chart')
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update();ob.data.calc_loop_triangles()
 bpy.ops.export_scene.gltf(filepath=str(GAME/(ob.name+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_tangents=True,export_yup=True,export_animations=False)
 c.hide_viewport=True;c.hide_render=True
(PROOF/'mesh_stats.json').write_text(json.dumps(TR,indent=2));print('HIGH_MUSEUM',TR)
