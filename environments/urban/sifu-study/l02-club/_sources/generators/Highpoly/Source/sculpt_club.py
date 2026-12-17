"""Deterministic original environment parts. Blender 4.3+, metre/Z-up. Run with -b -P."""
import bpy,math,json,sys,os,struct
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
R=Path(__file__).resolve().parents[2];H=R/'Highpoly';game=R/'Godot/high'; QA=H/'QA';assets=H/'Meshes';texdir=H/'Materials'
for p in (QA,assets,game,texdir):p.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True); scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=2
bpy.context.preferences.filepaths.save_version=0
def linear(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def color(h):return tuple(linear(int(h[j:j+2],16)/255.) for j in (0,2,4))
M={}
for k,h,rough,metal,em in [('indigo','365781',.62,0,0),('face','385C87',.58,.02,0),('welt','6885A6',.54,0,0),('ink','17232E',.78,.04,0),('steel','566275',.44,.60,0),('gunmetal','303342',.62,.35,0),('nickel','89949B',.39,.58,0),('copper','A66A48',.53,.54,0),('oak','79534D',.53,.10,0),('walnut','44363D',.68,.03,0),('glass','89E7F2',.30,.1,.85),('paper','D95D38',.80,0,.32),('rib','704135',.66,0,0),('gold','BB8662',.46,.66,0),('scarlet','8A353B',.85,0,0)]:
 m=bpy.data.materials.new('MAT_'+k);m.diffuse_color=(*color(h),1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color(h),1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if k in ['indigo','face']:bs.inputs['Sheen Weight'].default_value=.25
 if em:bs.inputs['Emission Color'].default_value=(*color(h),1);bs.inputs['Emission Strength'].default_value=em
 M[k]=m
matnew=M['face'].copy();matnew.name='MAT_face_baked';M['faceb']=matnew
families=['fixture','truss','banquette','tea_table','paper_lantern','gate_lintel']; tiers=['HI','LOD0','LOD1'];registry={};parts=[];UV=None
def mesh(name,vs,fs,mat,smooth=False,uv=None):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);ob.data.materials.append(M[mat]);ob['handoff_asset']=fam;ob['tier']=t;ob['component']=name;ob['units']='m'
 layer=me.uv_layers.new(name='PaintUV')
 for p in me.polygons:
  ax=max(range(3),key=lambda j:abs(p.normal[j]));d=[(1,2),(0,2),(0,1)][ax]
  for li in p.loop_indices:
   idx=me.loops[li].vertex_index;v=vs[idx];layer.data[li].uv=uv[idx] if uv else (v[d[0]]*1.5,v[d[1]]*1.5)
  p.use_smooth=smooth
 parts.append(ob);return ob
def band(n,profiles,mat,N=None,off=(0,0,0),smooth=False,waves=0):
 N=N or rings;x,y,z=off;vs=[]
 for lev,ra,rb in profiles:
  for j in range(N):
   a=2*pi*j/N;w=1+waves*cos(8*a+.44*lev);vs.append((x+ra*cos(a)*w,y+rb*sin(a)*w,z+lev))
 fs=[tuple(reversed(range(N)))]
 for i in range(len(profiles)-1):
  fs.extend([[i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j] for j in range(N)])
 fs.append(tuple(range(len(vs)-N,len(vs))));return mesh(n,vs,fs,mat,smooth)
def rp(w,d,r,n):
 r=min(r,w*.48,d*.48);B=[]
 for sx,sy,start in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)]:
  for j in range(n+1):
   a=start+j*pi/(2*n);B.append((sx*(w/2-r)+r*cos(a),sy*(d/2-r)+r*sin(a)))
 return B
def box(n,at,size,mat,b=.02,rounding=None):
 x,y,z=at;w,d,h=size;b=min(b,w*.2,d*.2,h*.24);rr=rounding if rounding else max(b*1.03,.006);vs=[];loops=[]
 for zz,e in [(-h/2,b),(-h/2+b*.33,b*.22),(-h/2+b,0),(h/2-b,0),(h/2-b*.33,b*.22),(h/2,b)] if hi else [(-h/2,b),(-h/2+b,0),(h/2-b,0),(h/2,b)]:
  vs.extend([(x+u,y+v,z+zz) for u,v in rp(w-2*e,d-2*e,max(.001,rr-e),corners)]);loops.append(zz)
 N=len(vs)//len(loops);fs=[tuple(reversed(range(N)))]
 for s in range(len(loops)-1):fs.extend([[s*N+j,s*N+(j+1)%N,(s+1)*N+(j+1)%N,(s+1)*N+j] for j in range(N)])
 fs.append(tuple(range(len(vs)-N,len(vs))));return mesh(n,vs,fs,mat)
