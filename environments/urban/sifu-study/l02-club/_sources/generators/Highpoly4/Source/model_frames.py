from pathlib import Path
R=Path(__file__).resolve().parents[2];lib=(R/'Highpoly/Source/sculpt_club.py').read_text();exec(compile(lib[:lib.index('def seat_top')],'<own primitive lib>','exec'));H=R/'Highpoly4';QA=H/'QA';game=R/'Godot/high4';assets=H/'Meshes';texdir=H/'Materials';cfg=json.loads((game/'placements.json').read_text());families=sorted(cfg['width_variants']);tiers=['HI','LOD0','LOD1'];registry={};parts=[]
for name,h,rough,met in [('blue_iron','4E5563',.53,.37),('pressed_lip','7F8A97',.46,.36),('graphite','303240',.73,.12),('wear','857666',.48,.42),('umber','6A4440',.64,.11),('lacquer_band','986356',.55,.19),('aged_pin','B08B63',.48,.55)]:
 m=bpy.data.materials.new('H4_'+name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');m.diffuse_color=(*color(h),1);bs.inputs['Base Color'].default_value=(*color(h),1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=met;M[name]=m
def extr(n,L,poly,ori,ctr,side,mat):
 # Profile kept in the original 11cm x 24cm jamb envelope / 15cm x 24cm beam envelope.
 x,y,z=ctr;vs=[]
 for k in [-.5*L,.5*L]: 
  for u,v in poly:vs.append((x+u*side,y+v,z+k) if ori=='z' else (x+k,y+v,z+u))
 N=len(poly);fs=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 if (ori=='z' and side<0) or ori=='x':fs=[f[::-1] for f in fs]
 return mesh(n,vs,fs,mat)
def framed():
 data=cfg['width_variants'][fam];w=data['width_m'];metal=data['material']=='metal';near=t!='LOD1';mm='blue_iron' if metal else 'umber';edge='pressed_lip' if metal else 'lacquer_band'
 # Closed twin-stop folded steel / carved stepped timber. Flat outermost boundaries line up with the prior frames.
 if metal:
  prof=[(-.055,-.12),(.040,-.12),(.055,-.106),(.055,-.078),(.037,-.066),(.037,-.035),(.049,-.027),(.049,.027),(.037,.035),(.037,.066),(.055,.078),(.055,.106),(.040,.12),(-.055,.12)] if near else [(-.055,-.12),(.048,-.12),(.055,-.090),(.041,-.064),(.041,.064),(.055,.090),(.048,.12),(-.055,.12)]
 else:
  prof=[(-.055,-.12),(.031,-.12),(.047,-.114),(.055,-.102),(.055,-.083),(.041,-.074),(.033,-.056),(.033,.056),(.041,.074),(.055,.083),(.055,.102),(.047,.114),(.031,.12),(-.055,.12)] if near else [(-.055,-.12),(.039,-.12),(.055,-.097),(.037,-.072),(.037,.072),(.055,.097),(.039,.12),(-.055,.12)]
 for side in (-1,1):
  cx=side*(w/2-.08);extr('stepped jamb',2.525,prof,'z',(cx,0,1.2625),-side,mm)
  if near:
   for sy in (-1,1):
    # Flush exterior facing. No projecting spike, reduced opening, or visual trip step.
    box('flush foot guard',(cx,sy*.1225,.167),(.084,.005,.315),'graphite' if metal else 'wear',.0018)
    for z in (.33,2.40):box('transverse join',(cx,sy*.122,z),(.084,.003,.008),edge,.0006)
    if hi:
     for z in (.055,.275,1.18,2.338):
      pipe('flush assembly rivet',[(cx,sy*.124,z),(cx,sy*.127,z)],.010 if metal else .008,'wear' if metal else 'aged_pin',14)
   if not metal:
    for sy in (-1,1):pipe('rounded carved fillet',[(cx+side*.014,sy*.1175,.36),(cx+side*.014,sy*.1175,2.41)],.005,edge,8 if hi else 5)
 # Overhead profile. Lintels run to their original span; aperture height stays 2.525m.
 hp=[(-.075,-.12),(.065,-.12),(.075,-.106),(.075,.106),(.065,.12),(-.075,.12),(-.075,.082),(-.067,.070),(-.062,.03),(-.062,-.03),(-.067,-.070),(-.075,-.082)]
 if not near:hp=[(-.075,-.12),(.075,-.12),(.075,.12),(-.075,.12),(-.075,.077),(-.062,.062),(-.062,-.062),(-.075,-.077)]
 extr('crosshead with dry recessed reveal',w,hp,'x',(0,0,2.60),1,mm)
 if near:
  for sy in (-1,1):
   box('fine return line',(0,sy*.1225,2.615),(w-.10,.005,.014),edge,.0014)
   for sx in (-1,1):
    box('square end shoe',(sx*(w/2-.071),sy*.1235,2.603),(.104,.006,.104),'graphite' if metal else 'wear',.0016)
    if hi:
     for dz in (-.025,.025):pipe('flush cap stud',[(sx*(w/2-.071),sy*.1235,2.603+dz),(sx*(w/2-.071),sy*.128,2.603+dz)],.009,'wear' if metal else 'aged_pin',14)
FUN={n:framed for n in families};script=lib[lib.index('for fam in families:'):];a=script.index(" gallery={'fixture'");b=script.index(" ob.location=gallery");script=script[:a]+" gallery={name:((ii%5-2)*3.75,(ii//5)*3.85,0.) for ii,name in enumerate(families)}\n"+script[b:];script=script.replace("  top=FUN[fam]();","  if t=='LOD0':corners=1\n  top=FUN[fam]();").replace('Club_H1_meshmasters.blend','Club_H4_frames.blend').replace('6 family sources','2 architectural systems across 10 exact stock widths')
exec(compile(script,'<H4 assembly>','exec'))
