"""H2 six new sculpt families on H1. Original shapes; no external binary assets."""
from pathlib import Path
R=Path(__file__).resolve().parents[2];lib=(R/'Highpoly/Source/sculpt_club.py').read_text()
# Use our own H1 parametric metre mesh toolkit. Only the local palette/primitive helpers (no H1 build steps).
exec(compile(lib[:lib.index('def seat_top')],'<local_h1_toolkit>','exec'))
H=R/'Highpoly2';game=R/'Godot/high2';QA=H/'QA';assets=H/'Meshes';texdir=H/'Materials'
families=['food_cart','bar_bottle','register','leather_bag'];tiers=['HI','LOD0','LOD1'];registry={};parts=[]
for name,h,rough,met in [('pewter','94ABB7',.42,.59),('lacquer','517881',.46,.24),('grip','333239',.85,.02),('maroon','763F4D',.7,0),('binding','AD7371',.70,0),('glassgreen','56858B',.28,.14),('glassamber','9C6254',.32,.13),('label','DAC7A1',.79,0),('monitor','6D9993',.39,.15),('lidzinc','7B8D90',.52,.56)]:
 m=bpy.data.materials.new('H2_'+name);m.diffuse_color=(*color(h),1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color(h),1);bs.inputs['Metallic'].default_value=met;bs.inputs['Roughness'].default_value=rough;M[name]=m
M['maroonB']=M['maroon'].copy();M['maroonB'].name='H2_bag_baked'
mo=M['maroon'].copy();mo.name='H2_service_canopy';M['canopy']=mo;m=mo.node_tree.nodes.get('Principled BSDF');m.inputs['Base Color'].default_value=(*color('AB615D'),1);m.inputs['Emission Color'].default_value=(*color('A66262'),1);m.inputs['Emission Strength'].default_value=.24;mo.diffuse_color=(*color('AB615D'),1)
def tor(n,x,y,z,rx,ry,tube,mat,N=None,mode='xy'):
 pts=[];NN=N or (48 if hi else 20 if t=='LOD0' else 12)
 for j in range(NN):
  a=2*pi*j/NN;pts.append((x+rx*cos(a),y+ry*sin(a),z) if mode=='xy' else (x+rx*cos(a),y,z+ry*sin(a)))
 return pipe(n,pts,tube,mat,9 if hi else 6 if t=='LOD0' else 4,True)
def food_cart():
 # Mobile kitchen with paired wheels, removable pot, independently modeled drawer apron and folded metal canopy edges.
 for x in (-.79,.79):
  for y in (-.34,.34):
   tor('caster / tyre',x,y,.128,.104,.104,.024,'grip',mode='xz')
   pipe('wheel hub',[(x,y-.047,.128),(x,y+.047,.128)],.052,'nickel',rings)
   if t!='LOD1':
    for off in (-.042,.042):pipe('swivel fork',[(x-.025,y+off,.223),(x,y+off,.121)],.016,'nickel')
   box('caster block',(x,y,.247),(.16,.13,.06),'gunmetal',.009)
 box('metal carcass',(0,0,.842),(1.976,.945,1.099),'lacquer',.038,.053)
 box('folded base lip',(0,0,.320),(2.004,.951,.083),'gunmetal',.012)
 box('stainless service counter',(0,0,1.416),(2.012,.970,.059),'pewter',.015,.052)
 for y in [-.479,.479]:
  if t!='LOD1':
   for x in (-.476,.476):
    box('front drawer shadow',(x,y,.99),(.894,.014,.615),'ink',.006)
    box('press-formed drawer panel',(x,y*1.024,.998),(.873,.018,.591),'lacquer',.007,.042)
    py=y*1.068
    pipe('loop handle',[(x-.120,y*1.04,1.18),(x-.103,py,1.201),(x+.103,py,1.201),(x+.120,y*1.04,1.18)],.012,'nickel')
 for x in (-.869,.869):
  pipe('roof post',[(x,0,1.34),(x,0,2.495)],.028,'pewter',rings)
  if t!='LOD1':
   for y in (-.39,.39):pipe('canopy stay',[(x,0,2.282),(x,y,2.462)],.014,'pewter')
 # Normal and underside silhouette: bent and seamed sheet, not solid cuboid.
 xy=[(-.67,-.07),(-.63,-.034),(-.47,-.020),(0,.05),(.47,-.020),(.63,-.034),(.67,-.07)]
 vs=[(x,y,2.455+z) for x in (-1.20,1.2) for y,z in xy];N=len(xy);fs=[(j,N+j,N+j+1,j+1) for j in range(N-1)]
 T=len(vs);vs=vs+[(x,y,z-.012) for x,y,z in vs];fs+=list(tuple(v+T for v in f[::-1]) for f in fs[:]);border=[*range(N),*range(2*N-1,N-1,-1)]
 for ix,ia in enumerate(border):
  ib=border[(ix+1)%len(border)];fs.append((ia,ib,ib+T,ia+T))
 mesh('folded roof skin double sheet',vs,fs,'canopy'); 
 for sy in (-.66,.66):box('rolled long lip',(0,sy,2.397),(2.4,.045,.065),'maroon',.01)
 if t!='LOD1':
  for x in (-1.17,0,1.17):pipe('roof break seam',[(x,y,2.46+z) for y,z in xy],.009,'nickel')
 # recognisable pot silhouette: belly, rim, nested lid, arched handle, side grips
 x=.58;z=1.47
 band('soup vat',[(z,.165,.165),(z+.024,.219,.219),(z+.238,.222,.222),(z+.252,.242,.242),(z+.272,.224,.224)],'pewter',rings,(x,0,0))
 band('domed removable lid',[(z+.267,.237,.237),(z+.283,.239,.239),(z+.302,.186,.186),(z+.32,.082,.082)],'lidzinc',rings,(x,0,0))
 pipe('lid handle',[(x-.064,0,z+.306),(x-.046,0,z+.358),(x+.046,0,z+.358),(x+.064,0,z+.306)],.011,'grip')
 for k in range(4):
  xx=-.678+k*.205;band('ingredient jar',[(1.45,.077,.077),(1.47,.09,.09),(1.59,.09,.09),(1.602,.095,.095),(1.616,.089,.089)],'lidzinc',min(32,rings),(xx,-.045,0))
 if hi:
  for k in range(13):
   y=-.337+k*.056;box('double folded end louver',(-.992,y,.726),(.016,.031,.225),'gunmetal',.006)