def pipe(n,path,r,mat,N=None,loop=False):
 N=N or tubes;vs=[];ps=[Vector(p) for p in path]
 for i,p in enumerate(ps):
  tangent=(ps[(i+1)%len(ps)]-ps[(i-1)%len(ps)] if loop else ps[min(len(ps)-1,i+1)]-ps[max(0,i-1)]).normalized()
  v=tangent.cross(Vector((0,0,1)) if abs(tangent.z)<.89 else Vector((0,1,0))).normalized();w=tangent.cross(v).normalized()
  for j in range(N): vs.append(tuple(p+(v*cos(2*pi*j/N)+w*sin(2*pi*j/N))*r))
 fs=[]
 for i in range(len(ps) if loop else len(ps)-1):
  k=(i+1)%len(ps);fs.extend([[i*N+j,i*N+(j+1)%N,k*N+(j+1)%N,k*N+j] for j in range(N)])
 if not loop:fs+=[tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))]
 return mesh(n,vs,fs,mat)
def seat_top(n,res,mat,high):
 Nu,Nv=res;vs=[];uv=[];faces=[]
 for j in range(Nv+1):
  v=j/Nv*2-1
  for i in range(Nu+1):
   u=i/Nu*2-1;x=.676*u*(1-.038*abs(v)**11*abs(u)**5);y=.39*v*(1-.065*abs(u)**11*abs(v)**5);z=.043+.043*(1-abs(u)**5)*(1-abs(v)**5)
   for cx in (-.34,.34):
    dx=x-cx;dy=y-.015;z-=.029*exp(-((dx/.088)**2+(dy/.069)**2))
    if high:
     for sign in (-1,1):
      z-=.0065*exp(-((dy-sign*dx*.53)/.011)**2-(dx/.18)**2)
   if high:z+=.0013*cos(x*47+sin(y*28))*sin(y*46)*max(0,1-abs(v)**10)
   vs.append((x,y,z));uv.append((.012+.976*i/Nu,.012+.976*j/Nv))
 for j in range(Nv):
  for i in range(Nu):
   a=i+j*(Nu+1);faces.append((a,a+1,a+Nu+2,a+Nu+1))
 return mesh(n,vs,faces,mat,True,uv)
def fixture():
 box('hung flange',(0,0,.199),(.48,.35,.075),'gunmetal',.013,.045)
 for s in (-1,1):
  pts=[(s*.193,0,.18),(s*.242,0,.137),(s*.245,0,-.043),(s*.210,-.003,-.085)]
  pipe('load-bearing fork',pts,.029,'steel');pipe('pivot hub',[(s*.202,0,-.034),(s*.248,0,-.034)],.056,'nickel',rings)
 # Tapered barrel narrows at the motor and front bezel sits below its visibly open yoke.
 band('motor barrel',[(-.227,.213,.217),(-.201,.232,.225),(-.171,.228,.219),(-.07,.198,.195),(.025,.168,.152),(.082,.105,.105)],'gunmetal')
 for z,r in [(-.212,.228),(-.17,.218),(-.121,.205)] if t!='LOD1' else [(-.21,.221)]:
  band('fresnel collar',[(z-.009,r,r),(z,r+.008,r+.008),(z+.007,r,r)],'steel')
 band('front baffle',[(-.237,.201,.201),(-.231,.216,.216),(-.219,.216,.216)],'ink')
 for j in range(7 if t!='LOD1' else 1):
  a=2*pi*(j-1)/6;x=0 if j==0 else .125*cos(a);y=0 if j==0 else .125*sin(a);rad=.048 if t!='LOD1' else .147
  band('individual optics • gasket',[(-.241,rad*1.14,rad*1.14),(-.230,rad*1.14,rad*1.14)],'nickel',rings,(x,y,0))
  band('glass optics',[(-.248,rad*.72,rad*.72),(-.245,rad,rad),(-.239,rad,rad)],'glass',rings,(x,y,0),True)
 if hi:
  for k in range(9):
   a=(k+.5)*2*pi/9;pipe('barrel heat vane',[(.164*cos(a),.16*sin(a),.018),(.201*cos(a),.20*sin(a),-.106)],.009,'steel',6)
  pipe('strain relief',[(0,.1,.215),(.05,.16,.122),(.088,.158,.036),(.107,.135,-.011)],.013,'ink',9)
