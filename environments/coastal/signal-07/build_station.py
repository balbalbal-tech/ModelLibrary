import bpy, math, random, os, sys
from mathutils import Vector
from mathutils.noise import noise_vector
from math import sin,cos,pi
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=os.path.abspath(A[0] if A else '.'); MODE=A[1] if len(A)>1 else 'preview'
SEED=int(os.getenv('SIGNAL_SEED','37')); random.seed(SEED)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.unit_settings.system='METRIC'
G={}
for name in ('01 Diorama','02 Coast and tide','03 Station structure','04 Gantry and handrails','05 Signal equipment','06 Weathering and props','07 Studio'):
 c=bpy.data.collections.new(name);S.collection.children.link(c);G[name[:2]]=c
def bind(o,name,grp,mat=None):
 o.name=name
 for c in list(o.users_collection): c.objects.unlink(o)
 G[grp].objects.link(o)
 if mat: o.data.materials.append(mat)
 return o
def mat(name,col,rough=.5,metal=0,light=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=light
 return m
def proc(name,cl,rough,metal,scale=4,fine=85,amount=.12,dist=.055,stretch=(1,1,1)):
 m=mat(name,cl[1],rough,metal)
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 tx=n.new('ShaderNodeTexCoord');tx.location=(-850,30)
 v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=stretch;v.location=(-680,100);l.new(tx.outputs['Object'],v.inputs[0])
 a=n.new('ShaderNodeTexNoise');a.location=(-490,150);a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=4;l.new(v.outputs[0],a.inputs['Vector'])
 cr=n.new('ShaderNodeValToRGB');cr.location=(-250,170)
 for e,(pos,co) in zip([cr.color_ramp.elements[0],cr.color_ramp.elements.new(.51),cr.color_ramp.elements[1]],[(.18,cl[0]),(.51,cl[1]),(.82,cl[2])]): e.position=pos;e.color=(*co,1)
 l.new(a.outputs['Fac'],cr.inputs[0]);l.new(cr.outputs[0],p.inputs['Base Color'])
 b=n.new('ShaderNodeTexNoise');b.location=(-495,-170);b.inputs['Scale'].default_value=fine;b.inputs['Detail'].default_value=2;l.new(tx.outputs['Object'],b.inputs['Vector'])
 c=n.new('ShaderNodeBump');c.location=(-20,-140);c.inputs['Strength'].default_value=amount;c.inputs['Distance'].default_value=dist;l.new(b.outputs['Fac'],c.inputs['Height']);l.new(c.outputs[0],p.inputs['Normal'])
 rm=n.new('ShaderNodeMapRange');rm.location=(-245,-10);rm.inputs[3].default_value=max(.04,rough-.15);rm.inputs[4].default_value=min(.99,rough+.13);l.new(a.outputs['Fac'],rm.inputs[0]);l.new(rm.outputs[0],p.inputs['Roughness'])
 return m
rock=proc('R01 | Stratified basalt',[(.023,.035,.038),(.091,.126,.127),(.27,.30,.26)],.82,.04,3.7,62,.34,.075,(.85,.85,3.1))
wet=proc('R02 | Wet tidal stone',[(.013,.027,.029),(.05,.095,.091),(.123,.159,.125)],.57,.07,3,48,.26,.055,(.85,.85,2.8))
land=proc('R03 | Salt and ochre soil',[(.051,.064,.028),(.17,.163,.084),(.34,.29,.15)],.88,0,3.8,52,.39,.12)
conc=proc('C01 | Board-formed salt concrete',[(.18,.203,.188),(.41,.415,.335),(.58,.588,.495)],.78,0,3.7,112,.31,.033,(1.4,1.4,.48))
trim=proc('C02 | Pale stone coping',[(.23,.24,.21),(.44,.46,.41),(.64,.63,.51)],.77,0,4,85,.2,.035)
dark=proc('M01 | Graphite steel',[(.018,.043,.048),(.054,.086,.091),(.18,.22,.22)],.47,.62,5,97,.19,.018)
red=proc('M02 | Oxide red, weathered marine enamel',[(.08,.045,.029),(.38,.117,.055),(.61,.25,.108)],.49,.44,5,110,.27,.025,(1.1,1.1,.53))
rust=proc('M03 | Oxidized edges',[(.065,.033,.016),(.22,.082,.032),(.42,.19,.087)],.74,.27,7,90,.28,.026)
cream=mat('M04 | Old ivory identification paint',(.68,.60,.43),.78)
yellow=mat('M05 | Safety ochre',(.62,.31,.047),.51,.35)
black=mat('M06 | Weathered rubber',(.021,.028,.025),.9)
steel=mat('M07 | Exposed galvanized fasteners',(.31,.40,.39),.34,.72)
lamp=mat('L01 | Amber Fresnel core',(1,.32,.052),.32,.13,2.5)
lightpane=proc('L02 | Translucent warm glazing',[(.18,.055,.015),(.63,.28,.06),(.84,.53,.18)],.29,.19,5.5,50,.12,.019,(5,5,.45))
p=lightpane.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.26,.035,1);p.inputs['Emission Strength'].default_value=.57
glass=mat('L03 | Smoked blue-green window',(.033,.085,.087),.22,.32)
sea=proc('W01 | Cold marine surface',[(.008,.06,.066),(.018,.158,.17),(.044,.252,.234)],.24,.19,1.45,37,.25,.07,(.8,1.9,1))
foam=mat('W02 | White spindrift',(.66,.84,.76),.54,.08)
foam2=mat('W03 | Receding sea foam',(.16,.43,.42),.59,.05)
base=mat('D01 | Charcoal display plinth',(.018,.034,.042),.44,.24)
stripe=mat('D02 | Brushed copper trim',(.31,.133,.069),.39,.63)
stage=mat('D03 | Slate studio sweep',(.030,.055,.070),.77)
def bevel(o,w=.04,segs=3):
 if w:
  b=o.modifiers.new('Machined edge radii','BEVEL');b.width=w;b.segments=segs
  b=o.modifiers.new('Face weighted normals','WEIGHTED_NORMAL');b.keep_sharp=True
 return o