def bar_bottle():
 # Opaque graphic glass rather than layered transparency on a mobile backbar. The profile and rolled base are geometry.
 profile=[(0,.052,.052),(.005,.062,.062),(.016,.065,.065),(.035,.0645,.0645),(.196,.0645,.0645),(.213,.061,.061),(.235,.048,.048),(.25,.030,.030),(.264,.023,.023),(.322,.022,.022),(.330,.027,.027),(.346,.027,.027),(.352,.023,.023)]
 if t=='LOD1':profile=[profile[k] for k in (0,2,4,7,9,11,12)]
 ring=64 if hi else 12 if t=='LOD0' else 7
 band('blown glass / base to lip',profile,'glassgreen',ring,smooth=True)
 band('label sleeve',[(.050,.065,.065),(.059,.0654,.0654),(.150,.0654,.0654),(.157,.065,.065)],'label',ring)
 if t!='LOD1':
  band('label foot',[(.066,.0656,.0656),(.073,.0656,.0656)],'glassamber',ring)
  band('rolled metal cap',[(.335,.027,.027),(.339,.029,.029),(.354,.029,.029),(.36,.026,.026)],'copper',ring)
 if hi:
  for j in range(16):
   a=2*pi*j/16;pipe('cap crimp',[(.029*cos(a),.029*sin(a),.34),(.029*cos(a),.029*sin(a),.351)],.0015,'gold',5)
def register():
 box('weighted foot',(0,0,.031),(.509,.365,.062),'gunmetal',.014,.036)
 # Physical sloped keyboard face visible without textures.
 vs=[(-.25,-.179,.045),(.25,-.179,.045),(.25,.179,.045),(-.25,.179,.045),(-.249,-.165,.1),(.249,-.165,.1),(.249,.164,.185),(-.249,.164,.185)]
 mesh('wedge / key housing',vs,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'steel')
 for j in range(4 if t!='LOD1' else 2):
  for i in range(6 if t!='LOD1' else 3):
   x=-.126+i*(.046 if t!='LOD1' else .091);y=-.115+j*(.042 if t!='LOD1' else .084);z=.1+(y+.165)*.259
   if hi:box('keycap',(x,y,z+.014),(.036,.029,.018),'ink' if (j!=2 or i!=5) else 'paper',.005)
   else:
    w=.018 if t!='LOD1' else .036;hh=.0145;outline=[(-w+.003,-hh),(w-.003,-hh),(w,-hh+.003),(w,hh-.003),(w-.003,hh),(-w+.003,hh),(-w,hh-.003),(-w,-hh+.003)]
    vv=[(x+xx*f,y+yy*f,z+dz) for dz,f in [(0,1.),(.016,.86)] for xx,yy in outline]
    mesh('chamfered mobile key',vv,[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(a,(a+1)%8,8+(a+1)%8,8+a) for a in range(8)],'ink' if (j!=2 or i!=5) else 'paper')
 pipe('display neck',[(0,.103,.120),(0,.126,.327)],.025,'gunmetal')
 box('display bezel',(0,.123,.323),(.454,.068,.209),'gunmetal',.012,.027)
 box('backlit register LCD',(0,.084,.324),(.395,.015,.155),'monitor',.004,.012)
 if t!='LOD1':
  for j in range(3):box('broad display glyph',(-.059+j*.069,.074,.332),(.041,.002,.009),'gold',.0004)
