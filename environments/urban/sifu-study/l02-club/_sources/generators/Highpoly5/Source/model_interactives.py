from pathlib import Path
R=Path(__file__).resolve().parents[2];lib=(R/'Highpoly/Source/sculpt_club.py').read_text();exec(compile(lib[:lib.index('def seat_top')],'<own primitive lib>','exec'));H=R/'Highpoly5';QA=H/'QA';game=R/'Godot/high5';assets=H/'Meshes';texdir=H/'Materials'
families=['cage_pendant','gallery_rail','chest_shell','hinged_lid'];tiers=['HI','LOD0','LOD1'];registry={};parts=[]
for name,h,rough,metal in [('emberwood','764C43',.64,.11),('oxblood','713D3B',.52,.11),('edgegold','AC865A',.55,.49),('blackened','373336',.71,.20),('dowel','B58B69',.68,.16),('diffuser','ECD5AF',.77,0),('umber','4B3836',.74,.04),('liner','392D37',.93,.00)]:
 m=bpy.data.materials.new('H5_'+name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');m.diffuse_color=(*color(h),1);bs.inputs['Base Color'].default_value=(*color(h),1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if name=='diffuser':bs.inputs['Emission Color'].default_value=(*color('F7D69A'),1);bs.inputs['Emission Strength'].default_value=1.65
 M[name]=m
def rect(n,w,d,z1,z2,mat,offset=(0,0),s=1.0):
 x,y=offset;vs=[(x+u*w*.5*f,y+v*d*.5*f,z) for z,f in [(z1,1.),(z2,s)] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]];return mesh(n,vs,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i)for i in range(4)],mat)
def cage_pendant():
 if t=='LOD1':
  rect('far emissive rounded rectangle',.183,.183,.044,.285,'diffuser',s=1.13)
  for sx in (-1,1):
   for sy in (-1,1):rect('single far dark upright',.019,.019,.024,.303,'blackened',(sx*.131,sy*.131))
  rect('far floor plate',.26,.26,.015,.037,'blackened')
  rect('far stepped roof',.33,.33,.298,.350,'blackened',s=.73)
  band('far suspension neck',[(.348,.023,.023),(.378,.014,.014)],'blackened',6)
  return
 # White diffuser in an actually open cage. Crown stays within the old single-lantern silhouette.
 rect('interior luminous paper / four-sided',.181,.181,.044,.284,'diffuser',s=1.13)
 for x in (-1,1):
  for y in (-1,1):
   pipe('tapered corner frame',[(x*.123,y*.123,.029),(x*.127,y*.127,.151),(x*.138,y*.138,.301)],.0095,'blackened',12 if hi else 7 if t=='LOD0' else 4)
   if t!='LOD1':
    pipe('folded spike crown',[(x*.135,y*.130,.299),(x*.149,y*.140,.323),(x*.160,y*.152,.355)],.0079,'blackened',8 if hi else 5)
 for z,sz in [(.020,.253),(.043,.258),(.294,.287),(.310,.295)]:
  for sy in (-1,1):
   box('door ring cross brace',(0,sy*sz*.5,z),(sz,.013,.016),'blackened',.003)
   box('door ring side brace',(sy*sz*.5,0,z),(.013,sz,.016),'blackened',.003)
 rect('stepped lantern roof',.330,.330,.313,.343,'blackened',s=.73)
 if t!='LOD1':
  rect('top embossed tier',.238,.238,.343,.356,'edgegold',s=.83)
  for j in range(3 if hi else 2):
   xx=(-.5 if not hi else -1)*.057+j*.057
   box('vented bottom grille',(xx,0,.019),(.008,.241,.009),'blackened',.001)
 band('suspension neck',[(.347,.025,.025),(.355,.027,.027),(.365,.018,.018),(.378,.014,.014)],'blackened',rings)
 if hi:
  for sy in (-1,1):
   for sx in (-1,1):band('corner rivet',[(.308,.0045,.0045),(.315,.0045,.0045)],'edgegold',12,(sx*.124,sy*.124,0))
def gallery_rail():
 # Source: 10 positions span 14.75m, top originally only 75mm deep.
 for j in range(10):
  x=-7.375+j*14.75/9
  rect('baluster / foot',.071,.068,0,.073,'umber',(x,0),.88)
  rect('tapered railing stile',.064,.062,.062,.950,'emberwood',(x,0),.83)
  if t!='LOD1':
   box('shouldered cap',(x,0,.915),(.066,.065,.083),'emberwood',.005)
   if hi:
    for sy in (-1,1):
     pipe('flush pegged mortise',[(x,sy*.032,.526),(x,sy*.035,.526)],.012,'dowel',16)
     pipe('flush top peg',[(x,sy*.030,.910),(x,sy*.033,.910)],.008,'dowel',16)
  if j<9:
   x2=x+14.75/9;L=x2-x;cx=(x+x2)/2
   box('housed middle rail',(cx,0,.553),(L,.050,.051),'umber',.008,.015)
   # Captured site has a sparse open opening (no invented close lattice or extra blocker).
   if hi:box('long grain catch',(cx,.024,.556),(L-.14,.003,.006),'emberwood',.0008)
 # Faceted continuous hand grip swept across the room, not nine isolated cubes.
 profile=[(-.0375,.988),(-.039,.998),(-.035,1.024),(-.020,1.055),(0,1.063),(.020,1.055),(.035,1.024),(.039,.998),(.0375,.988)]
 vs=[(x,y,z)for x in (-7.375,7.375)for y,z in profile];N=len(profile);fs=[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)];mesh('continuous handrail section',vs,[f[::-1] for f in fs],'emberwood')
 if t!='LOD1':
  for j in (3,6):
   x=-7.375+j*14.75/9;box('thin handgrip scarf seam',(x,0,1.022),(.011,.077,.059),'umber',.0018)