def mesh(name,verts,faces,m,grp):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 return bind(bpy.data.objects.new(name,me),name,grp,m)
def box(n,p,d,m,g,be=.045,rot=0):
 x,y,z=[q*.5 for q in d]; v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 o=mesh(n,v,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m,g);o.location=p;o.rotation_euler.z=rot;return bevel(o,be)
def cyl(n,p,r,d,m,g,sides=24,r2=None,be=.018):
 if r2 is None:r2=r
 v=[(cos(2*pi*i/sides)*k,sin(2*pi*i/sides)*k,z) for z,k in [(-d/2,r),(d/2,r2)] for i in range(sides)]
 f=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
 o=mesh(n,v,f,m,g);o.location=p
 for q in list(o.data.polygons)[2:]:q.use_smooth=sides>12
 return bevel(o,be,2)
def line(n,a,b,r,m,g,sides=12):
 v=Vector(b)-Vector(a);o=cyl(n,(Vector(a)+Vector(b))/2,r,v.length,m,g,sides,be=0);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def curve(n,pts,r,m,g):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.resolution_u=3;d.bevel_depth=r;d.bevel_resolution=2
 spl=d.splines.new('POLY');spl.points.add(len(pts)-1)
 for q,p in zip(spl.points,pts):q.co=(*p,1)
 return bind(bpy.data.objects.new(n,d),n,g,m)
def label(n,txt,loc,size,m,rot,grp='06'):
 d=bpy.data.curves.new(n,'FONT');d.body=txt;d.size=size;d.extrude=.0012;d.space_character=1.04
 o=bind(bpy.data.objects.new(n,d),n,grp,m);o.location=loc;o.rotation_euler=rot;return o
