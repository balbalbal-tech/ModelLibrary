"""HD02 original kitchen-service shrine, editable solids, metres. No game geometry or pixels used."""
import bpy,bmesh,math,sys,json
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
r=Path(__file__).resolve().parents[1];out=r/'GameModels';out.mkdir(exist_ok=True);sc=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
parts={};cur='HI';objs=[];M={}
def mat(key,albedo,rough,metal=0):
 m=bpy.data.materials.new(key);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*albedo,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;m.diffuse_color=(*albedo,1)
 M[key]=m
mat('Oiled walnut',(.177,.076,.043),.63);mat('Dark joinery',(.050,.028,.026),.72);mat('Tarnished brass',(.39,.306,.173),.37,.58);mat('Glazed dark bowl',(.16,.13,.095),.29,.13);mat('Buff table linen',(.55,.44,.32),.88);mat('Celadon temple stone',(.071,.235,.126),.35,.15);mat('Jade highlights',(.205,.38,.211),.32,.09);mat('Steel grey',(.285,.303,.278),.37,.6);mat('Ceramic rim slip',(.24,.22,.16),.29,.075)
# Tiled original pigment plus plausible roughness. In asset camera distances use broad grain, not photo textures.
import numpy as np
sz=256;yp,xp=np.mgrid[0:sz,0:sz];X=xp/sz;Y=yp/sz
for name,hex0,mode in [('Oiled walnut','70503e','grain'),('Dark joinery','403630','grain'),('Buff table linen','b3a48f','linen'),('Celadon temple stone','31664b','glaze'),('Jade highlights','728957','glaze'),('Glazed dark bowl','6d6254','dish')]:
 mm=M[name];nn=mm.node_tree;bs=nn.nodes.get('Principled BSDF')
 if mode=='grain':field=3.4*np.sin(2*pi*(Y*6+X*.19+np.sin(X*2*pi)*.25))+2.8*np.sin(2*pi*(Y*18+.35*np.sin(2*pi*X)));field+=3.4*np.cos(2*pi*(Y+X))
 elif mode=='linen':field=1.7*np.sin(2*pi*X*32)*np.cos(2*pi*Y*32)+2.*np.sin(2*pi*(X+Y))
 elif mode=='glaze':field=6.3*np.sin(2*pi*(X+Y+.25*np.sin(2*pi*X)))+2.5*np.cos(2*pi*(X*4-Y*2))
 else:field=2.6*np.cos(2*pi*(2*X+Y))+1.8*np.sin(2*pi*(3*Y-2*X))
 base=np.array(tuple(bytes.fromhex(hex0)),dtype='float32');pix=np.ones((sz,sz,4),dtype='float32');pix[:,:,:3]=np.clip((base[None,None,:]+field[:,:,None])/255,0,1)
 im=bpy.data.images.new(name+' / original pigment',sz,sz,alpha=False);im.colorspace_settings.name='sRGB';im.pixels.foreach_set(pix.ravel());im.filepath_raw=str(out/(name.replace(' ','_')+'_BaseColor.png'));im.file_format='PNG';im.save();im.pack()
 tex=nn.nodes.new('ShaderNodeTexImage');tex.image=im;nn.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
def mesh(n,v,f,tag,smooth=False):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(n,me);co.objects.link(ob);me.materials.append(M[tag]);objs.append(ob)
 for poly in me.polygons:poly.use_smooth=smooth
 return ob
def piece(n,v,f,tag):
 ob=mesh(n,v,f,tag);return ob
def box(n,x,y,z,w,d,h,tag,bv=.0,rz=0):
 vv=[(x+ax*w/2*cos(rz)-ay*d/2*sin(rz),y+ax*w/2*sin(rz)+ay*d/2*cos(rz),z+az*h) for az in (0,1) for ay in (-1,1) for ax in (-1,1)]
 o=piece(n,vv,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],tag)
 if bv>0 and cur!="LOD2" and (cur!="LOD1" or n in ["High edge countertop","Folded cotton napkin","Jade foot","Slip bevel cap"]):
  mod=o.modifiers.new('Edge break','BEVEL');mod.width=bv;mod.segments=qual[0];mod.limit_method='ANGLE';mod.harden_normals=True;md=o.modifiers.new('Corner normals','WEIGHTED_NORMAL')
 return o