def truss():
 L=1.75
 co=[(-.10,-.075),(.10,-.075),(0,.095)]
 for y,z in co:pipe('aluminium chord',[(-L/2,y,z),(L/2,y,z)],.021,'steel')
 for a,b in ((0,1),(0,2),(1,2)):
  n=4 if t!='LOD1' else 2
  for j in range(n):
   y,z=co[a if j%2==0 else b];yy,zz=co[b if j%2==0 else a];x=-L/2+j*L/n
   pipe('triangulated web',[(x,y,z),(x+L/n,yy,zz)],.012,'nickel' if a==0 else 'gunmetal',6 if not hi else 14)
 if t!='LOD1':
  for x in (-.833,.833):
   for y,z in co:pipe('sleeved joint',[(x-.035,y,z),(x+.035,y,z)],.029,'gunmetal')
def banquette():
 box('floating toe',(0,0,-.486),(1.326,.734,.113),'ink',.018,.039)
 box('padded front carcass',(0,0,-.214),(1.363,.846,.463),'indigo',.031,.055)
 box('pleated cushion border',(0,0,-.003),(1.371,.803,.108),'indigo',.028,.065)
 top=seat_top('indigo seat • UV transfer', (94,60) if hi else (18,10) if t=='LOD0' else (8,5),'face' if hi else 'faceb',hi)
 pts=rp(1.345,.782,.065,11 if hi else 5 if t=='LOD0' else 2)
 pipe('lip / bound piping',[(x,y,.043) for x,y in pts],.006 if hi else .005,'welt',8 if hi else 5,True)
 box('curved seatback',(0,.397,.140),(1.366,.175,.568),'indigo',.039,.058)
 # Top piping, seams and tucks on actual backrest rather than a noisy leather image.
 if t!='LOD1':
  for z in (.397,-.076):pipe('back horizontal rolled seam',[(-.62,.306,z),(-.31,.304,z-.004),(0,.303,z-.006),(.31,.304,z-.004),(.62,.306,z)],.0055,'welt',7 if hi else 5)
  for x in (-.33,.33):
   band('seat covered button',[(.047,.015,.013),(.053,.017,.015),(.056,.012,.010)],'indigo',12,(x,.015,0))
 if hi:
  for x in (-.51,-.18,.18,.51):
   pipe('hand-pressed vertical back seam',[(x,.307,-.068),(x+.005,.304,.068),(x-.003,.304,.251),(x,.309,.382)],.0032,'ink',7)
 return top
def tea_table():
 box('solid top underlip',(0,0,.757),(1.305,1.925,.079),'walnut',.019,.092)
 box('rounded top',(0,0,.801),(1.32,1.94,.076),'oak',.024,.102)
 for sx in (-1,1):
  for sy in (-1,1):
   x=sx*.54;y=sy*.85
   box('square ferrule',(x,y,.032),(.104,.104,.064),'copper',.008,.012)
   box('tapered leg',(x,y,.388),(.096,.096,.688),'gunmetal',.012,.013)
   if t!='LOD1':box('collar below apron',(x,y,.665),(.112,.112,.061),'steel',.007,.015)
  box('low lengthwise brace',(sx*.54,0,.26),(.043,1.68,.044),'gunmetal',.008)
  box('apron on rails',(sx*.55,0,.7),(.075,1.76,.094),'walnut',.013)
 for sy in (-1,1):box('cross apron',(0,sy*.84,.70),(1.08,.075,.094),'walnut',.010)
 if t!='LOD1':
  pts=rp(1.197,1.808,.102,9 if hi else 4);pipe('top inset line',[(x,y,.839) for x,y in pts],.0042,'copper',5,True)
 if hi:
  for i in range(11):
   x=.426*sin(.87*i);y=-.76+i*.142;pipe('wood pore relief',[(x,y,.839),(x+.065,y+.001,.839),(x+.201,y+.012,.839)],.0014,'walnut',4)