def chest_shell():
 box('bottom / actual open cavity',(0,0,.031),(.705,.476,.062),'umber',.008,.016)
 for sy in (-1,1):
  box('front/rear lacquered panel',(0,sy*.223,.158),(.708,.034,.260),'oxblood',.007,.011)
  if t!='LOD1':
   for z in (.066,.252):box('inset beading',(0,sy*.238,z),(.647,.006,.011),'emberwood',.0018)
 for sx in (-1,1):
  box('short frame side',(sx*.337,0,.158),(.032,.427,.260),'oxblood',.007,.011)
  if t!='LOD1':
   for sy in (-1,1):box('reinforced corner band',(sx*.335,sy*.225,.153),(.021,.021,.267),'edgegold',.003)
 box('recessed interior lining',(0,0,.068),(.651,.404,.019),'liner',.0025,.012)
 for sy in (-1,1):box('opening rim',(0,sy*.227,.288),(.713,.034,.014),'umber',.003)
 for sx in (-1,1):box('opening rim',(sx*.341,0,.288),(.031,.420,.014),'umber',.003)
 box('fixed clasp backplate',(0,-.243,.196),(.080,.020,.067),'edgegold',.004,.008)
 if t!='LOD1':
  pipe('hasp staple',[(0,-.253,.183),(0,-.263,.191),(0,-.263,.205),(0,-.253,.211)],.0045,'blackened',7)
  for x in (-.230,.230):pipe('fixed hinge socket',[(x-.025,.237,.282),(x+.025,.237,.282)],.013,'edgegold',16 if hi else 8)
 if hi:
  for x in [-.302,-.269,.269,.302]:
   for sy in (-1,1):pipe('flush nailhead',[(x,sy*.239,.089),(x,sy*.242,.089)],.0045,'edgegold',12)
def hinged_lid():
 # Rear hinge at local 0; front extends towards -Y. One mesh for both states.
 legs=[(-.497,.013),(-.454,.043),(-.352,.069),(-.240,.075),(-.124,.070),(-.042,.046),(.027,.015)]
 vs=[(x,y,z)for x in (-.370,.370) for y,z in legs];N=len(legs);fs=[(j,N+j,N+j+1,j+1)for j in range(N-1)];top=len(vs);vs=vs+[(x,y,-.005) for x,y,z in vs];fs+=list(tuple(i+top for i in f[::-1])for f in fs[:]);edge=[*range(N),*range(2*N-1,N-1,-1)]
 for j,a in enumerate(edge):bb=edge[(j+1)%len(edge)];fs.append((a,bb,bb+top,a+top))
 mesh('shallow arched lacquer lid',vs,fs,'oxblood')
 for x in (-.273,.273):
  path=[(x,y,z+.001) for y,z in legs];pipe('bent lid strap',path,.009,'edgegold',8 if hi else 5 if t=='LOD0' else 4)
 box('moving hasp tongue',(0,-.495,-.016),(.045,.016,.064),'edgegold',.003,.006)
 for x in (-.230,.230):pipe('moving hinge barrel',[(x-.040,0,0),(x+.040,0,0)],.014,'edgegold',rings)
 if t!='LOD1':
  for sy in (-.41,-.08):box('underside batten',(0,sy,-.008),(.666,.026,.014),'umber',.003)
 if hi:
  for x in (-.273,.273):
   for y,z in legs[1:-1]:band('strap peen',[(z+.006,.005,.005),(z+.011,.004,.004)],'blackened',12,(x,y,0))
FUN=locals().copy();script=lib[lib.index('for fam in families:'):];a=script.index(" gallery={'fixture'");b=script.index(" ob.location=gallery");script=script[:a]+" gallery={'cage_pendant':(-2.,-1.65,0.),'gallery_rail':(0.,.80,0.),'chest_shell':(0.,-1.65,0.),'hinged_lid':(1.2,-1.40,.05)}\n"+script[b:];script=script.replace("  top=FUN[fam]();","  if t=='LOD0':corners=1\n  top=FUN[fam]();").replace('Club_H1_meshmasters.blend','Club_H5_interactives.blend').replace('6 family sources','four component masters for three object families')
exec(compile(script,'<H5 build>','exec'))
