"""Independent curved stone beds, keyed to fixed 4.03/3.71/3.37m colliders. No made-up railings or ornament."""
import bpy,math,json,bmesh
from pathlib import Path
from mathutils import Vector
from math import pi,cos,sin
S=Path(__file__).resolve().parent;P=S.parent;R=P.parent;s=bpy.context.scene;bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
def srgb(v):
 z=v/255;return z/12.92 if z<.04045 else ((z+.055)/1.055)**2.4
def m(n,rgb,rough):
 a=bpy.data.materials.new(n);a.diffuse_color=tuple(srgb(v) for v in rgb)+(1,);a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=a.diffuse_color;b.inputs['Roughness'].default_value=rough;return a
bas=m('Pale cut limestone',(231,231,221),.73);hi=m('Honed nose',(238,239,231),.64);dry=m('Vertical cut',(140,149,153),.75);shadow=m('Recessed kerf',(122,132,137),.79);wet=m('Inner wetted stone',(177,188,185),.43);mt=[bas,hi,dry,shadow,wet]
im=bpy.data.images.load(str(S/'Limestone.png'));im.pack();tx=bas.node_tree.nodes.new('ShaderNodeTexImage');tx.image=im;bs=bas.node_tree.nodes['Principled BSDF'];bas.node_tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
ss={};metrics={}
def seg(co,st,idx,n,Ri,Ro,Z0,Z1,kind):
 # Cross-section: broad horizontal tread, round physical nose, deep reveal, inset upright and underside.
 high=kind=='SCULPT';near=kind=='LOD0';nf=18 if high else 4 if near else 3;nt=7 if high else 3 if near else 1;ns=25 if high else 6 if near else 3
 prof=[(Ri,Z1,0)];topend=Ro-.022
 for i in range(1,nf+1):prof.append((Ri+(topend-Ri)*i/nf,Z1,0))
 for i in range(1,nt+1):
  t=pi*.5*i/nt;prof.append((topend+.022*sin(t),Z1-.017+.017*cos(t),1))
 prof += [(Ro,Z1-.026,1),(Ro-.004,Z1-.031,1),(Ro-.032,Z1-.032,3),(Ro-.034,Z1-.043,3),(Ro-.028,Z1-.048,3)]
 for i in range(1,(5 if high else 2)+1):
  f=i/(5 if high else 2);prof.append((Ro-.028-.002*f,(Z1-.048)*(1-f)+(Z0+.007)*f,2))
 prof += [(Ro-.035,Z0,2),(Ri,Z0,2)]
 V=[];UV=[];F=[];M=[]
 phase=[.035,.229,.096][st];gap=(.00165 if st==2 else .0019)/Ro
 for i in range(ns+1):
  a=2*pi*(idx+i/ns)/n+phase+gap*(1-2*i/ns)
  for j,(rad,ht,mi) in enumerate(prof):
   # Controlled millimetric nibbling of finished edges on sculpt; never vary maxima of the tread.
   edge=((1.-abs(i/ns-.50)*2)**2)*max(0.,1.-abs(rad-(Ro-.010))/.030)
   r=rad-(.00038+.00022*sin(i*.63+idx))*edge if high else rad
   u,v=r*cos(a),r*sin(a);V.append((u,v,ht));UV.append((u/4.15+st*.26,v/4.15+st*.15))
 D=len(prof)
 for i in range(ns):
  for j in range(D):
   q=(j+1)%D;a=i*D+j;b=(i+1)*D+j;c=(i+1)*D+q;d=i*D+q;F += [(a,b,c),(a,c,d)]
   role=prof[q][2] if q else 2
   if st==2 and j<int(nf*.34) and role==0:role=4
   M += [role,role]
 # Explicit triangulation by the polygon tessellator avoids a hidden internal fan crossing the deep kerf.
 from mathutils.geometry import tessellate_polygon
 for row in [0,ns]:
  co2=[Vector((r,h,0)) for r,h,_ in prof]
  triangles=tessellate_polygon([co2])
  for tri in triangles:F.append(tuple(row*D+i for i in tri));M.append(3)
 name=f"{kind} • {st+1:02d}.{idx+1:02d} • curved tread";me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(name,me);co.objects.link(o)
 for a in mt:me.materials.append(a)
 uvs=me.uv_layers.new(name='stone_metre')
 for p in me.polygons:
  p.material_index=M[p.index]
  for l in p.loop_indices:uvs.data[l].uv=UV[me.loops[l].vertex_index]
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 o['ring']=st+1;o['stave']=idx+1;o['no_new_collision']=True;return o
def far_band(co,st,np,ri,ro,zb,zt):
 # Far representation welds the circumferential run: no minute joints or stacked transparency at a distance.
 V=[];F=[];M=[];profile=[(ri,zt,0),(ro-.024,zt,0),(ro,zt-.014,1),(ro,zt-.028,1),(ro-.029,zt-.045,3),(ro-.029,zb,2),(ri,zb,2)]
 for i in range(np):
  a=i/np*2*pi
  for rad,z,_ in profile:V.append((rad*cos(a),rad*sin(a),z))
 for i in range(np):
  ni=(i+1)%np
  for j in range(len(profile)):
   nj=(j+1)%len(profile);d=len(profile);a=i*d+j;b=ni*d+j;c=ni*d+nj;e=i*d+nj;F.extend([(a,b,c),(a,c,e)]);M.extend([profile[nj][2] if nj else 2]*2)
 name='LOD1 • contiguous stone band '+str(st+1);me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);co.objects.link(ob)
 for m0 in mt:me.materials.append(m0)
 uv=me.uv_layers.new(name='stone_metre')
 for i,p in enumerate(me.polygons):
  p.material_index=M[i]
  for l in p.loop_indices:
   x,y,z=V[me.loops[l].vertex_index];uv.data[l].uv=(x/4.15+st*.26,y/4.15+st*.15)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update();return ob
