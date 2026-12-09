"""Original measured assets, explicit metric source & game tiers. Set parts to separate meshes in the master."""
import bpy,math,json,bmesh
from math import sin,cos,pi
from pathlib import Path
from mathutils import Vector,Matrix
S0=Path(__file__).resolve().parent;P=S0.parents[1];OUT=P/'HD03/GameExport'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
def ll(v):v/=255.;return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
def mat(n,base,metal=0,rough=.7,tex=None):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=tuple(ll(v) for v in base)+(1.,);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
 if tex:
  im=bpy.data.images.load(str(S0/(tex+'.png')),check_existing=True);im.pack();nd=m.node_tree.nodes.new('ShaderNodeTexImage');nd.image=im;m.node_tree.links.new(nd.outputs['Color'],b.inputs['Base Color'])
 return m
stone=mat('01 Honed pale limestone',[176,163,140],.06,.54,'limestone'); brass=mat('02 Satin champagne brass',[143,104,51],.35,.43,'brushed_brass')
gasket=mat('03 Dark bronze powdercoat',[56,47,39],.28,.56);w=mat('04 Walnut envelope',[79,55,39],.03,.55,'walnut');fab=mat('05 Stone taupe wool',[103,96,81],0,.89,'upholstery')
welt=mat('06 Welt and shadow',[75,70,62],0,.86);alloy=mat('07 Satin alloy',[175,171,151],.35,.38);screen=mat('08 Amber glass',[179,110,48],.04,.30)
term=screen.node_tree.nodes['Principled BSDF'];term.inputs['Emission Color'].default_value=tuple(ll(a) for a in (140,77,28))+(1,);term.inputs['Emission Strength'].default_value=.20
groups={}; metrics={};jlevel=0;group=None
def obj(n,V,F,ma):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(ma);me.update();ob=bpy.data.objects.new(n,me);group.objects.link(ob);return ob
def bevel(ob,r,angle=True):
 if r<=0 or (jlevel>0 and r<=.0035) or (jlevel==2 and r<.010):return ob
 mod=ob.modifiers.new('Cast edge radius / m','BEVEL');mod.width=r;mod.segments=[6,3,2,1][jlevel];mod.limit_method='ANGLE' if angle else 'NONE';mod.harden_normals=True
 return ob
def box(n,ctr,sz,ma,r=0):
 x,y,z=[q/2 for q in sz];v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 o=obj(n,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],ma);o.location=ctr;return bevel(o,r)
def section(n,poly,y0,y1,ma,r=0):
 # Polygon in XZ viewed from front is CCW.
 V=[(x,y,z) for y in [y0,y1] for x,z in poly];n0=len(poly);F=[list(range(n0)),list(range(2*n0-1,n0-1,-1))]+[[i,i+n0,(i+1)%n0+n0,(i+1)%n0] for i in range(n0)]
 return bevel(obj(n,V,F,ma),r)
def path(n,points,r,ma,ring=False,seg=None):
 ps=[Vector(u) for u in points];pn=len(ps);seg=seg or [10,7,5,4][jlevel];V=[];F=[]
 for j,p in enumerate(ps):
  a=ps[(j+1)%pn] if ring else ps[min(j+1,pn-1)];b=ps[(j-1)%pn] if ring else ps[max(j-1,0)];dir=(a-b).normalized();u=dir.cross(Vector((0,0,1)) if abs(dir.z)<.93 else Vector((0,1,0))).normalized(); v=dir.cross(u)
  for k in range(seg):V.append(tuple(p+r*(u*cos(2*pi*k/seg)+v*sin(2*pi*k/seg))))
 for j in range(pn if ring else pn-1):
  for k in range(seg):a,b,c,d=j*seg+k,j*seg+(k+1)%seg,((j+1)%pn)*seg+(k+1)%seg,((j+1)%pn)*seg+k;F.append((a,b,c,d))
 if not ring:F+=[list(reversed(range(seg))),list(range((pn-1)*seg,pn*seg))]
 return obj(n,V,F,ma)
def rounded_plan(w,d,r,n):
 ps=[]
 for xx,yy,a in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
  for j in range(n+1):
   ang=math.radians(a+90*j/n);ps.append((xx+r*cos(ang),yy+r*sin(ang)))
 return ps