def paper_lantern():
 ns=72 if hi else 28 if t=='LOD0' else 12;steps=110 if hi else 34 if t=='LOD0' else 12
 P=[]
 for i in range(steps+1):
  v=i/steps;rr=.096+.039*max(sin(pi*v),0)**.55 + (.0055 if hi else .003 if t=='LOD0' else 0)*sin(v*pi*24)
  P.append((-.235+.47*v,rr,rr))
 band('bellows / dyed paper shell',P,'paper',ns,waves=.015)
 for z in (-.245,.245):
  band('brass end cap',[(z-.017,.096,.096),(z-.011,.131,.131),(z,.137,.137),(z+.01,.13,.13),(z+.016,.094,.094)],'gold',rings)
 for i in range(1,12 if hi else 7 if t=='LOD0' else 4):
  count=12 if hi else 7 if t=='LOD0' else 4;v=i/count;z=-.235+.47*v;r=.097+.039*sin(pi*v)**.55
  band('unlit structural hoop',[(z-.003,r+.001,r+.001),(z,r+.004,r+.004),(z+.003,r+.001,r+.001)],'rib',ns)
 if t!='LOD1':
  for j in range(6 if hi else 4):
   a=2*pi*j/(6 if hi else 4)
   pts=[]
   for i in range(13):
    v=i/12;r=.098+.039*sin(pi*v)**.55;pts.append((r*cos(a),r*sin(a),-.232+.464*v))
   pipe('vertical binding',pts,.0025 if hi else .002,'gold',5)
 band('tassel foot',[(-.276,.018,.018),(-.259,.039,.039),(-.247,.028,.028)],'gold',rings)
 for j in range(6 if hi else 3 if t=='LOD0' else 1):
  x=.012*cos(j*2.39);y=.012*sin(j*2.39);pipe('terminal tassel',[(x,y,-.265),(x*.91,y*1.2,-.30),(x*.52+.010,y,-.351)],.004 if t!='LOD1' else .007,'scarlet',5)
def gate_lintel():
 box('lintel / timber',(0,0,0),(3.53,.37,.202),'walnut',.017,.025)
 for s in (-1,1):
  box('molded lower lip',(0,s*.176,-.061),(3.48,.055,.034),'oak',.007)
  if t!='LOD1':
   for z in (-.060,.050):box('brass inset filet',(0,s*.187,z),(3.035,.013,.012),'copper',.003)
   for k in range(7):
    x=(k-3)*.416
    a=[(x-.155,s*.194,0),(x-.092,s*.194,.030),(x,s*.194,-.030),(x+.092,s*.194,.030),(x+.155,s*.194,0)]
    pipe('broken diamond inlay',a,.008,'gold',8 if hi else 5)
 for x in (-1.687,1.687):
  box('bound end shoe',(x,0,-.004),(.120,.398,.207),'gunmetal',.014)
  if hi:
   for sy in (-1,1):
    for zz in (-.038,.038):pipe('hand-peened head',[(x,sy*.191,zz),(x,sy*.206,zz)],.015,'copper',12)
FUN=locals().copy()
def savebake(high,low):
 bpy.ops.object.select_all(action='DESELECT');high.select_set(True);low.select_set(True);bpy.context.view_layer.objects.active=low
 src=next(n for n in low.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED');mt=low.data.materials[0];nt=mt.node_tree
 img=bpy.data.images.new('Cushion_tangent_GL_256',width=256,height=256,alpha=False);img.colorspace_settings.name='Non-Color';img.generated_color=(.5,.5,1,1);node=nt.nodes.new('ShaderNodeTexImage');node.image=img;nt.nodes.active=node;node.select=True
 active={o:o.hide_render for o in scene.objects};
 for o in scene.objects:o.hide_render=o not in (high,low)
 scene.cycles.bake_type='NORMAL';scene.render.bake.use_selected_to_active=True;scene.render.bake.cage_extrusion=.055;scene.render.bake.max_ray_distance=.095;scene.render.bake.margin=3;scene.render.bake.use_clear=False
 bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT',use_selected_to_active=True,cage_extrusion=.055,max_ray_distance=.095,margin=3)
 img.filepath_raw=str(texdir/'Cushion_tangent_GL_256.png');img.file_format='PNG';img.save();img.pack()
 normal=nt.nodes.new('ShaderNodeNormalMap');normal.uv_map='PaintUV';normal.inputs['Strength'].default_value=.82;nt.links.new(node.outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],src.inputs['Normal'])
 for o,hidden in active.items():o.hide_render=hidden
