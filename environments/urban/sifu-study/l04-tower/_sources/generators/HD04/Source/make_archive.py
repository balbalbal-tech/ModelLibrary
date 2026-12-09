import bpy,bmesh,math,json,random
from math import sin,cos,pi
from mathutils import Vector,Matrix
from pathlib import Path
P=Path(__file__).resolve().parents[2];S0=P/'HD04/Source';O=P/'HD04/GameExport';bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
def lin(v):v/=255;return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
def mat(n,col,metal=0.,rough=.8,tex=None):
 m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');m.diffuse_color=tuple(lin(v) for v in col)+(1,);bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 if tex:
  im=bpy.data.images.load(str(tex),check_existing=True);im.pack();nn=m.node_tree.nodes.new('ShaderNodeTexImage');nn.image=im;m.node_tree.links.new(nn.outputs['Color'],bs.inputs['Base Color'])
 return m
wood=mat('Cabinet walnut',[79,55,39],.03,.66,P/'HD03/Source/walnut.png');brass=mat('Tarnished pin & retaining strap',[126,95,52],.32,.49)
dark=mat('Shadowed lacquer & iron',[75,59,45],.04,.79);wall=mat('Wall ground · burnt umber',[110,76,48],0,.95);sheet=mat('Original document atlas',[154,128,92],0,.92,S0/'case_papers_atlas.png')
paper=mat('Paper edges · warm straw',[151,130,97],0,.95);cloth=mat('Grey ochre document cloth',[106,96,72],0,.85);amber=mat('Amber board tab',[123,78,45],.05,.91)
L=0;C=None
def make(n,V,F,ma):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(ma);me.update();ob=bpy.data.objects.new(n,me);C.objects.link(ob);return ob
def box(n,pos,sz,ma,b=.0,angle=0):
 x,y,z=[k/2 for k in sz];V=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)];ob=make(n,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],ma);ob.location=pos;ob.rotation_euler.z=angle
 if b and not (L>0 and b<.010) and not (L>1 and b<.015):
  mod=ob.modifiers.new('Worked edge','BEVEL');mod.width=b;mod.segments=[5,2,1,1][L];mod.limit_method='ANGLE';mod.harden_normals=True
 return ob
def pin(n,p,r):
 sides=[14,8,6,4][L];V=[];F=[]
 for dy,sc in [(0,.87),(r*.42,1.0),(r*.73,.78)]:
  V += [(p[0]+r*sc*cos(2*pi*k/sides),p[1]+dy,p[2]+r*sc*sin(2*pi*k/sides)) for k in range(sides)]
 for j in range(2):
  for i in range(sides):k=(i+1)%sides;F.append((j*sides+i,(j+1)*sides+i,(j+1)*sides+k,j*sides+k))
 F+=[list(range(sides)),list(range(3*sides-1,2*sides-1,-1))]
 return make(n,V,F,brass)
