"""Author three different fracture silhouettes, no purchased, scanned or extracted mesh. One material per game mesh; no textures required."""
import bpy, math,json
from math import sin,cos,pi
from pathlib import Path
P=Path(__file__).resolve().parents[2]; S0=P/'HD02/Source';EXP=P/'HD02/GameExport'; OUT=P/'Godot/hd_strata'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene;sc.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
# Three distinct broken plan contours and profile transitions, no mirrored copies.
plan=[
 [(-.50,-.23),(-.38,-.46),(-.09,-.48),(.06,-.38),(.27,-.43),(.47,-.21),(.49,.05),(.33,.19),(.27,.37),(-.04,.49),(-.26,.43),(-.47,.23)],
 [(-.49,-.15),(-.32,-.36),(.02,-.46),(.21,-.40),(.31,-.25),(.49,-.21),(.39,.06),(.19,.29),(-.09,.47),(-.27,.46),(-.43,.18)],
 [(-.44,-.31),(-.25,-.35),(-.16,-.48),(.13,-.45),(.31,-.26),(.49,-.19),(.44,.09),(.29,.24),(.32,.39),(.06,.48),(-.21,.41),(-.42,.18),(-.49,-.08)]]
profiles=[
 [(0,.64),(.12,.76),(.22,.82),(.25,.91),(.34,.93),(.37,.81),(.43,.83),(.49,.99),(.57,1.),(.69,.93),(.71,.99),(.86,1.),(.95,.91),(1.,.82)],
 [(0,.48),(.11,.67),(.23,.80),(.37,.90),(.42,.83),(.48,.92),(.64,.99),(.67,.96),(.78,1.),(.85,.97),(.94,.89),(1.,.73)],
 [(0,.68),(.16,.83),(.20,.92),(.31,.91),(.35,.80),(.42,.84),(.46,.97),(.62,1.),(.72,.94),(.77,.96),(.89,.94),(.96,.86),(1.,.77)]]
common=bpy.data.materials.new('Broken slate · daylight wedges and deep lamina');common.use_nodes=True;common.use_backface_culling=True
bn=common.node_tree.nodes;bs=bn.get('Principled BSDF');bs.inputs['Roughness'].default_value=.92;bs.inputs['Specular IOR Level'].default_value=.22;vc=bn.new('ShaderNodeVertexColor');vc.layer_name='Lithology';common.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
def lin(v):return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
def lerp_points(pr,t):
 for (u,a),(v,b) in zip(pr,pr[1:]):
  if t<=v+1e-9:return a+(b-a)*(t-u)/(v-u)
 return pr[-1][1]
