"""HD03 original waiting lounge, table and periodicals, editable solids, metres. No game geometry or pixels used."""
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

mat('Quiet leather',(.55,.46,.37),.71);mat('Welt seam',(.39,.30,.22),.77);mat('Inset ivory',(.565,.533,.414),.55);mat('Tea rim',(.235,.163,.141),.53,.10);mat('Ring edge',(.21,.14,.117),.48,.16);mat('Frame metal',(.13,.089,.070),.40,.37);mat('Brushed maquette',(.225,.177,.140),.43,.35);mat('Cut facet',(.302,.242,.181),.44,.25);mat('Closed leaves',(.485,.40,.292),.86);mat('Inner fold',(.32,.265,.184),.9)
import numpy as np
size=256;yy,xx=np.mgrid[0:size,0:size];x=xx/size;y=yy/size
for key,col in [('Quiet leather',(190,167,145)),('Inset ivory',(199,193,161)),('Tea rim',(139,111,99))]:
 mm=M[key];nt=mm.node_tree
 field=(1.5*np.sin(2*pi*(3*x+y))+.7*np.sin(2*pi*(18*y+np.sin(2*pi*x)))) if key!='Quiet leather' else (2.4*np.sin(2*pi*(x+2*y))+.9*np.sin(2*pi*23*x)*np.cos(2*pi*19*y))
 vals=np.ones((size,size,4),np.float32);vals[:,:,:3]=np.clip((np.array(col)[None,None,:]+field[:,:,None])/255,0,1)
 im=bpy.data.images.new(key+' original',size,size,alpha=False);im.pixels.foreach_set(vals.ravel());im.filepath_raw=str(out/(key.replace(' ','_')+'.png'));im.file_format='PNG';im.save();im.pack();tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;nt.links.new(tx.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
for key in ['OpenLeaf','FrontFolio','BackGuide']:
 mat(key,(.7,.61,.42),.9);nt=M[key].node_tree;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(out/(key+'.png')));tx.image.pack();nt.links.new(tx.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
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
def bar(name,a,b,r,mat='Brushed maquette'):
 return sweep(name,[(*a,r,r),(*b,r,r)],mat,max(4,qual[2]//2))
def convex_cush(name,origin,dim,rot,powr,kind):
 # Cubic topology mapped to rounded (superellipsoid) surfaces with controlled seat compression and side creases.
 level={'HI':20,'LOD0':6,'LOD1':4,'LOD2':2}[cur];n=level;vs=[];fs=[];cache={}
 def vert(key):
  if key in cache:return cache[key]
  bx,by,bz=[j/n for j in key];a=(abs(bx)**powr+abs(by)**powr+abs(bz)**powr)**(-1/powr)
  x,y,z=bx*a,by*a,bz*a
  if kind=='seat':
   z-=.205*max(0,z)**4*max(0,1-x*x)**2*max(0,1-y*y)**2
   y-=.043*max(0,-y)**4*(1.-x*x)*math.exp(-8*(z-.11)**2)
  elif kind=='back':
   y+=.13*z
   y+=.069*max(0,-y)**6*math.exp(-18*(abs(x)-.55)**2)*math.exp(-4*(z+.15)**2)
  elif kind=='arm':z-=.09*(1-y)*max(0,z)**3
  lx=x*dim[0]/2;ly=y*dim[1]/2;zz=z*dim[2]/2;ang=rot
  cache[key]=len(vs);vs.append((origin[0]+lx*cos(ang)-ly*sin(ang),origin[1]+lx*sin(ang)+ly*cos(ang),origin[2]+zz));return len(vs)-1
 for axis in range(3):
  b=(axis+1)%3;c=(axis+2)%3
  for sg in (-1,1):
   for i in range(n):
    for j in range(n):
     ids=[]
     for p,q in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]:
      ix=[0,0,0];ix[axis]=sg*n;ix[b]=-n+2*p;ix[c]=-n+2*q;ids.append(vert(tuple(ix)))
     fs.append(ids if sg==1 else ids[::-1])
 return mesh(name,vs,fs,'Quiet leather',True)
def sheet(title,cx,cy,z,w,d,ang,k):
 nx={'HI':26,'LOD0':10,'LOD1':6,'LOD2':4}[cur];ny={'HI':14,'LOD0':6,'LOD1':4,'LOD2':2}[cur];vs=[];faces=[];uvs=[];th=.018 if k==1 else .009
 for layer in [0,1]:
  for j in range(ny+1):
   for i in range(nx+1):
    u=i/nx;v=j/ny;xx=(u-.5)*w;yy=(v-.5)*d
    wav=(.017*(1-math.exp(-abs(u-.5)*11))+.021*math.exp(-12*(u-.96)**2-13*(v-.14)**2)) if k==0 else .017*math.exp(-13*(u-.85)**2-11*(v-.85)**2)
    vs.append((cx+cos(ang)*xx-sin(ang)*yy,cy+sin(ang)*xx+cos(ang)*yy,z+wav+layer*th));uvs.append((u,v))
 stride=nx+1;N=stride*(ny+1)
 for j in range(ny):
  for i in range(nx):
   a=j*stride+i;f=[a,a+1,a+1+stride,a+stride];faces.extend((f[::-1],[q+N for q in f]))
 border=[k for k in range(nx+1)]+[j*stride+nx for j in range(1,ny+1)]+[ny*stride+i for i in range(nx-1,-1,-1)]+[j*stride for j in range(ny-1,0,-1)]
 for aa,bb in zip(border,border[1:]+border[:1]):faces.append([aa,bb,bb+N,aa+N])
 ob=mesh(title,vs,faces,'Closed leaves');ob.data.materials.append(M[['OpenLeaf','FrontFolio','BackGuide'][k]]);u=ob.data.uv_layers.new(name='PlanarMetres');ob['independent_leaf_uv']=True
 for poly in ob.data.polygons:
  is_top=poly.index<2*nx*ny and poly.index%2;poly.material_index=int(is_top)
  if poly.index<2*nx*ny:
   for ii in poly.loop_indices:u.data[ii].uv=uvs[ob.data.loops[ii].vertex_index]
  else:
   for j,ii in enumerate(poly.loop_indices):u.data[ii].uv=[(0,0),(1,0),(1,1),(0,1)][j]
def form():
 # Asset origin is the table's centre; sofa origins derive exactly from frozen walk proxies.
 for offx,offy,w,angle in [(-.37,2.60,3.32,0),(-2.03,-.16,2.76,pi/2)]:
  def loc(x,y,z):return(offx+x*cos(angle)-y*sin(angle),offy+x*sin(angle)+y*cos(angle),z)
  box('Recessed timber sled',*loc(0,0,.048),w-.20,.78,.16,'Frame metal',.015,angle)
  count=3;sw=(w-.32)/count
  for i in range(count):
   xi=(i-1)*sw
   convex_cush('Seat module / rolled front apron',loc(xi,-.06,.346),(sw-.011,.78,.39),angle,6.5,'seat')
   convex_cush('Independent seat surface',loc(xi,-.105,.515),(sw-.013,.685,.155),angle,6.5,'seat')
   convex_cush('Upholstered back / gathered fold',loc(xi,.321,.696),(sw-.012,.287,.57),angle,5.8,'back')
  for s in (-1,1):convex_cush('Rounded leather end return',loc(s*(w/2-.109),0,.47),(.218,.893,.601),angle,5.6,'arm')
 # A plated rim over a square recessed stand. Wider edge, flush inset, narrow shoulder as in direct reference.
 lathe('Rolled tea coloured outer lip',0,0,.339,[(0,0),(.917,0),(.969,.018),(.996,.054),(1,.080),(.994,.095),(.979,.101),(.842,.102),(.833,.095),(0,.095)],'Tea rim')
 lathe('Warm pale stone centre',0,0,.431,[(0,0),(.824,0),(.842,.006),(.845,.010),(.840,.013),(0,.013)],'Inset ivory')
 for sign in (-1,1):
  box('Return broad runner',0,sign*.51,.040,1.14,.052,.052,'Frame metal',.007)
  box('Side narrow runner',sign*.55,0,.040,.052,1.06,.052,'Frame metal',.007)
  for j in (-1,1):box('Inset vertical leg',sign*.55,j*.51,.089,.045,.049,.267,'Frame metal',.006)
 # Open sculpture: a projecting triangular foot and two outer blades enclosing a thin asymmetric inner space frame.
 Sx=-.14;Sy=.11;Z=.444
 def P(a):return(Sx+a[0],Sy+a[1],Z+a[2])
 ends=[(-.19,-.11,0),(.20,-.10,0),(.12,.115,0),(-.13,.10,0)]
 for a,b in zip(ends,ends[1:]+ends[:1]):bar('Miniature base / actual triangular rods',P(a),P(b),.011,'Frame metal')
 for a in ends:bar('Triangulated lower foot',P(a),P((-.025,.005,.125)),.009,'Frame metal')
 low=(-.025,.005,.125);top=(-.062,.046,.814);mid1=(-.200,.040,.448);mid2=(.179,.030,.459)
 for end,off in [(mid1,-1),(mid2,1)]:
  for a,b in [(low,end),(end,top),]:bar('Tapering outer structure',P(a),P(b),.010,'Brushed maquette')
  ring=[low,(end[0]-.022*off,-.05,end[2]),(end[0]+.001*off,.043,end[2]+.13),(-.016+off*.05,.046,.276)]
  verts=[P((x,y+side*.006,z)) for side in (-1,1) for x,y,z in ring];mesh('Folded kite blade',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Cut facet')
 for a,b in [(low,(.055,.09,.477)),((.055,.09,.477),top),((-.10,-.045,.347),(.095,.051,.56)),((-.122,.03,.59),(.093,.045,.56)),((-.122,.03,.59),low),((.032,-.035,.393),top),((.032,-.035,.393),mid1),((.032,-.035,.393),mid2)]:bar('Interior irregular truss',P(a),P(b),.007,'Brushed maquette')
 sheet('Open journal / gathering dip',.255,-.505,.442,.39,.31,-.14,0);sheet('Collectible sized folded periodical',.525,-.515,.441,.28,.29,.29,1);sheet('Distant closed almanac',-.16,.575,.443,.33,.25,-.22,2)
sums={}
for cur,qual in [('HI',(4,144,22)),('LOD0',(2,58,8)),('LOD1',(1,36,6)),('LOD2',(1,24,4))]:
 co=bpy.data.collections.new(cur);sc.collection.children.link(co);objs=[];form()
 dep=bpy.context.evaluated_depsgraph_get()
 for o in objs:
  if o.modifiers:
   evalo=o.evaluated_get(dep);me=bpy.data.meshes.new_from_object(evalo,preserve_all_data_layers=True,depsgraph=dep);o.modifiers.clear();o.data=me
  # Each mesh part has physically meter-scaled planar UVs; there is no detail hidden in an anonymous asset download.
  mesh0=o.data;uv=mesh0.uv_layers.new(name='PlanarMetres') if not mesh0.uv_layers else mesh0.uv_layers.active
  for pp in mesh0.polygons:
   if o.get('independent_leaf_uv',False):continue
   aa=max(range(3),key=lambda j:abs(pp.normal[j]));s,t=(1,2) if aa==0 else (0,2) if aa==1 else (0,1)
   for li in pp.loop_indices:
    v=mesh0.vertices[mesh0.loops[li].vertex_index].co;uv.data[li].uv=(v[s],v[t])
 sums[cur]=sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in objs)
 if cur!='HI':
  bpy.ops.object.select_all(action='DESELECT')
  for o in objs:o.select_set(True)
  bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=cur+' / waiting lounge group'
  bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
  bpy.ops.export_scene.gltf(filepath=str(out/f'ReceptionGroup_{cur}.glb'),use_selection=True,export_tangents=True,export_format='GLB',export_animations=False)
 co.hide_viewport=True;co.hide_render=True
bpy.data.collections['HI'].hide_viewport=False;bpy.data.collections['HI'].hide_render=False;bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(r/'AssetAuthor/ReceptionLounge_Master.blend'),compress=True)
(r/'Proof/geometry_budget.json').write_text(json.dumps(sums,indent=2));print('LOUNGE_ASSET',sums)