def widen(n,z0,z1,w0,w1,d0,d1,m,g,xy=(0,0),edge=.08):
 v=[(xy[0]+q*x*.5,xy[1]+s*y*.5,z) for z,x,y in [(z0,w0,d0),(z1,w1,d1)] for q,s in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return bevel(mesh(n,v,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m,g),edge)
# Profiled collectible-display base; the water fits over the black ledge.
box('Machined plinth',(0,0,-.73),(15.6,12.4,.70),base,'01',.19)
box('Copper perimeter seam',(0,0,-.42),(15.48,12.28,.065),stripe,'01',.072)
box('Upper water tray',(0,0,-.30),(15.4,12.2,.21),base,'01',.075)
box('Maker plate',(3.12,-6.202,-.68),(4.2,.055,.344),base,'01',.043)
label('Plinth inscription','NORTH REACH   /   SIGNAL 07',(1.32,-6.237,-.731),.139,cream,(pi/2,0,0),'01')
for x in (1.16,5.1):line('Plate rivet',(x,-6.247,-.675),(x,-6.223,-.675),.031,stripe,'01',8)
def swell(x,y):return -.115+.027*sin(3.1*x+2.1*y)+.021*sin(5.4*y-.82*x)+.012*sin(9.7*y+5.1*x)
nx,ny=112,95
v=[(x,y,swell(x,y)) for j in range(ny+1) for i in range(nx+1) for x,y in [(15.25*(i/nx-.5),12.04*(j/ny-.5))]]
f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
o=mesh('Shallow tidal surface',v,f,sea,'02')
for q in o.data.polygons:q.use_smooth=True
OX,OY=-.8,.62
def radii(a):return (5.33*(1+.075*sin(3*a+.2)+.07*cos(6*a)),3.92*(1+.10*cos(3*a-.4)+.06*sin(5*a)))
def shore(a,r):
 x,y=radii(a);return (OX+x*cos(a)*r,OY+y*sin(a)*r)
R,N=11,84
v=[(OX,OY,1.48)]
for j in range(1,R+1):
 r=j/R
 for i in range(N):
  a=2*pi*i/N;x,y=shore(a,r)
  h=1.42-1.68*r**3.8+.17*sin(x*1.2+y*.65)*r+.16*sin(4*a+3*r)*r**1.8
  v.append((x,y,h))
f=[(0,1+i,1+(i+1)%N) for i in range(N)]
for j in range(R-1):
 for i in range(N):
  a=1+j*N+i;b=1+j*N+(i+1)%N;f.append((a,a+N,b+N,b))
o=mesh('Layered island ground',v,f,land,'02')
for p in o.data.polygons:p.use_smooth=True
def crag(p,xyz,rot,m):
 n=random.choice((6,7,8));v=[];levels=[(-1,.84),(-.44,1),(.2,.91),(.77,.66),(1,.36)]
 for k,(h,r) in enumerate(levels):
  for i in range(n):
   a=2*pi*i/n;b=r*random.uniform(.79,1.18)
   v.append((xyz[0]*(cos(a)*b+.17*h),xyz[1]*(sin(a)*b-.08*h),xyz[2]*(h+random.uniform(-.15,.15))))
 f=[tuple(reversed(range(n))),tuple(range((len(levels)-1)*n,len(levels)*n))]
 for k in range(len(levels)-1):
  for i in range(n):
   a=k*n+i;b=k*n+(i+1)%n;c=b+n;d=a+n
   f.extend([(a,b,d),(b,c,d)] if (i+k)%2 else [(a,b,c),(a,c,d)])
 o=mesh('Basalt fracture',v,f,m,'02');o.location=p;o.rotation_euler=(random.uniform(-.18,.18),random.uniform(-.26,.26),rot)
 return bevel(o,.028,2)
for i in range(126):
 a=random.uniform(0,2*pi); rr=random.uniform(.75,1.05);x,y=shore(a,rr)
 if -2.1<a-2*pi<-1.2 and x>-2 and x<.1 and y<-1.7:continue
 k=random.uniform(.50,1.05) if i<52 else random.uniform(.12,.51)
 h=max(.02,1.08-rr**7+random.uniform(-.18,.11))
 crag((x,y,h),(k,random.uniform(.59,1.12)*k,random.uniform(.48,.96)*k),a+random.random(),wet if rr>.93 else rock)
for i in range(52):
 a=random.uniform(0,2*pi); rr=random.uniform(.37,.83);x,y=shore(a,rr)
 if -2.55<x<4.0 and -1.65<y<2.1:continue
 k=random.uniform(.13,.57);crag((x,y,1.39-1.4*rr**4),(k,k*.82,k*.60),a,rock)
# Broken arcs of foam follow the island instead of forming a uniform ring.
for i in range(92):
 a=random.uniform(0,2*pi); d=random.uniform(.018,.105);rr=random.uniform(.93,1.18)
 if i<34 and cos(a)<-.25:continue
 pts=[]
 for j in range(10):
  q=j/9;t=a+d*q
  x,y=shore(t,rr+.012*sin(q*4+i));x+=.13*sin(t*14+i)*sin(pi*q)
  if abs(x)>7.54 or abs(y)>5.93:break
  pts.append((x,y,swell(x,y)+.012))
 if len(pts)>3:curve('Fragmented tide lace',pts,random.uniform(.009,.023),foam if i%4==0 else foam2,'02')
# Main reinforced tower.
X,Y=-.92,.48
def bx(n,x,y,z,d,m,g='03',b=.04):return box(n,(X+x,Y+y,z),d,m,g,b)
bx('Stepped foundation, lowest',0,0,1.49,(4.15,3.93,.37),rock)
bx('Reinforced foundation curb',0,0,1.77,(3.77,3.64,.32),trim)
bx('Masonry plinth',0,0,2.04,(3.44,3.31,.24),conc)
widen('Tapered reinforced concrete core',2.12,6.43,2.84,1.83,2.56,1.88,conc,'03',(X,Y),.10)
for fct in (-1,1):
 for y in (-1.12,1.12):
  widen('Cast-in-place corner pier',2.2,6.40,.31,.145,.33,.14,trim,'03',(X+fct*1.04,Y+y*.81),.042)
for z,dw,dd in ((2.75,2.80,2.51),(3.62,2.58,2.43),(4.46,2.36,2.24),(5.28,2.18,2.11),(6.02,2.0,1.99)):
 bx('Formwork joint',0,0,z,(dw,dd,.027),rust,'03',.007)
for z in (4.14,5.31):
 bx('Inset ventilation surround',.33,-1.18+(z-4.14)*.072,z,(.61,.16,.31),dark)
 for j in (-1,0,1):bx('Vent louver',.33,-1.281+(z-4.14)*.072,z+j*.067,(.50,.053,.025),steel,'06',.006)
bx('Control hall entry reveal',0,-1.32,2.82,(1.09,.21,1.73),dark)
bx('Gasketed access door',0,-1.449,2.80,(.85,.078,1.53),red)
bx('Wire glass vision slot',0,-1.50,3.14,(.40,.024,.25),glass,'06',.018)
for q in (-.15,-.075,0,.075,.15):bx('Window security wire',q,-1.516,3.14,(.011,.012,.19),steel,'06',.002)
bx('Kick plate',0,-1.503,2.19,(.76,.024,.18),dark,'06')
for z in (2.3,3.08):bx('Heavy barrel hinge',-.38,-1.525,z,(.084,.053,.17),steel,'06')
line('Latch handle',(X+.27,Y-1.56,2.78),(X+.41,Y-1.56,2.78),.031,steel,'06')
label('Painted station number','07',(X-.82,Y-1.205,4.58),.48,cream,(pi/2,0,0))
bx('Concrete canopy',0,-1.53,3.81,(1.51,.78,.17),trim)
bx('Entry light fixture',0,-1.86,3.68,(.28,.13,.12),dark,'06')
bx('Entry amber diffuser',0,-1.931,3.664,(.21,.021,.066),lamp,'06',.018)
for i in range(5):
 bx('Entry stair '+str(i),0,-1.72-.18*i,2.04-.083*i,(1.29,.48,.18),trim,'03',.028)
# Station floor and upper steel observation pod.
bx('Cantilever collar',0,0,6.41,(2.77,2.57,.36),trim)
# Four plates enclose a hatch so the ladder does not pass through a solid floor.
for name,x,y,w,d in [('Main plate',-.47,0,3.19,3.76),('Outer walkway',1.805,0,.52,3.76),('Fore hatch bridge',1.345,-.815,.46,2.13),('Aft hatch bridge',1.345,1.43,.46,.90)]:
 bx('Steel access balcony | '+name,x,y,6.65,(w,d,.19),dark,'04',.036)
bx('Balcony fascia, enamel',0,0,6.55,(4.02,3.65,.087),red,'04')
for x in (-1.32,1.32):
 for y in (-1.08,1.08):
  line('Triangulated cantilever stay',(X+x*.74,Y+y*.73,5.94),(X+x*1.29,Y+y*1.22,6.54),.069,dark,'04')
def railing(a,b,z,m=yellow):
 va=Vector(a);vb=Vector(b);d=(vb-va).length
 for h in (.52,.94):
  line('Horizontal safety rail',(*va,z+h),(*vb,z+h),.032,m,'04')
 for i in range(max(1,math.ceil(d/.68))+1):
  q=va.lerp(vb,i/max(1,math.ceil(d/.68)))
  line('Balcony upright',(*q,z+.005),(*q,z+.96),.030,dark,'04')
  box('Post fastening shoe',(*q,z+.025),(.126,.126,.045),dark,'04',.014)
for a,b in [((-1.98,1.80),(1.98,1.80)),((-1.98,-1.8),(-1.98,1.8)),((1.98,-1.8),(1.98,1.8)),((-1.98,-1.8),(-.58,-1.8)),((.57,-1.8),(1.98,-1.8))]:
 railing((X+a[0],Y+a[1]),(X+b[0],Y+b[1]),6.73)
for q in (-1,1):
 for j in range(15):
  line('Balcony fascia rivet',(X-1.84+j*.263,Y+q*1.833,6.55),(X-1.84+j*.263,Y+q*1.854,6.55),.022,steel,'04',8)
for j in range(38):bx('Tread grate bar',-1.88+j*.101,-1.54,6.758,(.041,.30,.036),steel,'04',.006)
for o in (-.80,.80):
 bx('Cabin corner frame',o,0,7.55,(.14,1.83,1.64),red,'05')
 for y in (-.83,.83):bx('Cabin weather barrier',o,y,7.57,(.22,.23,1.65),red,'05')
bx('Cabin sill',0,0,7.02,(1.92,1.94,.64),red,'05')
for y in (-.886,.886):
 for x in (-.53,0,.53):
  bx('Window trim',x,y,7.67,(.53,.10,.74),dark,'05',.022)
  bx('Warm channel-glass panel',x,y+math.copysign(.061,y),7.67,(.456,.025,.631),lightpane,'05',.016)
for x in (-.878,.878):
 for y in (-.52,0,.52):
  bx('Side glazing frame',x,y,7.67,(.10,.52,.74),dark,'05',.021)
  bx('Side glass panel',x+math.copysign(.061,x),y,7.67,(.025,.453,.633),lightpane,'05',.016)
bx('Cabin lintel',0,0,8.115,(1.92,1.94,.17),red,'05')
widen('Folded storm cap',8.19,8.53,2.28,1.77,2.24,1.72,red,'05',(X,Y),.065)
bx('Storm cap seams',0,0,8.543,(1.57,1.55,.094),dark,'05')
for i in range(4):bx('Standing seam',-.66+.44*i,0,8.602,(.026,1.64,.035),dark,'05',.006)
# Beacon with protective ribs, whip antennas and feed lines.
cyl('Beacon mounting ring',(X,Y,8.63),.42,.13,dark,'05')
cyl('Beacon Fresnel housing',(X,Y,8.88),.27,.46,lamp,'05',40,be=.031)
for j in range(7):
 cyl('Fresnel horizontal rib',(X,Y,8.697+j*.057),.287,.020,lamp,'05',40,be=.007)
for i in range(8):
 a=2*pi*i/8;x=X+.312*cos(a);y=Y+.312*sin(a)
 line('Beacon guard',(x,y,8.66),(x,y,9.117),.017,dark,'05')
cyl('Beacon rain shield',(X,Y,9.13),.39,.125,red,'05',32,r2=.32)
cyl('Beacon finial',(X,Y,9.23),.075,.13,steel,'05',16)
bx('Antenna mast plate',.61,.47,8.65,(.24,.23,.11),steel,'05')
line('Roof mast',(X+.61,Y+.47,8.65),(X+.61,Y+.47,10.19),.034,steel,'05')
for z,r in [(9.36,.74),(9.55,.59),(9.74,.47),(9.92,.34)]:
 line('Direction-finder antenna element',(X+.61-r,Y+.34,z),(X+.61+r,Y+.62,z),.016,steel,'05')
for pos in ((-.8,.55),(.66,-.65)):
 x,y=X+pos[0],Y+pos[1]
 curve('Antenna coax feed',[(x,y,8.57),(x,y,8.77),(x-.11,y+.07,8.82),(X+.61,Y+.47,8.86)],.021,black,'05')
# Exposed pipework and ladder on camera-right wall; attached with standoffs.
for k in (0,1):
 p=[(X+1.26,Y-.56+k*.25,2.19),(X+1.56,Y-.56+k*.25,2.27),(X+1.61,Y-.56+k*.25,2.5),(X+1.41,Y-.56+k*.25,3.31),(X+1.28,Y-.56+k*.25,4.53),(X+1.18,Y-.56+k*.25,5.96),(X+1.06,Y-.56+k*.25,6.40)]
 curve('External conduit',p,.057,red if k==0 else dark,'05')
 for t in (1,3,4,5):
  x,y,z=p[t];line('Conduit standoff',(x-.24,y,z),(x,y,z),.032,steel,'05')
for y in (Y+.36,Y+.87):
 line('Ladder stile',(X+1.62,y,2.12),(X+1.27,y,7.28),.040,steel,'04')
 for z in (2.32,3.8,5.17,6.4):
  x=X+1.62-(z-2.12)*.35/5.16
  line('Ladder anchor',(x-.25,y,z),(x,y,z),.029,dark,'04')
for j in range(17):
 z=2.25+j*.293;x=X+1.62-(z-2.12)*.35/5.16
 line('Anti-slip ladder rung',(x,Y+.35,z),(x,Y+.88,z),.026,steel,'04')
# Auxiliary generator building, standing seam roof and downspout.
U,V=2.21,.41
box('Generator building foundation',(U,V,1.54),(3.32,2.93,.38),trim,'03')
box('Generator room, assembled walls',(U,V,2.48),(2.77,2.36,1.84),conc,'03')
box('Dark generator room skirting',(U,V,1.78),(2.83,2.44,.17),dark,'03',.037)
roofv=[(U+x,V+y,z) for y in (-1.42,1.42) for x,z in [(-1.62,3.39),(0,4.03),(1.62,3.39),(-1.62,3.30),(0,3.92),(1.62,3.30)]]
rooff=[(0,6,7,1),(1,7,8,2),(3,4,10,9),(4,5,11,10),(0,1,4,3),(1,2,5,4),(6,9,10,7),(7,10,11,8),(0,3,9,6),(2,8,11,5)]
bevel(mesh('Folded standing seam roof',roofv,[tuple(reversed(f)) for f in rooff],red,'03'),.036)
for q in (-1,1):
 y=V+q*1.192
 bevel(mesh('Recessed gable infill',[(U-1.39,y,3.36),(U+1.39,y,3.36),(U,y,3.922),(U-1.39,y-q*.10,3.36),(U+1.39,y-q*.10,3.36),(U,y-q*.10,3.922)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)] if q<0 else [(2,1,0),(4,5,3),(1,4,3,0),(2,5,4,1),(0,3,5,2)],dark,'03'),.013,2)
 for j in range(3):box('Gable ventilation slat',(U,V+q*1.213,3.49+j*.073),(.92-j*.22,.049,.029),steel,'06',.007)