def page(n,center,dim,idx,seed,twist=0.,horizontal=False,pinhead=True):
 rng=random.Random(seed);w,h=dim;phase=rng.random()*pi*2;cx,cy,cz=center;gx,gy=([12,4,3,1][L],[18,6,4,2][L]);V=[];uvv=[];F=[];ud=[.017,.028,.014,.01][seed%4];flipped=(seed%5)==0
 for j in range(gy+1):
  v=j/gy
  for k in range(gx+1):
   u=k/gx;xx=(u-.5)*w;zz=(v-.5)*h
   zz+=h*.012*sin(u*8.+phase)*((1.-v)**4+v**7*.28);xx+=.008*w*sin(v*11.+phase)*(abs(2*u-1)**5)
   lift=.004+.008*sin(pi*u)*sin(pi*v)+ud*((1.-v)**2.7)*(.23+(.77*(u if flipped else (1-u))**3))+.006*(v-.67)**2*cos(phase+u*4)
   x=xx*cos(twist)-zz*sin(twist);z=xx*sin(twist)+zz*cos(twist)
   V.append((cx+x,cy+z,cz+lift) if horizontal else (cx+x,cy+lift,cz+z))
   face_u=u if horizontal else 1.0-u
   uvv.append(((idx%4+(face_u*.95+.025))*.25,(3-idx//4+(v*.95+.025))*.25))
 for j in range(gy):
  for k in range(gx):
   i=j*(gx+1)+k;a=[i,i+1,i+gx+2,i+gx+1];F.append(a if horizontal else a[::-1])
 ob=make(n,V,F,sheet);uv=ob.data.uv_layers.new(name='ArchiveUV')
 for f in ob.data.polygons:
  f.use_smooth=True
  for k in f.loop_indices:uv.data[k].uv=uvv[ob.data.loops[k].vertex_index]
 # Visible fine cards are backed physically on high and near. Distant sheets use a single surface and identical silhouette.
 if L==0 or (L==1 and h>1.0):
  mo=ob.modifiers.new('Paper ply','SOLIDIFY');mo.thickness=.0020 if h<.8 else .0032;mo.offset=-1.
 if not horizontal and pinhead and (L==0 or L==1 and seed%3==0 or h>1.0 and L<3):
  off=.42*h;pin('Pinned brass shoulder '+str(seed),(cx-off*sin(twist),cy+.015,cz+off*cos(twist)),.016 if h<1 else .024)
 return ob
def evidence():
 # Backing kept intentionally low-value. The actual archive lamps in the playable world illuminate the papers.
 box('Continuous wall ground',(0,-.075,2.22),(8.73,.34,4.44),wall,.024)
 for x in [-4.33,4.33]:box('Boundary stile',(x,.104,2.23),(.075,.059,4.41),wood,.009)
 for x in [-2.16,0,2.16]:box('Narrow panel separation',(x,.100,2.22),(.030,.057,4.30),dark,.003)
 box('Cabinet ledger below papers',(0,.108,.22),(8.63,.063,.068),wood,.007)
 for j,x in enumerate([-3.24,-1.08,1.08,3.24]):
  # Four vertical visual anchors from the two real gameplay views, no reproduced original markings.
  page('Large attached case sheet %d'%j,(x+.05*(j%2),.149,[2.35,2.50,2.40,2.54][j]),(.73+.035*(j%3),1.87+.064*(j%2)),j,98+j,[.017,-.029,.031,-.019][j])
  for side in [-1,1]:
   rr=random.Random(711+j*44+side);count=4+(j+side)%3
   for k in range(count):
    xx=x+side*(.61+rr.uniform(-.17,.13));zz=.77+k*(2.94/(count-1))+rr.uniform(-.26,.21)
    ww=rr.uniform(.31,.61);hh=rr.uniform(.38,.67)
    page('Peripheral case note %d_%d_%d'%(j,side,k),(xx,.129+.006*((k+j)%3),zz),(ww,hh),4+rr.randrange(12),300+j*21+(side+1)*7+k,rr.uniform(-.105,.11))
  # Mixed horizontal index photos/plans leave gaps around the long centre, rather than evenly repeating folders.
  for k in range(2):
   xx=x+[-.20,.17][k];zz=[.91,3.77][k]+.09*sin(j*2.1+k)
   page('Secondary index %d_%d'%(j,k),(xx,.143,zz),(.64+.035*(j%2),.34+.04*(k%2)),7+(j+k)%8,700+j*3+k,.037*sin(j+k),pinhead=False)
def desk():
 box('Writing surface chamfer',(0,0,.799),(3.10,1.10,.132),wood,.025)
 for x in [-1.29,1.29]:
  for y in [-.394,.394]:
   box('Tapered leg',(x,y,.379),(.115,.119,.757),dark,.012)
   if L<3:box('Brass lower ferrule',(x,y,.104),(.121,.124,.037),brass,.006)
  box('End crossbeam',(x,0,.566),(.086,.84,.095),wood,.009)
 for y in [-.419,.419]:box('Mortised apron',(0,y,.695),(2.70,.087,.139),wood,.012)
 box('Shelf stretcher',(0,.25,.263),(2.56,.076,.072),dark,.008)
 for j,(x,y,ang) in enumerate([(-1.02,-.065,-.09),(.61,.08,.115)]):
  box('Case cover lower',(x,y,.885),(.58,.405,.033),cloth,.010,ang)
  box('Packed leaf edge',(x,y,.941),(.558,.389,.082),paper,.009,ang)
  box('Case cover upper',(x,y,.989),(.58,.405,.020),cloth,.009,ang)
  if L<3:
   for dz in [-.024,.009,.027]:box('Compressed paper fold',(x,y-.19,.942+dz),(.51,.010,.004),amber,.0,ang)
  page('Loose annotated sheet',(x+.013,y+.012,1.002),(.48,.36),5+j,901+j,ang,True,False)
 page('Opened study, left',(-.24,-.09,.871),(.41,.56),9,983,.058,True,False);page('Opened study, right',(.16,-.067,.876),(.40,.55),11,984,.035,True,False)
 box('Document clasp rail',(1.15,.06,.892),(.117,.33,.035),brass,.007)
def rack():
 box('Archive back',(0,.178,1.78),(1.270,.356,3.55),dark,.017)
 for x in [-.637,.637]:box('Side stile',(x,-.264,1.78),(.055,.788,3.55),wood,.013)
 for j in range(5):
  z=.32+j*.625;box('Shelf board',(0,-.22,z),(1.34,.81,.089),wood,.011);box('Worn retaining edge',(0,-.618,z+.007),(1.35,.039,.079),brass if j in [0,4] else dark,.007)
  for k in range(3):
   x=(-.403+k*.395)+.018*sin(j*3+k);h=[.38,.44,.345,.405,.42][(j+k)%5];bb=[.31,.35,.29][(j+k)%3]
   box('Cloth archive case',(x,-.258,z+.053+h/2),(bb,.534,h),cloth if (j+k)%3 else amber,.016)
   box('Overhanging pressboard lid',(x,-.259,z+.055+h),(bb+.020,.55,.035),dark,.009)
   if L<3:
    box('Label holder bronze',(x,-.535,z+.095+h*.54),(bb*.61,.017,.075),brass,.004)
    box('Label slip',(x,-.545,z+.097+h*.54),(bb*.49,.012,.045),paper,.002)
    if L<2:box('Finger-pull notch',(x,-.535,z+.09+h*.23),(.061,.015,.027),dark,.005)
def scrub(me):
 me.calc_loop_triangles();ids={t.polygon_index for t in me.loop_triangles if t.area<1e-12}
 if not ids:return
 bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bmesh.ops.triangulate(bm,faces=[bm.faces[i] for i in ids]);bad=[f for f in bm.faces if f.calc_area()<1e-12]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7);bm.to_mesh(me);bm.free();me.update()
def finish(ob):
 bpy.context.view_layer.objects.active=ob
 for mod in list(ob.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
 me=ob.data;scrub(me)
 if me.uv_layers:return
 uv=me.uv_layers.new(name='ArchiveUV')
 for f in me.polygons:
  no=f.normal;axis=max(range(3),key=lambda i:abs(no[i]))
  for j in f.loop_indices:
   co=me.vertices[me.loops[j].vertex_index].co;u,v=[(co.y,co.z),(co.x,co.z),(co.x,co.y)][axis];uv.data[j].uv=(u*.75,v*.75)
stats={};allcols=[]
for lv,T in enumerate(['HI','L0','L1','L2']):
 L=lv
 for n,fn,dx in [('Evidence',evidence,-7.7),('StudyDesk',desk,.5),('CaseRack',rack,4.3)]:
  C=bpy.data.collections.new(n+'_'+T);sc.collection.children.link(C);allcols.append((C,T));fn();parts=list(C.objects)
  for ob in parts:finish(ob)
  tri=0
  for ob in parts:ob.data.calc_loop_triangles();tri+=len(ob.data.loop_triangles)
  stats[n+'_'+T]={'triangles':tri,'editable_parts':len(parts),'slots':len(set(m.name for ob in parts for m in ob.data.materials))}
  if lv:
   bpy.ops.object.select_all(action='DESELECT')
   for ob in parts:ob.select_set(True)
   bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();game=bpy.context.object;game.data.transform(game.matrix_world.copy());game.matrix_world=Matrix.Identity(4);game.name=n+'_'+T;scrub(game.data);game.data.calc_loop_triangles();stats[n+'_'+T]['triangles']=len(game.data.loop_triangles)
   bpy.ops.export_scene.gltf(filepath=str(O/(game.name+'.glb')),export_format='GLB',use_selection=True,export_yup=True)
  for ob in C.objects:ob.location.x+=dx
for c,t in allcols:
 if t!='HI':c.hide_render=True;c.hide_viewport=True
sc['reference']='Two source gameplay reads: PowerPyx screenshot #14 and AYwV0TxzD9M 18:20. Our archival notation is fictional, never a reproduced source image.'
bpy.ops.wm.save_as_mainfile(filepath=str(S0/'地下档案室_三个原创高模与游戏档.blend'),compress=True);(S0/'metrics.json').write_text(json.dumps(stats,indent=2));print('METRICS',stats)