def soft(n,ctr,sz,ma,rot=0,piping=True):
 # Design soft geometry via custom rounded rings, crowned face, interrupted seam shadow.
 ax,ay,h=sz;pts=rounded_plan(ax,ay,min(.13,ax*.19,ay*.27),[13,7,4,2][jlevel]);N=len(pts);V=[];F=[]
 curve=[(-.5,.87),(-.48,.94),(-.39,.985),(-.22,1.0),(.12,1.0),(.36,.979),(.455,.938),(.49,.84),(.52,.60),(.533,.31)]
 if jlevel==2:curve=curve[::2]+[curve[-1]]
 if jlevel==3:curve=[curve[i] for i in [0,2,4,6,8]]
 for j,(z,rad) in enumerate(curve):
  for k,(x,y) in enumerate(pts):
   sag=-.022*max(0,1-abs(x)/(ax*.5))*(.2+.8*max(0,z)) if h>.08 else 0
   V.append((x*rad,y*rad,h*z+sag))
 for j in range(len(curve)-1):
  for i in range(N):F.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 for j,up in [(0,False),(len(curve)-1,True)]:
  a=len(V);V.append((0,0,curve[j][0]*h-(.017 if up else 0)))
  for k in range(N):ids=[j*N+k,j*N+(k+1)%N,a];F.append(ids if up else ids[::-1])
 o=obj(n,V,F,ma);o.location=ctr;o.rotation_euler.x=rot
 for f in o.data.polygons:f.use_smooth=True
 if piping and jlevel<3:
  seam=[(x*.981,y*.981,h*.314) for x,y in pts];p=path(n+' • stitched welt',seam,.0065 if h<.35 else .008,welt,True);p.location=ctr;p.rotation_euler.x=rot
 return o
def lobby():
 box('Rear working return', (0,.32,.47),(4.98,.67,.86),gasket,.032)
 box('Recessed bronze toe',(0,-.06,.07),(4.34,1.19,.14),gasket,.042)
 section('Inclined cheek structure',[(-2.02,.075),(2.02,.075),(2.555,.89),(2.555,1.045),(-2.555,1.045),(-2.555,.89)],-.649,.66,brass,.025)
 box('Upper stone/slate cap',(0,0,1.048),(5.148,1.421,.117),gasket,.032)
 box('Limestone long fascia',(0,-.662,.556),(4.04,.076,.66),stone,.022)
 box('Foot glancing reveal',(0,-.647,.166),(4.07,.070,.078),alloy,.009)
 for x in (-1.91,1.91):
  box('Inset brass terminal',(x,-.702,.56),(.018,.010,.62),brass,.003)
  o=box('Countertop grille foot',(x,.15,1.129),(.79,.20,.045),brass,.009)
  for dx in [-.342,.342]:box('Open lattice • end stile',(x+dx,.19,1.285),(.031,.038,.297),brass,.004)
  for z in [1.168,1.397]:box('Open lattice • rail',(x,.19,z),(.703,.038,.027),brass,.004)
  for k in range(3):
   dx=x-.295+k*.211
   box('Meander • upright',(dx,.19,1.27),(.024,.032,.105),brass,.003)
   box('Meander • offset rail',(dx+.081,.19,1.317),(.184,.032,.021),brass,.003)
   if jlevel<3:box('Meander • return',(dx+.163,.19,1.348),(.021,.032,.086),brass,.003)
def couch():
 box('Inset steel sled / shadow gap',(0,0,.112),(3.10,.70,.115),gasket,.028)
 for x in (-1.36,1.36):
  for y in (-.294,.285):box('Slipper foot',(x,y,.065),(.18,.14,.13),gasket,.02)
 box('Tapered low base',(0,0,.245),(3.39,.895,.285),welt,.048)
 for i,x in enumerate([-.803,.803]):
  soft('Wide seat cushion '+str(i),(x,-.081,.447),(1.575,.679,.21),fab)
  blank=soft('Back pillow '+str(i),(x,.292,.694),(1.56,.48,.195),fab,math.radians(74)) # long plan Y turns to height
 for x in [-1.636,1.636]:soft('Low upholstered arm',(x,-.017,.486),(.12,.813,.245),fab,piping=False)