def leather_bag():
 n=80 if hi else 28 if t=='LOD0' else 12;h=66 if hi else 16 if t=='LOD0' else 8;vs=[];fs=[];uv=[]
 for i in range(h+1):
  f=i/h;z=f*1.46;rr=.358*(.83+.17*sin(pi*f)**.44)
  for j in range(n):
   a=j/n*2*pi;delta=0
   if hi:
    for kk in range(7):
     b=2*pi*kk/7+sin(kk*2.39)*.13;ac=abs((a-b+pi)%(2*pi)-pi);delta-=.009*exp(-((ac-.10*sin(f*8))/.046)**2)*(.20+.8*abs(2*f-1)**2)
    delta+=.003*sin(10*a+7*f)*sin(2*pi*f)*(.25+abs(2*f-1))
   vs.append(((rr+delta)*cos(a),(.97*rr+delta)*sin(a),z));uv.append((j/n,f))
 fs.append(tuple(reversed(range(n))))
 for i in range(h):fs.extend([(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)for j in range(n)])
 fs.append(tuple(range(h*n,(h+1)*n)));body=mesh('slumped stitched leather panels',vs,fs,'maroon' if hi else 'maroonB',True);layer=body.data.uv_layers.active.data
 for p in body.data.polygons:
  if p.index==0 or p.index==len(fs)-1:
   for li in p.loop_indices:
    v=vs[body.data.loops[li].vertex_index];layer[li].uv=(.25+v[0]*.1 if p.index==0 else .75+v[0]*.1,.05+v[1]*.1)
  else:
   idx=p.index-1;j=idx%n;row=idx//n
   for li,(u,v) in zip(p.loop_indices,[(j/n,row/h),((j+1)/n,row/h),((j+1)/n,(row+1)/h),(j/n,(row+1)/h)]):layer[li].uv=(.02+u*.96,.12+v*.86)
 for z,r in ((.039,.317),(.12,.338),(1.35,.338),(1.422,.317)):
  band('upper and lower rolled cuff',[(z-.012,r-.004,(r-.004)*.97),(z-.009,r,r*.97),(z+.008,r,r*.97),(z+.012,r-.004,(r-.004)*.97)],'binding' if z in(.039,1.422) else 'grip',rings)
 for j in range(4):
  a=2*pi*j/4+.36;px=.288*cos(a);py=.288*sin(a)
  pipe('integrated hanging strap',[(px,py,1.415),(.89*px,.89*py,1.495),(.40*px,.40*py,1.675),(.064*cos(a),.064*sin(a),1.785)],.016 if t=='LOD1' else .019,'grip')
 tor('closed suspension swivel',0,0,1.816,.066,.066,.012,'nickel',mode='xz')
 if t!='LOD1':
  for j in range(6):
   a=2*pi*j/6+.06;pts=[]
   for i in range(15):
    f=.037+.926*i/14;r=.358*(.83+.17*sin(pi*f)**.44)+.001;pts.append((r*cos(a),.97*r*sin(a),f*1.46))
   pipe('vertical welt',pts,.004,'binding',7 if hi else 4)
 return body
bakes=lib[lib.index('def savebake'):lib.index('for fam in families:')].replace('Cushion_tangent_GL_256','Bag_tangent_GL_256').replace('.055','.014').replace('.095','.032')
exec(compile(bakes,'<local_bake>','exec'))
FUN=locals().copy()
# H1 build loop is shared after its registration marker; use H2 gallery and output filename only.
script=lib[lib.index('for fam in families:'):]
script=script.replace("gallery={'fixture':(-2.05,1.05,.03),'truss':(0.,1.05,.04),'banquette':(2.10,1.05,.0),'tea_table':(-2.27,-1.30,0.),'paper_lantern':(0.,-1.30,.42),'gate_lintel':(2.49,-1.30,.11)}","gallery={'food_cart':(-1.8,.9,0.),'bar_bottle':(.3,.9,0.),'register':(1.25,.9,0.),'leather_bag':(2.65,.9,0.)}").replace('Club_H1_meshmasters.blend','Club_H2_meshmasters.blend').replace('6 family sources','4 additional family sources')
script=script.replace("fam=='banquette'","fam=='leather_bag'").replace('MAT_face_baked','H2_bag_baked')
exec(compile(script,'<local_h2_build>','exec'))