for fam in families:
 for t in tiers:
  parts=[];hi=t=='HI';rings=64 if hi else 20 if t=='LOD0' else 10;tubes=18 if hi else 8 if t=='LOD0' else 5;corners=8 if hi else 4 if t=='LOD0' else 1
  top=FUN[fam]();reg=parts[:];registry[(fam,t)]=reg
  for o in reg:o['asset']=fam;o['tier']=t
  if fam=='banquette' and t=='HI':hi_top=top
  if fam=='banquette' and t=='LOD0':savebake(hi_top,top)
stats={}
for fam in families:
 for t in tiers:
  parts=registry[(fam,t)]; tri=sum(sum(max(0,len(p.vertices)-2) for p in ob.data.polygons) for ob in parts)
  corners0=[Vector(v.co) for ob in parts for v in ob.data.vertices];sz=[round(max(p[k] for p in corners0)-min(p[k] for p in corners0),4) for k in range(3)];stats[fam+'_'+t]={'triangles':tri,'components':len(parts),'bbox_m':sz}
  bpy.ops.object.select_all(action='DESELECT')
  for o in parts:o.select_set(True)
  bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=fam+'_'+t;ob.data.name=ob.name;ob['asset']=fam;ob['tier']=t
  # One meter mesh coordinates tied to a canonical origin. Export GLB only for game tiers.
  if t!='HI':
   # glTF calculates tangent bases only after triangulating any concave/n-gon caps.
   mod=ob.modifiers.new('Runtime explicit triangles','TRIANGULATE');mod.quad_method='SHORTEST_DIAGONAL';mod.ngon_method='BEAUTY';bpy.ops.object.modifier_apply(modifier=mod.name)
   # Rare axial caps can lose their projected UV triangle after resolving a concave polygon.
   # Reproject just the unused constant-color coords; preserve the actual upholstery unwrap.
   uv=ob.data.uv_layers.active.data
   for poly in ob.data.polygons:
    ids=tuple(poly.loop_indices);a,b,c=[uv[j].uv.copy() for j in ids];w=b-a;h=c-a
    if abs(w.x*h.y-w.y*h.x)<1e-9 and ob.material_slots[poly.material_index].material.name!='MAT_face_baked':
     for j,value in zip(ids,[(0.,0.),(.1,0.),(.1,.1)]):uv[j].uv=value
   bpy.ops.export_scene.gltf(filepath=str(game/(ob.name+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_texcoords=True,export_normals=True,export_tangents=True,export_yup=True,export_materials='EXPORT',export_cameras=False,export_animations=False)
  ob.hide_render=t!='HI';ob.hide_set(t!='HI')
# Stored at asset-space origin; separate datablock/collection per family for simple linking.
for ob in list(scene.objects):
 c=bpy.data.collections.get('ASSET '+ob['asset']) or bpy.data.collections.new('ASSET '+ob['asset'])
 if c.name not in scene.collection.children:scene.collection.children.link(c)
 for owner in list(ob.users_collection):owner.objects.unlink(ob)
 c.objects.link(ob)
 # Display source families side-by-side; independent mesh-space origins for linking/engine export.
 gallery={'fixture':(-2.05,1.05,.03),'truss':(0.,1.05,.04),'banquette':(2.10,1.05,.0),'tea_table':(-2.27,-1.30,0.),'paper_lantern':(0.,-1.30,.42),'gate_lintel':(2.49,-1.30,.11)}
 ob.location=gallery[ob['asset']]
scene['scope']='6 family sources; high family gallery with individual tier collections. Deterministic original geometry. Godot receives LOD0/1 only.'
bpy.ops.wm.save_as_mainfile(filepath=str(assets/'Club_H1_meshmasters.blend'),compress=True)
(QA/'mesh_stats.json').write_text(json.dumps(stats,indent=1));print('HP_MESH_COMPLETE',stats)
