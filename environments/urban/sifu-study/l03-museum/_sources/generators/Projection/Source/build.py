"""M05 gallery tension screen and slatted viewing bench. Avatar-scale measurements from frozen project, not original game measurements."""
import bpy,bmesh,math,json
from math import pi,cos,sin,exp
from mathutils import Vector
from pathlib import Path
S=Path(__file__).resolve().parent;P=S.parent;R=P.parent;G=R/'Godot/HP03';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
def cv(x):
 a=x/255;return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
def m(n,co,rough,metal=0):
 a=bpy.data.materials.new(n);a.use_nodes=True;a.diffuse_color=tuple(cv(v) for v in co)+(1,);b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=a.diffuse_color;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return a
mats=[m('museum black anodized frame',(34,45,47),.49,.33),m('narrow frame bevel',(84,98,96),.48,.36),m('charcoal rear casting',(52,61,61),.68,.17),m('canvas reverse',(64,76,64),.88),m('museum woven projection',(189,199,148),.95),m('smoked ash / seat',(84,90,78),.62),m('edge-worn ash',(98,102,88),.57),m('muted steel return',(99,105,95),.54,.32),m('rubber glides',(36,42,39),.84)]
im=bpy.data.images.load(str(S/'Projection_original.png'));im.pack();a=mats[4];nt=a.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;tex.extension='EXTEND';b=nt.nodes.get('Principled BSDF');nt.links.new(tex.outputs['Color'],b.inputs['Base Color']);nt.links.new(tex.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.68
ss={};col=None;k='';group='';objs=None
def add(n,v,f,mi,uv=None):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(k+' | '+n,me);col.objects.link(o)
 used=sorted(set(mi))
 for q in used:me.materials.append(mats[q])
 for p in me.polygons:p.material_index=used.index(mi[p.index])
 if uv:
  l=me.uv_layers.new(name='paint')
  for p in me.polygons:
   for e in p.loop_indices:l.data[e].uv=uv[me.loops[e].vertex_index]
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 o['family']=group;o['no_physics']=True;objs.append(o);return o
def block(n,pt,dims,r,segments,mi,rot=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pt);o=bpy.context.object;o.name=k+' | '+n
 for c in tuple(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mats[mi])
 if r:
  mod=o.modifiers.new('rounded joints','BEVEL');mod.width=r;mod.segments=segments;bpy.ops.object.modifier_apply(modifier=mod.name);mod=o.modifiers.new('weighted planes','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier=mod.name)
 if rot:o.rotation_euler=rot
 o['family']=group;o['no_physics']=True;objs.append(o);return o
def ring(rt):
 # intermediate cross-section rings carry true mitres and a slightly inset textile edge. Local front=-Y.
 V=[];F=[];M=[];zc=2.670
 profiles=[(3.746,1.729,.078,.055,2),(3.750,1.730,.060,.055,0),(3.750,1.730,-.027,.055,0),(3.739,1.717,-.082,.049,1),(3.715,1.696,-.091,.046,0),(3.675,1.659,-.105,.041,0),(3.650,1.633,-.118,.035,1),(3.608,1.603,-.119,.032,0),(3.611,1.598,.03,.03,2)]
 for hx,hz,y,rad,_ in profiles:
  for ix,(x,z,t0) in enumerate([(hx-rad,hz-rad,0),(-hx+rad,hz-rad,pi/2),(-hx+rad,-hz+rad,pi),(hx-rad,-hz+rad,3*pi/2)]):
   for j in range(rt+1):
    t=t0+j*(pi/2)/rt;V.append((x+rad*cos(t),y,zc-.035*min(1,max(0,(3.746-hx)/.115))+z+rad*sin(t)))
 L=4*(rt+1)
 for i in range(len(profiles)):
  ni=(i+1)%len(profiles)
  for j in range(L):
   h=(j+1)%L;F.append([i*L+j,ni*L+j,ni*L+h,i*L+h]);M.append(profiles[ni][4])
 return add('01 • tension frame / closed hollow rim',V,F,M)
def cloth(nx,nz,mode):
 V=[];F=[];M=[];UV=[];L=(nx+1)*(nz+1)
 for dep in (0,1):
  for i in range(nx+1):
   for j in range(nz+1):
    u=i/nx;v=j/nz;xx=(u-.5)*7.25;zz=1.02+v*3.23;d=min(u,1-u,v,1-v)
    # Real, very low-amplitude rear deflection and localized edge tension. No screen-space warps.
    bowed=.006*(max(0,sin(pi*u)*sin(pi*v))**.8)
    if mode=='SCULPT':bowed+=.0011*exp(-d*50)*sin(u*pi*57+v*pi*39)
    V.append((xx,-.109+bowed+dep*.007,zz));UV.append((u,v))
 for dep in (0,1):
  for i in range(nx):
   for j in range(nz):
    a=dep*L+i*(nz+1)+j;b=a+nz+1;F += [(a,b,b+1),(a,b+1,a+1)];M += [4 if dep==0 else 3]*2
 loop=list(range(nz+1))+[i*(nz+1)+nz for i in range(1,nx+1)]+[nx*(nz+1)+j for j in range(nz-1,-1,-1)]+[i*(nz+1) for i in range(nx-1,0,-1)]
 for j,a in enumerate(loop):
  b=loop[(j+1)%len(loop)];F.append((a,b,b+L,a+L));M.append(3)
 return add('02 • tensioned screen / luminous front only',V,F,M,UV)
def stats(a):return {'parts':len(a),'tris':sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in a)}
res={}
for k in ('SCULPT','LOD0','LOD1'):
 high=k=='SCULPT';near=k=='LOD0';seg=8 if high else 3 if near else 1
 for group in ('Screen','Bench'):
  col=bpy.data.collections.new(k+' '+group);s.collection.children.link(col);objs=[]
  if group=='Screen':
   ring(20 if high else 6 if near else 2);cloth(124 if high else 27 if near else 9,58 if high else 13 if near else 5,k)
   # Two rear rails and wall clips transfer the frame to the wall, never standing in the passage.
   for z in [1.20,4.06]:block('03 • rear folded rail',(0,.060,z),(7.12,.048,.077),.009,seg,2)
   if high or near:
    for x in [-3.29,-1.64,0,1.64,3.29]:
     for z in [1.16,4.09]:block('04 • back spring tab',(x,.057,z),(.089,.064,.155),.010,seg,7)
   if high:
    for x in [-3.2,-2.4,-1.6,-.8,0,.8,1.6,2.4,3.2]:
     for z in [1.081,4.245]:block('05 • inner return clamp',(x,.008,z),(.062,.031,.039),.004,seg,7)
  else:
   # Keep the overall top at 0.485 and front/back extents locked to the frozen bench collision slab.
   if high or near:
    for j in range(3):
     y=-.170+j*.170;block('11 • long smoked-ash slat',(0,y,.435),(5.35,.166,.100),.014,seg,5)
   else:block('11 • single far seat silhouette',(0,0,.435),(5.35,.506,.100),.014,1,5)
   block('12 • recessed stretcher',(0,.014,.296),(4.46,.072,.104),.008,seg,2)
   for x in [-2.14,2.14]:
    for y in [-.147,.147]:
     block('13 • steel trestle upright',(x,y,.214),(.096,.067,.356),.009,seg,2);block('14 • low glide',(x,y,.016),(.100,.078,.032),.004,seg,8)
    block('15 • continuous foot return',(x,0,.039),(.100,.408,.053),.008,seg,7);block('16 • saddle below seat',(x,0,.371),(.129,.455,.032),.005,seg,7)
    if high or near:
     for yy in [-.151,.151]:block('17 • bracket gusset',(x+.004,yy,.332),(.118,.045,.050),.006,seg,7)
   if high or near:
    for x in [-.72,.72]:block('18 • underside cross batten',(x,0,.37),(.070,.401,.032),.004,seg,6)
  ss[(k,group)]=list(objs);res[k+' '+group]=stats(objs)
# Master shows both independent assets at actual relative distance, never piles the screen on the bench.
for (k,g),obs in ss.items():
 for ob in obs:ob['asset_local_origin']=[0.,0.,0.];ob.location +=Vector((-.25,-2.50,0)) if g=='Bench' else Vector((0.,0.,0.))
 c=bpy.data.collections[k+' '+g];c.hide_render=k!='SCULPT';c.hide_viewport=k!='SCULPT'
s.name='M05 | projection screen and museum bench';bpy.ops.wm.save_as_mainfile(filepath=str(S/'M05_ProjectionHall_Master.blend'),compress=True)
for (k,g),obs in ss.items():
 if k=='SCULPT':continue
 c=bpy.data.collections[k+' '+g];c.hide_render=False;c.hide_viewport=False;bpy.ops.object.select_all(action='DESELECT')
 for o in obs:
  if g=='Bench':o.location-=Vector((-.25,-2.50,0))
  o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();ob=bpy.context.object;ob.name='M05_'+g+'_'+k;s.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
 bpy.ops.export_scene.gltf(filepath=str(G/(ob.name+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_animations=False,export_yup=True);c.hide_viewport=True;c.hide_render=True
(P/'Proof/mesh.json').write_text(json.dumps(res,indent=2));print('PROJECTION_SOURCE',res)