def workstation():
 box('Dark writing slab',(0,0,.803),(3.588,2.05,.124),w,.041)
 box('Fine bronze sub-edge',(0,0,.733),(3.46,1.97,.031),brass,.009)
 # Keep the approach open; source validates only desktop/readable equipment, pedestal interior is an interpretation.
 for x in (-1.31,1.31):
  box('End return in walnut',(x,.14,.386),(.50,1.52,.697),w,.033)
  box('Raised metal plinth',(x,.14,.046),(.441,1.45,.077),gasket,.016)
  if jlevel<3:
   for z in (.29,.47,.64):box('Inset drawer reveal',(x,.907,z),(.410,.015,.012),gasket,.002)
 box('Recessed front modesty rail',(0,-.46,.52),(2.38,.09,.333),w,.021)
 box('All-in-one heel',(.0,.135,.889),(.47,.29,.048),alloy,.017)
 section('Folded monitor spine',[(-.055,.904),(.055,.904),(.078,1.210),(-.078,1.210)],.103,.185,alloy,.012)
 # Gameplay source photo 00008 views the entrance *behind* the screen: its actual front points towards +Y.
 box('Warm alloy enclosure',(0,.115,1.365),(.971,.083,.550),alloy,.027)
 box('Dark glass bezel',(0,.162,1.39),(.939,.017,.443),gasket,.014)
 box('Amber screen, no reproduced logo',(0,.174,1.391),(.880,.013,.394),screen,.010)
 if jlevel<3:
  for i in range(9 if jlevel<2 else 5):box('Rear vent',(-.20+i*(.40/(8 if jlevel<2 else 4)),.072,1.154),(.024,.008,.009),gasket,.0013)
 box('Keyboard chassis',(0,.50,.886),(.62,.214,.040),gasket,.010)
 if jlevel<3:
  for row in range(3):
   ct=11 if jlevel<2 else 6;ww=.531/ct
   for col in range(ct):box('Key block',(-.265+(col+.5)*ww,.442+row*.048,.91),(ww*.83,.033,.012),alloy if row==0 and col==ct-1 else w,.002)
 soft('Palm mouse',(.415,.492,.907),(.105,.147,.064),gasket,piping=False)
def scrub(me):
 me.calc_loop_triangles()
 ids=set(t.polygon_index for t in me.loop_triangles if t.area<1e-12)
 if ids:
  bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
  bmesh.ops.triangulate(bm,faces=[bm.faces[i] for i in ids])
  bad=[f for f in bm.faces if f.calc_area()<1e-12]
  if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
  bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
  bm.to_mesh(me);bm.free();me.update()
def finish(ob):
 bpy.context.view_layer.objects.active=ob
 for mod in list(ob.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
 me=ob.data;scrub(me);uv=me.uv_layers.new(name='PhysicalProjection')
 for f in me.polygons:
  no=f.normal;axis=max(range(3),key=lambda i:abs(no[i]))
  for j in f.loop_indices:
   co=me.vertices[me.loops[j].vertex_index].co;u,v=[(co.y,co.z),(co.x,co.z),(co.x,co.y)][axis];uv.data[j].uv=(u*.75,v*.75)
 for f in me.polygons:
  if f.area<1e-12:raise RuntimeError('Degenerate face '+ob.name)
for lv,T in enumerate(['HI','L0','L1','L2']):
 jlevel=lv
 for name,fn,nx in [('Reception',lobby,-6.2),('Lounge',couch,0.),('Executive',workstation,5.8)]:
  group=bpy.data.collections.new(name+'_'+T);S.collection.children.link(group);fn();parts=list(group.objects)
  for ob in parts:finish(ob)
  tally=0
  for ob in parts:ob.data.calc_loop_triangles();tally+=len(ob.data.loop_triangles)
  metrics[name+'_'+T]={'triangles':tally,'editable_parts':len(parts),'slots':len(set(m.name for ob in parts for m in ob.data.materials))}
  if lv:
   bpy.ops.object.select_all(action='DESELECT')
   for ob in parts:ob.select_set(True)
   bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();game=bpy.context.object
   # Pivot is the base centre. Bake earlier part transform into mesh rather than inheriting a leg's origin.
   v=game.matrix_world.copy();game.data.transform(v);game.matrix_world=Matrix.Identity(4);game.name=name+'_'+T;scrub(game.data);game.data.calc_loop_triangles();metrics[name+'_'+T]['triangles']=len(game.data.loop_triangles)
   bpy.ops.export_scene.gltf(filepath=str(OUT/(game.name+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_normals=True)
  for ob in group.objects:ob.location.x+=nx
  groups[(name,T)]=group
for (n,t),c in groups.items():
 if t!='HI':c.hide_render=True;c.hide_viewport=True
S['scope']='Original interpretation of Tower interior furniture. Built from metre dimensions and visual reference; not extracted original assets.'
bpy.ops.wm.save_as_mainfile(filepath=str(S0/'塔楼室内三件_高模和游戏档.blend'),compress=True);(S0/'metrics.json').write_text(json.dumps(metrics,indent=2));print('METRICS',metrics)