for j in range(16):
 y=V-1.37+j*.179
 curve('Raised roof seam',[(U-1.58,y,3.423),(U,y,4.062),(U+1.58,y,3.423)],.019,dark,'03')
line('Roof ridge cap',(U,V-1.46,4.062),(U,V+1.44,4.062),.057,red,'03')
for q in (-1,1):
 line('Eave gutter',(U+1.65*q,V-1.46,3.367),(U+1.65*q,V+1.44,3.367),.073,dark,'03')
 curve('Downspout, swan neck',[(U+1.64*q,V-1.29,3.37),(U+1.58*q,V-1.20,3.24),(U+1.47*q,V-1.13,3.16),(U+1.47*q,V-1.13,1.63)],.045,rust,'03')
box('Generator access frame',(U-.54,V-1.21,2.52),(.91,.13,1.55),dark,'06')
box('Generator door',(U-.54,V-1.29,2.51),(.74,.055,1.38),red,'06')
box('Generator door handle',(U-.28,V-1.33,2.53),(.055,.064,.135),steel,'06',.013)
for x,z in ((U+.53,2.69),(U+.53,2.36)):
 box('Intake louver recess',(x,V-1.196,z),(.74,.094,.245),dark,'06')
 for j in range(4):box('Angled rain baffle',(x,V-1.26,z-.074+j*.047),(.62,.041,.018),steel,'06',.008)