def lathe(n,x,y,z,profile,tag,segments=None):
 nseg=segments or qual[1];v=[];f=[];rings=[]
 for rr,hh in profile:
  if rr==0:rings.append([len(v)]);v.append((x,y,z+hh))
  else:
   rings.append(list(range(len(v),len(v)+nseg)));v.extend([(x+rr*cos(k*2*pi/nseg),y+rr*sin(k*2*pi/nseg),z+hh) for k in range(nseg)])
 for a,b in zip(rings,rings[1:]):
  for i in range(nseg):
   if len(a)==1:f.append([a[0],b[(i+1)%nseg],b[i]])
   elif len(b)==1:f.append([a[i],a[(i+1)%nseg],b[0]])
   else:f.append([a[i],a[(i+1)%nseg],b[(i+1)%nseg],b[i]])
 ob=mesh(n,v,f,tag,True)
 if n in ('Nested stoneware dish','Compact stacked dish profile'):
  ob.data.materials.append(M['Ceramic rim slip']);maxr=max(d for d,h in profile)
  for poly in ob.data.polygons:
   rad=[math.hypot(ob.data.vertices[ii].co.x-x,ob.data.vertices[ii].co.y-y) for ii in poly.vertices]
   if min(rad)>maxr*.925 and poly.normal.z>.01:poly.material_index=1
 return ob
def sweep(n,points,tag,N=None):
 seg=N or qual[2];v=[];f=[]
 for j,(x,y,z,w,d) in enumerate(points):
  dr=Vector(points[min(j+1,len(points)-1)][:3])-Vector(points[max(0,j-1)][:3]);dr.normalize();u=Vector((0,1,0)).cross(dr)
  if u.length<.01:u=Vector((1,0,0)).cross(dr)
  u.normalize();v2=dr.cross(u).normalized()
  for k in range(seg):
   a=2*pi*k/seg;v.append(tuple(Vector((x,y,z))+u*w*cos(a)+v2*d*sin(a)))
 for j in range(len(points)-1):
  for k in range(seg):
   a=j*seg+k;b=j*seg+(k+1)%seg;f.append([a,b,b+seg,a+seg])
 f.extend([list(reversed(range(seg))),list(range(len(v)-seg,len(v)))])
 return mesh(n,v,f,tag,True)
