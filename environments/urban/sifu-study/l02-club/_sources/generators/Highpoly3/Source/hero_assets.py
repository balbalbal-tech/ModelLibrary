"""H3 two authored meterscale hero masters. No source game binaries/textures."""
from pathlib import Path
R=Path(__file__).resolve().parents[2];lib=(R/'Highpoly/Source/sculpt_club.py').read_text();exec(compile(lib[:lib.index('def seat_top')],'<own primitive lib>','exec'));H=R/'Highpoly3';QA=H/'QA';game=R/'Godot/high3';assets=H/'Meshes';texdir=H/'Materials'
families=['shrine_dragon','mixer_bank'];tiers=['HI','LOD0','LOD1'];registry={};parts=[]
for name,h,rough,metal in [('bronze','B68A56',.48,.41),('patina','52756D',.74,.23),('glint','D3B783',.41,.43),('vermilion','9F5F54',.70,.11),('obsidian','24252A',.43,.20),('jade','376B64',.33,.13),('console','41505C',.56,.42),('rubber','202532',.82,.02),('key','B6ADA2',.60,.11),('mint','84B9AD',.50,.12)]:
 m=bpy.data.materials.new('H3_'+name);m.diffuse_color=(*color(h),1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color(h),1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if name in ('bronze','glint'):
  bs.inputs['Emission Color'].default_value=(*color(h),1);bs.inputs['Emission Strength'].default_value=.12 if name=='glint' else .075
 if name=='mint':bs.inputs['Emission Color'].default_value=(*color(h),1);bs.inputs['Emission Strength'].default_value=.26
 M[name]=m
def sweep(n,points,rads,mat,ng=None,secondary=1.0,carve=False):
 # Parallel transport avoiding flipped coil surface normals. End cap vertices remain nonduplicate.
 ps=list(map(Vector,points));nring=ng or (32 if hi else 12 if t=='LOD0' else 7);vs=[];fs=[];uv=None
 f1=None;basis=[]
 for i,p in enumerate(ps):
  tg=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
  if f1 is None:f1=tg.cross(Vector((0,1,0)) if abs(tg.y)<.92 else Vector((0,0,1))).normalized()
  else:f1=(f1-tg*tg.dot(f1)).normalized()
  f2=tg.cross(f1).normalized();v=i/(len(ps)-1);basis.append((f1.copy(),f2.copy()))
  for j in range(nring):
   a=2*pi*j/nring;q=(1+.035*cos(a*5+v*11)*sin(pi*v)) if carve else 1.
   vs.append(tuple(p+rads[i]*q*(f1*cos(a)+f2*secondary*sin(a))))
 fs.append(tuple(reversed(range(nring))))
 for i in range(len(ps)-1):
  for j in range(nring):fs.append((i*nring+j,i*nring+(j+1)%nring,(i+1)*nring+(j+1)%nring,(i+1)*nring+j))
 fs.append(tuple(range(len(vs)-nring,len(vs))));return mesh(n,vs,fs,mat,True),basis
def egg(n,c,rr,mat,tilt=0):
 A=32 if hi else 15 if t=='LOD0' else 8;B=18 if hi else 7 if t=='LOD0' else 4;cx,cy,cz=c;rx,ry,rz=rr
 prof=[]
 for j in range(B+1):
  f=(j+.012)/(B+.024);a=pi*f;prof.append((cz-rz*cos(a),rx*sin(a),ry*sin(a)))
 ob=band(n,prof,mat,A,(cx,cy,0),True)
 if tilt:
  for v in ob.data.vertices:
   y=v.co.y-cy;z=v.co.z-cz;v.co.y=cy+y*cos(tilt)-z*sin(tilt);v.co.z=cz+y*sin(tilt)+z*cos(tilt)
 return ob
def antler(s):
 root=(-.048+s*.025,-.040,.397);path=[root,(-.065+s*.035,-.010,.435),(-.075+s*.055,-.017,.453),(-.090+s*.07,-.003,.481)];sweep('branched swept antler',path,[.010,.009,.006,.0012],'glint')
 if t!='LOD1':
  sweep('crown fork',[path[1],(-.080+s*.052,-.053,.449),(-.067+s*.067,-.078,.460)],[.0075,.0045,.0012],'bronze')
def shrine_dragon():
 box('black lacquer pedestal',(0,0,.104),(.308,.275,.150),'obsidian',.009,.013)
 for z,w,d,h,m in [(.019,.330,.300,.038,'bronze'),(.037,.312,.283,.014,'glint'),(.180,.331,.299,.022,'bronze'),(.194,.337,.306,.012,'glint'),(.216,.299,.274,.036,'patina')]:
  box('inset base tier',(0,0,z),(w,d,h),m,.004,.009)
 if t!='LOD1':
  for sy in (-1,1):
   box('bronze inset plaque',(0,sy*.139,.106),(.173,.007,.073),'bronze',.0035,.006)
   for sx in (-1,1):egg('peened corner eyelet',(sx*.074,sy*.145,.106),(.005,.003,.005),'glint')
 # Rising backward curl. Sculpt distinct masses; no simple torus.
 count=100 if hi else 44 if t=='LOD0' else 25
 ps=[];rs=[]
 for i in range(count+1):
  f=i/count;a=-2.27-5.18*f
  ps.append(Vector((.014+.108*cos(a)+.031*f*f,.024+.049*sin(pi*f)-.041*f**3,.393+.141*sin(a)+.015*sin(2*pi*f))))
  rs.append(.046*(1-.80*f)); 
 ob,basis=sweep('rising neck with tail aperture',ps,rs,'bronze',45 if hi else 14 if t=='LOD0' else 8,.81,hi)
 if t!='LOD1':
  # Overlapping small teardrop/eyelid plates on the visible curved back. Shape, not a photographic decal.
  qty=23 if hi else 11
  for kk in range(qty):
   f=.1+.75*kk/qty;j=min(count,int(f*count));P=ps[j];d=(ps[j+1]-ps[j-1]).normalized();rad=rs[j];a,b=basis[j]
   for angle in ([-1.0,-.42,.15,.75] if hi else [-.50,.45]):
    norm=(a*cos(angle)+b*sin(angle)*.81).normalized();u=d.cross(norm).normalized();v=d;ctr=P+norm*rad*.98
    vs=[tuple(ctr+u*.008-v*.009),tuple(ctr-u*.008-v*.009),tuple(ctr-u*.006+v*.006),tuple(ctr+v*.018),tuple(ctr+u*.006+v*.006),tuple(ctr+norm*.003+v*.0005)]
    mesh('separate hammered scale plate',vs,[(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5)],'glint' if kk%6==0 else 'bronze')
 for i in range(13 if hi else 8 if t=='LOD0' else 5):
  f=.1+.73*i/(13 if hi else 8 if t=='LOD0' else 5);j=max(0,min(count,int(f*count)));p=ps[j];rad=rs[j];c=p+Vector((0,.16*rad,.77*rad));sweep('dorsal flame spine',[c,c+Vector((-.004,.001,.011)),c+Vector((.012,.004,.022+(.007 if i%3==0 else 0)))],[.011,.0068,.0012],'patina' if i%3 else 'glint',8 if hi else 6)
 # Two original cast cloud-foot seats are visible in clay. They physically bridge the sculpture to the upper plinth.
 sweep('coiled neck / return into upper jaw',[(-.056,.024,.283),(-.064,.004,.293),(-.057,-.024,.310),(-.049,-.047,.334),(-.046,-.057,.352)],[.042,.044,.041,.039,.036],'bronze',29 if hi else 12 if t=='LOD0' else 7,.88,hi)
 for xx,zz in ((-.058,.279),(.091,.267)):
  egg('integral stylized cloud foot',(xx,.021,.239),(.044,.034,.013),'patina')
  sweep('cloud curl load support',[(xx+.014,.020,.237),(xx+.017,.018,.244),(xx+.006,.023,.253),(xx,.025,zz)],[.019,.021,.018,.013],'bronze',17 if hi else 8)
 egg('broad skull',(-.046,-.055,.353),(.060,.052,.044),'bronze',-.20);egg('forward flat muzzle',(-.036,-.100,.331),(.047,.038,.024),'bronze',-.16)
 egg('lower jaw',(-.040,-.092,.313),(.043,.036,.014),'patina',-.12)
 for s in (-1,1):
  egg('arched brow',(-.044+s*.035,-.083,.371),(.022,.025,.013),'glint',-.2)
  egg('inset eye',(-.043+s*.041,-.094,.358),(.009,.006,.008),'jade');egg('raised nostril',(-.035+s*.022,-.129,.341),(.007,.006,.004),'obsidian')
  antler(s)
  if t!='LOD1':
   sweep('cast swept cheek whisker',[(-.044+s*.046,-.096,.339),(-.053+s*.067,-.12,.329),(-.070+s*.085,-.134,.348),(-.090+s*.082,-.12,.358)],[.0044,.0036,.0024,.0007],'glint',8)
   for k in range(3 if hi else 1):sweep('mane fluting',[(-.048+s*.048,-.058+k*.011,.353),(-.078+s*.057,-.052+k*.013,.329),(-.101+s*.044,-.040+k*.015,.339)],[.0085,.005,.0011],'bronze',10 if hi else 6)
def mixer_bank():
 # Forward (audience-facing) edge at +Y. Real low slope from source map: .17 m over .73 m.
 W=1.56;D=.73;depth=lambda y:.219-(y+D/2)*(.17/D)
 vs=[(-W/2,-D/2,0),(W/2,-D/2,0),(W/2,D/2,0),(-W/2,D/2,0),(-W/2,-D/2,depth(-D/2)),(W/2,-D/2,depth(-D/2)),(W/2,D/2,depth(D/2)),(-W/2,D/2,depth(D/2))]
 mesh('steel wedge body',vs,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'console')
 for side in (-1,1):
  xx=side*.751;pipe('wrapped cheek edge',[(xx,.345,.045),(xx,.025,.129),(xx,-.345,.212)],.019,'rubber')
 for c in range(6):
  x=-.590+c*.224
  pp=[(x,.228,depth(.228)+.003),(x,-.068,depth(-.068)+.003)];pipe('fader slot groove',pp,.011,'obsidian',6)
  y=.044+.053*((c*5)%4);z=depth(y)
  box('concave fader head',(x,y,z+.019),(.081,.068,.030),'key',.006,.01)
  if t!='LOD1':
   box('fader indication',(x,y,z+.0355),(.059,.006,.005),'vermilion',.0008)
   for jy in range(5 if hi else 3):
    yy=-.055+jy*(.059 if hi else .118);box('scale dash',(x+.064,yy,depth(yy)+.006),(.020,.006,.008),'key',.0009)
  for r in (0,1) if t!='LOD1' else (0,):
   yy=-.152-r*.113;zz=depth(yy)
   band('encoder / flared knurl',[(zz,.041,.041),(zz+.009,.043,.043),(zz+.039,.036,.036),(zz+.048,.034,.034)],'rubber',30 if hi else 12 if t=='LOD0' else 8,(x,yy,0),waves=.065)
   if t!='LOD1':pipe('encoder index',[(x,yy,zz+.049),(x+.011,yy-.019,zz+.049)],.0026,'mint',5)
 for j in range(6 if t!='LOD1' else 3):
  y=.200-j*(.066 if t!='LOD1' else .132);box('meter strip',(-.702,y,depth(y)+.010),(.044,.037,.012),'mint' if j<4 else 'vermilion',.002)
 if hi:
  for side in (-1,1):
   for yy in (-.315,.285):band('recessed cover screw',[(depth(yy)+.002,.010,.010),(depth(yy)+.006,.009,.009)],'nickel',16,(side*.706,yy,0))
FUN=locals().copy();script=lib[lib.index('for fam in families:'):]
script=script[:script.index(" gallery={'fixture'")]+" gallery={'shrine_dragon':(-.77,0.,0.),'mixer_bank':(.78,0.,0.)}\n"+script[script.index(" ob.location=gallery"):];script=script.replace('  top=FUN[fam]();','  if fam==\'mixer_bank\' and t==\'LOD0\':corners=1\n  top=FUN[fam]();').replace('Club_H1_meshmasters.blend','Club_H3_meshmasters.blend').replace('6 family sources','2 additional hero families')
exec(compile(script,'<H3 build>','exec'))