box('Side inspection window',(U+1.40,V+.16,2.78),(.084,1.11,.51),dark,'06')
for y in (V-.18,V+.15,V+.48):box('Side inspection pane',(U+1.458,y,2.78),(.024,.28,.391),glass,'06',.012)
label('Generator building signage','POWER  /  A',(U-.995,V-1.228,3.173),.130,cream,(pi/2,0,0))
cyl('Stack collar',(U+.68,V+.62,3.76),.22,.22,dark,'05')
cyl('Generator flue',(U+.68,V+.62,4.08),.12,.68,rust,'05')
cyl('Stack cap',(U+.68,V+.62,4.44),.23,.105,dark,'05',18,r2=.14)
curve('Overhead generator cable',[(U-.97,V+.42,3.82),(U-1.43,V+.45,3.40),(U-1.86,V+.49,3.37),(X+1.29,Y+.46,3.83)],.031,black,'05')
# Walkway to marine landing, bents, cross-braces, timber and weathered equipment.
for i in range(20):
 t=i/19;y=-1.53-3.59*t;x=-.87+.45*t;z=1.52-.92*t
 box('Walkway deck board',(x,y,z),(1.26,.168,.103),trim if i<4 else dark,'04',.022)
 if i%3==0:
  for q in (-1,1):
   box('Walkway support pile',(x+q*.47,y,z/2-.15),(.165,.18,z+.28),dark,'04',.024)
   cyl('Deck fastener',(x+q*.46,y,z+.059),.024,.014,steel,'06',8,be=.003)
 if i<19 and i%2==0:
  for q in (-1,1):
   a=(x+q*.57,y,z);b=(x+q*.57+.048,y-.38,z-.113)
   line('Walkway post',a,(a[0],a[1],z+.67),.025,dark,'04')
   line('Sloped walkway top rail',(a[0],a[1],z+.65),(b[0],b[1],b[2]+.65),.027,yellow,'04')
   line('Sloped walkway midrail',(a[0],a[1],z+.32),(b[0],b[1],b[2]+.32),.021,dark,'04')