def form():
 # Back and sides; under-counter cutlery niche is a real open space, not a painted black rectangle.
 for ordinal,xc in enumerate([-.77,.77]):
  box('Recessed ground plinth',xc,.015,.00,1.45,.66,.105,'Dark joinery',.009)
  box('Frame back',xc,.325,.105,1.50,.075,.83,'Oiled walnut',.012)
  for side in [-1,1]:
   xx=xc+side*.746;box('Side stile, cabinet',xx,0,.099,.048,.758,.85,'Oiled walnut',.009)
  box('Lower shelf',xc,0,.113,1.47,.72,.055,'Dark joinery',.005)
  box('Spoon recess / solid floor',xc,-.005,.634,1.47,.70,.046,'Dark joinery',.007)
  box('High edge countertop',xc,0,.875,1.52,.79,.080,'Oiled walnut',.018)
  for j in [-1,1]:
   xx=xc+j*.362
   box('Base cabinet door',xx,-.348,.147,.703,.062,.48,'Oiled walnut',.012)
   for sg in [-1,1]:box('Handle socket',xx+.105*sg,-.395,.488,.027,.048,.020,'Tarnished brass',.004)
   box('Rounded pull',xx,-.423,.486,.237,.023,.027,'Tarnished brass',.008)
  box('Rear splash edge',xc,.345,.947,1.52,.061,.182,'Oiled walnut',.016)
  for xx in [-.55,-.21,.16,.52]:
   inner=xc+xx;box('Cutlery well divider',inner,0,.679,.027,.68,.183,'Dark joinery',.005)
   if cur!='LOD2':
    for f in range(2 if cur=='HI' else 1):
     ux=inner+.080+f*.074;box('Serving spoon handle',ux,-.075,.679,.014,.31,.013,'Steel grey',.004,(-1)**f*.055)
     ob=lathe('Spoon bowl',ux,.099,.69,[(0,0),(.027,0),(.041,.010),(.043,.018),(.036,.019),(.017,.005),(0,.005)],'Steel grey',16 if cur=='HI' else 10)
 # Three groups of stacked plates. Lathed porcelain surfaces have a thin but actual inside and resting foot; no cylinder tops.
 for j,(x,y,size) in enumerate([(-1.24,.02,.175),(-.84,-.095,.188),(-.47,.04,.159)]):
  if cur=='HI':
   for k in range([5,4,5][j] if cur!='LOD2' else 3):
    zz=.953+k*(.028 if cur!='LOD2' else .044)
    lathe('Nested stoneware dish',x,y,zz,[(0,0),(.042,0),(.070,.01),(size*.90,.040),(size,.055),(size-.001,.066),(size*.93,.068),(size*.76,.040),(.054,.016),(0,.016)],'Glazed dark bowl')
  else:
   count=5 if cur=='LOD0' else 4 if cur=='LOD1' else 3;step=.126/count
   profile=[(0,0),(.071,0),(size*.81,.024)]
   for k in range(count):profile.extend([(size*.88,.025+k*step),(size,.033+k*step),(size*.94,.039+k*step)])
   profile.extend([(size*.76,.040+(count-1)*step),(.055,.016+(count-1)*step),(0,.016+(count-1)*step)])
   lathe('Compact stacked dish profile',x,y,.953,profile,'Glazed dark bowl')
 # Stacks of slightly skewed folded cloths; front edges compress and tuck. Lower LOD retains stack mass.
 for j,(x,y) in enumerate([(.11,.17),(.53,.17),(1.05,.14),(1.19,-.11)]):
  for layer in range(5 if cur=='HI' else 3 if cur=='LOD0' else 2):
   c=5 if cur=='HI' else 3 if cur=='LOD0' else 2;hh=.032*5/c
   bx=x+.009*sin(layer*1.8+j);by=y+.009*cos(layer+j)
   box('Folded cotton napkin',bx,by,.955+layer*hh,.305-.009*(layer%2),.188,hh*.91,'Buff table linen',.009,rz=.024*sin(layer*3+j))
 # Two wall-mounted boards; behind the counter rather than over walkable paths.
 for shelf,z in enumerate([1.57,1.98]):
  for j,xc in enumerate([-.77,.77]):
   box('Wall display shelf',xc,.206,z,1.44,.36,.055,'Oiled walnut',.012)
   for sg in [-1,1]:box('Undershelf return',xc+sg*.49,.29,z-.12,.067,.14,.13,'Dark joinery',.006)
 for x,y,z in [(-1.12,.23,1.628),(.64,.23,2.036)]:
  lathe('Quiet tea crock',x,y,z,[(0,0),(.065,0),(.085,.015),(.094,.096),(.082,.14),(.060,.145),(.054,.139),(.064,.105),(.065,.036),(0,.036)],'Glazed dark bowl')
 # Original jade votive: a coiled, S-rising silhouette, open negative spaces, simple carved wedge head.
 x=.61;y=-.156;z=.958
 box('Jade foot',x,y,z,.242,.205,.051,'Dark joinery',.011);box('Tablet mounting stone',x,y,z+.05,.215,.181,.118,'Celadon temple stone',.012)
 box('Slip bevel cap',x,y,z+.163,.235,.196,.024,'Jade highlights',.006)
 path=[(-.047,.015,.185,.048,.045),(-.088,.012,.208,.049,.041),(-.109,.014,.252,.040,.035),(-.083,.018,.289,.039,.031),(-.030,.03,.303,.032,.029),(.022,.039,.300,.037,.031),(.065,.051,.337,.043,.031),(.060,.058,.39,.041,.030),(.028,.043,.424,.041,.035),(-.009,.021,.441,.036,.034),(-.055,.005,.427,.038,.045),(-.081,-.014,.407,.036,.041)]
 def dense(src,mul):
  vs=[] 
  for a,b in zip(src,src[1:]):
   for n in range(mul):
    f=n/mul;vs.append(tuple(a[q]*(1-f)+b[q]*f for q in range(5)))
  vs.append(src[-1]);return vs
 sweep('Coiled talisman / carved neck',[(x+dx,y+dy,z+dz,w,d) for dx,dy,dz,w,d in dense(path,2 if cur=='HI' else 1)],'Celadon temple stone')
 sweep('Raised brow and squared muzzle',[(x-.044,y+.005,z+.43,.042,.039),(x-.070,y-.026,z+.427,.045,.041),(x-.088,y-.058,z+.420,.032,.028),(x-.122,y-.067,z+.414,.018,.015)],'Jade highlights')
 sweep('Undercut dragon lower jaw',[(x-.059,y-.027,z+.394,.022,.026),(x-.087,y-.040,z+.394,.016,.023),(x-.110,y-.052,z+.399,.009,.014)],'Celadon temple stone')
 sweep('Raised dorsal crest',[(x+.038,y+.042,z+.394,.018,.023),(x+.021,y+.055,z+.449,.015,.019),(x-.004,y+.052,z+.458,.007,.011)],'Jade highlights')
 # A low curled tail braces the votive against its square plinth and separates the lower loop from its neck.
 sweep('Curled root at foot of votive',[(x-.055,y-.008,z+.193,.035,.027),(x-.020,y-.052,z+.204,.030,.022),(x+.024,y-.058,z+.224,.026,.020),(x+.039,y-.045,z+.247,.018,.016),(x+.036,y-.026,z+.260,.010,.010)],'Celadon temple stone')
 for sg in (-1,1):
  sweep('Folded jade horn',[(x-.048+sg*.012,y+.008+sg*.035,z+.437,.020,.018),(x-.009+sg*.016,y+.026+sg*.031,z+.468,.013,.012),(x+.003+sg*.021,y+.052+sg*.029,z+.483,.003,.003)],'Celadon temple stone',max(6,qual[2]//2))
sums={}
for cur,qual in [('HI',(5,100,32)),('LOD0',(1,28,14)),('LOD1',(1,18,9)),('LOD2',(1,12,6))]:
 co=bpy.data.collections.new(cur);sc.collection.children.link(co);objs=[];form()
 dep=bpy.context.evaluated_depsgraph_get()
 for o in objs:
  if o.modifiers:
   evalo=o.evaluated_get(dep);me=bpy.data.meshes.new_from_object(evalo,preserve_all_data_layers=True,depsgraph=dep);o.modifiers.clear();o.data=me
  # Each mesh part has physically meter-scaled planar UVs; there is no detail hidden in an anonymous asset download.
  mesh0=o.data;uv=mesh0.uv_layers.new(name='PlanarMetres') if not mesh0.uv_layers else mesh0.uv_layers.active
  for pp in mesh0.polygons:
   aa=max(range(3),key=lambda j:abs(pp.normal[j]));s,t=(1,2) if aa==0 else (0,2) if aa==1 else (0,1)
   for li in pp.loop_indices:
    v=mesh0.vertices[mesh0.loops[li].vertex_index].co;uv.data[li].uv=(v[s],v[t])
 sums[cur]=sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in objs)
 if cur!='HI':
  bpy.ops.object.select_all(action='DESELECT')
  for o in objs:o.select_set(True)
  bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=cur+' / complete service station'
  bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
  bpy.ops.export_scene.gltf(filepath=str(out/f'KitchenService_{cur}.glb'),use_selection=True,export_tangents=True,export_format='GLB',export_animations=False)
 co.hide_viewport=True;co.hide_render=True
bpy.data.collections['HI'].hide_viewport=False;bpy.data.collections['HI'].hide_render=False;bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(r/'AssetAuthor/ServiceSideboard_Master.blend'),compress=True)
(r/'Proof/geometry_budget.json').write_text(json.dumps(sums,indent=2));print('KITCHEN_ASSET',sums)