for k in ['SCULPT','LOD0','LOD1']:
 co=bpy.data.collections.new(k);s.collection.children.link(co);ob=[]
 for st,(n,ri,ro,z0,z1) in enumerate([(19,3.68,4.03,-.003,.12),(17,3.34,3.71,.112,.235),(15,2.24,3.37,.227,.35)]):
  if k=='LOD1':ob.append(far_band(co,st,[62,58,52][st],ri,ro,z0,z1))
  else:
   for idx in range(n):ob.append(seg(co,st,idx,n,ri,ro,z0,z1,k))
 # Physical sealed sub-water cap uses exactly the old top height; the transparent ART4 water is untouched.
 bpy.ops.mesh.primitive_cylinder_add(vertices=140 if k=='SCULPT' else 84 if k=='LOD0' else 42,radius=2.245,depth=.123,location=(0,0,.2885));cap=bpy.context.object;cap.name=k+' • inner cap beneath water'
 for c in tuple(cap.users_collection):c.objects.unlink(cap)
 co.objects.link(cap);cap.data.materials.append(wet);ob.append(cap);ss[k]=ob
 metrics[k]={'parts':len(ob),'triangles':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in ob),'width_depth_max_m':[8.06,8.06],'lowest_to_highest_m':[-.003,.35],'radii_m':[4.03,3.71,3.37]}
for k in ('LOD0','LOD1'):bpy.data.collections[k].hide_render=True;bpy.data.collections[k].hide_viewport=True
s.name='M02 | Three bands of honed stone';bpy.ops.wm.save_as_mainfile(filepath=str(S/'M02_TieredCourt_Master.blend'),compress=True)
for k in ('LOD0','LOD1'):
 co=bpy.data.collections[k];co.hide_viewport=False;co.hide_render=False;bpy.ops.object.select_all(action='DESELECT')
 for o in ss[k]:o.select_set(True)
 bpy.context.view_layer.objects.active=ss[k][0];bpy.ops.object.join();o=bpy.context.object;o.name='M02_Court_'+k;s.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
 bpy.ops.export_scene.gltf(filepath=str(R/'Godot/HP02'/(o.name+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,export_animations=False)
 co.hide_viewport=True;co.hide_render=True
(P/'Proof/mesh.json').write_text(json.dumps(metrics,indent=2));print('STONE',metrics)