box('Landing deck',(-.37,-5.23,.54),(2.10,.68,.16),dark,'04')
for x in (-1.21,.45):
 cyl('Mooring bollard',(x,-5.28,.69),.091,.22,rust,'06',16)
 cyl('Mooring cap',(x,-5.28,.81),.129,.09,dark,'06',16)
for x,y,z in ((2.82,-1.32,1.61),(2.98,-1.78,1.56),(1.88,-2.34,1.42),(-2.55,-1.75,1.51)):
 box('Ribbed transit crate',(x,y,z+.19),(.48,.38,.36),dark,'06',.054,random.uniform(-.20,.20))
 for dx in (-.16,.16):box('Crate reinforcing strap',(x+dx,y,z+.384),(.033,.34,.026),steel,'06',.005)
for x,y,z in ((3.55,-1.38,1.47),(3.53,-1.83,1.44),(3.86,-1.61,1.41),(-2.41,-1.64,1.50)):
 cyl('Corrugated marine drum',(x,y,z+.23),.18,.46,red,'06',20)
 for q in (.08,.21,.37,.43):cyl('Raised drum hoop',(x,y,z+q),.19,.030,dark,'06',20)
# Ground cover in disconnected clumps, built as a single mesh.
grass=mat('R04 | Coastal oat grass',(.29,.237,.091),.87)
vs,fs=[],[]
for _ in range(118):
 a=random.uniform(0,2*pi);rr=random.uniform(.57,.86);x,y=shore(a,rr)
 if -2.5<x<4.1 and -1.4<y<2.0 or -.92<x<.20 and y<-1.5:continue
 h=1.42-1.68*rr**3.8+.17*sin(x*1.2+y*.65)*rr+.16*sin(4*a+3*rr)*rr**1.8
 for j in range(random.randint(6,12)):
  dx=random.uniform(-.15,.15);dy=random.uniform(-.14,.14);l=random.uniform(.13,.44);w=random.uniform(.011,.023);az=random.uniform(0,2*pi)
  p=Vector((x+dx,y+dy,h-.025));t=Vector((cos(az),sin(az),0));s=Vector((-sin(az),cos(az),0))
  k=len(vs);vs.extend([p+w*s,p-w*s,p+Vector((0,0,l*.55))+t*l*.12-w*.6*s,p+Vector((0,0,l*.55))+t*l*.12+w*.6*s,p+Vector((0,0,l))+t*l*.48]);fs.extend([(k,k+1,k+2,k+3),(k+3,k+2,k+4)])