def build(fam,level):
 pr=profiles[fam];ng=len(plan[fam]);nv=(9,2,1,1)[level];n=ng*nv;ts=[x[0] for x in pr]
 if level==0:ts=sorted(set(round(v,5) for v in ts+[j/76 for j in range(77)]))
 if level==2:ts=ts[::2]+([] if ts[::2][-1]==1. else [1.])
 if level==3:ts=[0.,.28,.53,.79,1.]
 V=[];F=[];Cs=[];G=[]
 def pushface(ids,typ,a,t,kind=0):
  F.append(ids); v=(.009*sin(3*a+fam*1.8)+.010*cos(7*a-3*t)+.008*sin(9*t+fam)) 
  # Intentional limited stone values. The geological bands are in form, not horizontal painted stripes.
  if typ=='top': rgb=[.506,.481,.418]
  elif typ=='base':rgb=[.219,.218,.198]
  else:
   br=.36+.072*t+.043*sin(a*2+1.5*fam)+.041*sin(a*5+fam)+(.023 if kind>0 else -.032 if kind<0 else 0);rgb=[br+.015,br+.004,br-.032]
  if fam==2 and typ=='side' and .68<t<.78 and sin(a*2-1.1)>.40:rgb=[v0+.030 for v0 in rgb]
  Cs.append(tuple(lin(max(.06,min(.74,col+v))) for col in rgb)+(1.0,))
 def sample(a,t,capscale=1):
  ii=int(a*ng/(2*pi))%ng;f=(a*ng/(2*pi))%1;x0,y0=plan[fam][ii];x1,y1=plan[fam][(ii+1)%ng];x=x0+(x1-x0)*f;y=y0+(y1-y0)*f
  scale=lerp_points(pr,t);strk=.45*sin(3*a+.8*fam)+.35*cos(5*a-2*t)
  # Split edge discontinuities are damped towards both caps.
  v=(.044*sin(a*3+fam+t*3.8)+.016*cos(a*9+fam*2-t*3))*sin(pi*t)**.8
  micro=(.009*sin(a*27+22*t)+.006*cos(a*17-t*32))*sin(pi*t)**.7 if level==0 else .0
  # Broad fresh shear plane interrupts sediment along part of the perimeter.
  frac=max(0.,min(1.,(sin(a+fam*1.73)-.14)*2.55))
  simple=lerp_points([(0.,.61),(.27,.81),(.83,.97),(1.,.84)],t)
  corner=max(0.,1-abs(((a-(1.21+fam*1.63)+pi)%(2*pi))-pi)/(.42 if fam!=2 else .56))
  s=scale*(1.-frac)+simple*frac+v+micro-.19*corner*t**1.4
  z=t-.5+(.08*sin(a*2.0+.8*fam)+.042*sin(a*5.0+1.7))*sin(pi*t)
  # Broad slope and a corner fracture for each class rather than a turned vase profile.
  z+=((.20*x-.10*y if fam==0 else -.49*x+.10*y if fam==1 else .21*y+.18*x)*(.28+.72*t))*capscale
  if fam==1:z-=.15*max(0.,1-abs(x-.30)*3.7-abs(y+.27)*3.5)*(.3+.7*t)*capscale
  if fam==2:z+=.10*max(0.,1-abs(x+.10)*3-abs(y+.29)*3)*t*capscale
  # All cap rings collapse in the same contour direction; include a broad shallow roof ridge, not a dome.
  c=(1-capscale);z+=c*(.033 if t>.5 else -.012)
  # Offset one broken plane across the crown. These metric changes are geometry, visible on the clay pass.
  X=x*capscale;Y=y*capscale
  if fam==0: z-=.21*max(0.,min(1.,(X+.25*Y+.05)*5.3))*t**1.85
  if fam==1: z-=.32*max(0.,min(1.,(-X+.56*Y+.05)*4.0))*t**2.0;z+=.085*Y*t
  if fam==2: z-=.31*max(0.,min(1.,(Y-.56*X+.11)*5.9))*t**1.7
  z-=.10*corner*t**1.5*capscale
  return (x*s*capscale+.048*(t-.5)*(fam-1),y*s*capscale+.034*(t-.5),z)
 for j,t in enumerate(ts):
  for i in range(n):V.append(sample(2*pi*i/n,t))
 for j,(ta,tb) in enumerate(zip(ts,ts[1:])):
  for i in range(n):
   a=2*pi*(i+.5)/n;t=(ta+tb)/2;ii=(i+1)%n;pushface((j*n+i,j*n+ii,(j+1)*n+ii,(j+1)*n+i),'side',a,t,1 if (lerp_points(pr,tb)-lerp_points(pr,ta))<-.03 else -1 if (lerp_points(pr,tb)-lerp_points(pr,ta))>.055 else 0)
 for top,t in [(False,0.),(True,1.)]:
  prev=(len(ts)-1)*n if top else 0;capct=(8,2,1,1)[level]
  for j in range(1,capct+1):
   at=len(V);r=1-j/(capct+1);V.extend([sample(2*pi*i/n,t,r) for i in range(n)])
   for i in range(n):
    ii=(i+1)%n;inds=[prev+i,prev+ii,at+ii,at+i];pushface(inds if top else inds[::-1],'top' if top else 'base',2*pi*(i+.5)/n,t)
   prev=at
  cent=len(V);V.append(sample(0.,t,0.))
  for i in range(n):
   ids=[prev+i,prev+(i+1)%n,cent];pushface(ids if top else ids[::-1],'top' if top else 'base',2*pi*(i+.5)/n,t)
 # Normalize actual mesh to local AABB. Installation sizes are fitted to old *geometry bounds*, not generic unit cubes.
 mn=[min(v[i] for v in V) for i in range(3)];mx=[max(v[i] for v in V) for i in range(3)];V=[tuple((v[i]-(mx[i]+mn[i])/2)/(mx[i]-mn[i]) for i in range(3)) for v in V]
 nm='ABC'[fam]+'_'+['HI','L0','L1','L2'][level];me=bpy.data.meshes.new(nm);me.from_pydata(V,[],F);me.materials.append(common);me.update();cl=me.color_attributes.new(name='Lithology',type='FLOAT_COLOR',domain='CORNER')
 for face,color in zip(me.polygons,Cs):
  for li in face.loop_indices:cl.data[li].color=color
 ob=bpy.data.objects.new(nm,me);return ob
cols=[];stats={}
for lv in range(4):
 c=bpy.data.collections.new(['HIGH · editable','LOD0 · near','LOD1 · mid','LOD2 · far'][lv]);sc.collection.children.link(c);cols.append(c)
 for fam in range(3):
  ob=build(fam,lv);c.objects.link(ob);ob.data.calc_loop_triangles();tris=ob.data.loop_triangles;stats[ob.name]={'tris':len(tris),'degenerate':sum(t.area<1e-12 for t in tris)};assert not stats[ob.name]['degenerate']
  # Master sheet spaces instances but game-file pivots are at the AABB centre.
  if lv>0:
   bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
   bpy.ops.export_scene.gltf(filepath=str(OUT/(ob.name+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_vertex_color='MATERIAL',export_all_vertex_colors=False)
  ob.location.x=(fam-1)*5.15;ob.scale=[(4.2,2.3,1.45),(3.5,1.7,1.55),(4.1,2.65,2.3)][fam]
for c in cols[1:]:c.hide_viewport=True;c.hide_render=True
sc['source']='Original fracture forms. Reference: Sifu Tower gameplay, AYwV0TxzD9M, 32:30. No extracted or scanned data.'
bpy.ops.wm.save_as_mainfile(filepath=str(S0/'T22_Strata_三类岩体高模.blend'),compress=True)
(S0/'metrics.json').write_text(json.dumps(stats,indent=2));print('STRATA',stats)