mesh('Wind-bent coastal grasses',vs,fs,grass,'06')
# Studio/cameras.
box('Matte studio floor',(0,0,-1.12),(200,200,.07),stage,'07',0)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,power,co,size,target):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=co;d.shape='DISK';d.size=size
 o=bind(bpy.data.objects.new(n,d),n,'07');o.location=loc;aim(o,target);return o
def cam(n,loc,target,scale):
 d=bpy.data.cameras.new(n);d.type='ORTHO';d.ortho_scale=scale;d.lens=42
 o=bind(bpy.data.objects.new(n,d),n,'07');o.location=loc;aim(o,target);return o
main=cam('CAM 01 | Hero, warm dusk',(15.9,-23,16.6),(-.05,-.15,3.48),21.0)
close=cam('CAM 02 | Architecture detail',(12,-17,12.0),(-.48,.37,5.4),10.3)
back=cam('CAM 03 | Rear structure',(-15,19,13.7),(-.35,.15,3.65),17.9)
S.camera=main
area('Key | North Atlantic sunset',(-8.5,-8.2,14.4),2350,(1,.72,.48),7.0,(0,0,3))
area('Fill | Cold shoulder',(7.4,-1.5,9.1),1350,(.48,.77,1),7.8,(0,0,4.0))
area('Rim | Cool sky',(-1.4,9,13.2),2700,(.57,.79,1),5.4,(0,0,3.8))
area('Top | Soft reflection',(7,6.2,17),1600,(.95,.98,1),9,(0,0,2))
d=bpy.data.lights.new('Lantern spill','POINT');d.energy=44;d.color=(1,.33,.075);d.shadow_soft_size=.24
o=bind(bpy.data.objects.new('Lantern spill',d),'Lantern spill','07');o.location=(X,Y,9.3)
S.world=bpy.data.worlds.new('Steel-blue dusk');S.world.use_nodes=True
p=S.world.node_tree.nodes.get('Background');p.inputs[0].default_value=(.24,.34,.45,1);p.inputs[1].default_value=.28
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=144
S.cycles.use_denoising=False;S.cycles.adaptive_threshold=.024;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=3
S.render.resolution_x=1800;S.render.resolution_y=1500;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.use_nodes=True;n=S.node_tree.nodes;l=S.node_tree.links;n.clear()
rl=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=1.75;g.size=8;g.mix=-.79;g.location=(225,0)
out=n.new('CompositorNodeComposite');out.location=(425,0);l.new(rl.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],out.inputs['Image'])
# Open the project directly on its framed camera.
for scr in bpy.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.region_3d.view_perspective='CAMERA'
S.render.filepath='//01_Signal_07.png'
S['Asset']='NORTH REACH / Signal 07'
S['Scale']='1 Blender unit = 1 m. Designed for an orthographic display camera.'
S['Seed']=SEED
print('QC', len(S.objects), sum(o.type=='MESH' for o in S.objects))
for o in S.objects:
 if o.type=='MESH' and any(p.area<1e-11 for p in o.data.polygons):
  print('QC zero-area base polygon',o.name)
if MODE in ('rear','neutral'):
 if MODE=='rear': S.camera=back
 else:
  S.camera=close
  for o in G['07'].objects:
   if o.type=='LIGHT' and o.data.type=='AREA':o.data.color=(1,1,1)
 S.render.resolution_percentage=40;S.cycles.samples=24;S.render.filepath=os.path.join(OUT,MODE+'.png')
 bpy.ops.render.render(write_still=True)
elif MODE=='preview':
 S.render.resolution_percentage=39;S.cycles.samples=9;S.render.filepath=os.path.join(OUT,'test.png')
 bpy.ops.render.render(write_still=True)
else:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Signal_07.blend'),compress=True)
 S.render.filepath=os.path.join(OUT,'01_Signal_07.png');bpy.ops.render.render(write_still=True)
 S.camera=close;S.render.resolution_x=1400;S.render.resolution_y=1250;S.cycles.samples=126;S.render.filepath=os.path.join(OUT,'02_Signal_07_Detail.png');bpy.ops.render.render(write_still=True)
