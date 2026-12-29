import sys; sys.path.insert(0,'tools')
from sculpt import *
import sculpt
only=set(sys.argv[2:]) ; want=lambda d: not only or d in only
PEAR=[[0,0],[.3,.012],[.56,.13],[.665,.38],[.62,.66],[.47,.93],[.33,1.12],[.2,1.24],[.12,1.3],[0,1.315]]
pear=lathe(PEAR)
def bodyR(y): # radius of the pear at a height
    P=np.array(PEAR); return np.interp(y,P[:,1],P[:,0])
def on(y,ang,out=0): r=bodyR(y)+out; return (r*np.sin(ang),y,r*np.cos(ang))
# ---------- heads (origin at the neck, face towards +z)
def head(d,skin='skin',ear=.075,cheek=.0,nose=(.052,.1),fat=1.0,lobe=True,uv='head'):
    base=U(ell((0,.34,0),(.335*fat,.375,.33)),sphere((.13*fat,.23,.16),.17+cheek),sphere((-.13*fat,.23,.16),.17+cheek),sphere((0,.09,.16),.115),k=.09)
    no=U(ell((0,.345,.325),(.03,.075,.045)),ell((0,.29,.36),(nose[0],.045,.05)),k=.04)
    ears=mirror(U(ell((.335*fat,.33,-.02),(.035,ear*1.25,ear)),sphere((.335*fat,.255,.0),.03),k=.02))
    lids=mirror(ell((.118,.375,.285),(.082,.05,.04)))
    f=U(base,no,ears,lids,cap((0,-.06,0),(0,.1,0),.13),k=.028)
    part(d,'head.face',f,(-.5,-.2,-.42),(.5,.78,.5),skin,.015,9000,uv=uv)
def hair_cap(d,mat='hair',line=.5,name='hair'):
    f=sub(ell((0,.36,-.015),(.362,.392,.362)),U(ell((0,.2,.3),(.31,.36,.32)),half(1,.12)),.02)
    part(d,'head.'+name,f,(-.5,0,-.5),(.5,.85,.5),mat,.016,3500)
def stache(d,w=1,h=1,curl=1,mat='hair',y=.225,z=.375):
    pts=[(.012,y+.01,z+.005),(.075*w,y-.02*h,z-.0),(.16*w,y-.03*h,z-.05),(.245*w,y+.03*h*curl,z-.075),(.285*w,y+.115*h*curl,z-.09),(.245*w,y+.165*h*curl,z-.07)]
    f=mirror(chain(pts,[.032,.043,.036,.025,.016,.012],.03)); part(d,'head.stache',f,(-.42,0,.05),(.42,.6,.5),mat,.0095,3000)
def earring(d,kind='drop'):
    f=mirror(U(sphere((.345,.225,.02),.03),cone((.345,.13,.02),.055,.02,.06),*[sphere((.345+.045*np.cos(a),.12,.02+.045*np.sin(a)),.014) for a in np.arange(0,6.2,1.05)],k=.008)) if kind=='jhumka' else mirror(U(sphere((.345,.215,.02),.036),sphere((.345,.165,.02),.022),k=.01))
    part(d,'head.ear',f,(-.45,.05,-.1),(.45,.3,.12),'gold',.0105,1600)
def beads(d,rows,mat,r=.022,name='beads',n=26):
    S=[]
    for (y0,drop,wide) in rows:
        for a in np.linspace(-wide,wide,n): y=y0-drop*np.cos(a/wide*np.pi/2)**1.4; S.append(sphere(on(y,a,.008),r))
    part(d,'body.'+name,U(*S),(-.62,.5,-.1),(.62,1.3,.75),mat,.0125,5000)
def arm(d,sh,el,ha,mat,skin='skin',r=.105,name='',cuff=True,bang=0):
    A=chain([sh,el,ha],[r*1.02,r,r*.74],.05); d2=np.array(ha,float)-np.array(el,float); u=d2/np.linalg.norm(d2); hp=np.array(ha)+u*.075
    lo=np.minimum(np.minimum(sh,el),ha)-.2; hi=np.maximum(np.maximum(sh,el),ha)+.2
    part(d,f'body.sleeve{name}',A,lo,hi,mat,.016,2200)
    hand=U(ell(hp,(.075,.055,.075)),*[cap(hp+u*.03+np.array([0,.03*(i-1.5),0]),hp+u*.115+np.array([0,.026*(i-1.5),.01]),.021) for i in range(4)],cap(hp+np.array([0,.04,.02]),hp+u*.05+np.array([0,.095,.02]),.02),k=.018)
    part(d,f'body.hand{name}',hand,hp-.22,hp+.22,skin,.0105,2200)
    if cuff or bang:
        def ring(p0,R,t): # torus around the forearm axis
            a=np.array(p0,float)
            def f(p): q=p-a; h=q@u; m=np.sqrt(np.maximum((q*q).sum(-1)-h*h,0))-R; return np.sqrt(m*m+h*h)-t
            return f
        rr=r*.8; k=max(1,bang); f=U(*[ring(np.array(ha)-u*(.0+i*.042),rr+i*.004,.019) for i in range(k)]); part(d,f'body.cuff{name}',f,lo,hi,'gold',.0115,1800)
def cyl_uv(): pass
SK='skin'
# ---------- 1. Raja
if want('raja') or want('ravan'):
  if want('raja'):
    d='raja'; part(d,'body.robe',pear,(-.72,-.03,-.72),(.72,1.36,.72),'robe',.024,6000,uv='cyl')
    arm(d,(-.36,1.0,.06),(-.6,.66,.3),(-.27,.6,.6),'robe2',name='L'); arm(d,(.36,1.0,.06),(.62,.74,.32),(.3,.86,.52),'robe2',name='R')
    beads(d,[(1.17,.17,1.25),(1.13,.3,1.05)],'pearl',.021); beads(d,[(1.2,.1,1.4)],'red',.026,'rubies',14)
    part(d,'body.pendant',U(ell((0,.79,.575),(.062,.075,.03)),k=.01),(-.12,.65,.45),(.12,.95,.7),'gold',.01,900)
    rose=np.array([.2,.985,.63]); part(d,'body.stem',U(cap((.24,.8,.68),(.205,.95,.64),.012),ell((.27,.9,.67),(.04,.018,.02)),k=.01),(.1,.7,.55),(.36,1.05,.78),'green',.009,700)
    part(d,'body.rose',U(sphere(rose,.05),*[tr(shell(sphere((0,0,0),.05+.012*i),.008),rose+np.array([.012*np.cos(i*2.4),.004*i,.012*np.sin(i*2.4)])) for i in range(3)],k=.004),rose-.1,rose+.1,'red',.0085,2000)
    head(d); stache(d); earring(d)
    folds=[torus((0,.6+.052*i,-.01),.335-.022*i-.0018*i*i*2,.088-.004*i,1,(.16*(-1)**i-.05,.2*(-1)**i)) for i in range(6)]
    tb=U(*folds,ell((0,.72,-.02),(.3,.24,.3)),k=.012); part(d,'head.turban',tb,(-.52,.4,-.52),(.52,1.1,.52),'turban',.0155,8000)
    part(d,'head.gem',ell((0,.72,.40),(.055,.075,.035)),(-.1,.6,.3),(.1,.85,.48),'red',.009,800)
    part(d,'head.brooch',U(*[sphere((.085*np.cos(a),.72+.108*np.sin(a),.39),.022) for a in np.arange(0,6.28,.571)],torus((0,.72,.385),.072,.014,2,squash=1.0),k=.008),(-.14,.58,.3),(.14,.88,.46),'gold',.0095,1500)
    pl=chain([(0,.84,.37),(0,1.0,.37),(.02,1.16,.33),(.06,1.29,.25),(.12,1.36,.15)],[.02,.05,.072,.062,.02],.04); part(d,'head.plume',pl,(-.14,.78,.05),(.26,1.45,.48),'plume',.0125,2200)
# ---------- 2. Rani
if want('rani'):
    d='rani'; part(d,'body.robe',pear,(-.72,-.03,-.72),(.72,1.36,.72),'robe',.024,6000,uv='cyl')
    arm(d,(-.35,.98,.06),(-.58,.66,.3),(-.2,.58,.63),'choli',name='L',bang=4); arm(d,(.35,.98,.06),(.58,.66,.3),(.2,.63,.63),'choli',name='R',bang=4)
    beads(d,[(1.18,.12,1.3)],'gold',.026,'choker',16); beads(d,[(1.15,.32,1.0)],'pearl',.02)
    part(d,'body.pendant',U(sphere((0,.8,.575),.05),sphere((0,.735,.6),.025),k=.01),(-.1,.66,.45),(.1,.9,.7),'red',.01,900)
    lot=np.array([0,.78,.74]); 
    head(d,cheek=.012,nose=(.042,.1)); hair_cap(d); earring(d,'jhumka')
    veil=sub(shell(U(ell((0,.38,-.05),(.43,.47,.43)),k=.05),.018),U(half(2,.085,-1),half(1,-.02)),.02); part(d,'head.veil',veil,(-.52,-.1,-.56),(.52,.95,.2),'veil',.0145,6000)
    rim=[]; 
    for a in np.linspace(-.35,np.pi+.35,44): rim.append((.43*np.cos(a)*.985,.38+.47*np.sin(a)*.985,.085-.0))
    part(d,'head.border',chain(rim,.024,.01),(-.52,.1,-.02),(.52,.95,.2),'gold',.0125,3500)
    part(d,'head.tikka',U(sphere((0,.575,.335),.036),*[sphere((0,.62+.03*i,.315-.02*i-.006*i*i),.014) for i in range(4)],k=.006),(-.08,.5,.18),(.08,.78,.42),'gold',.0095,900)
    part(d,'head.nath',U(torus((-.06,.262,.388),.03,.007,2),sphere((-.06,.232,.392),.013),k=.004),(-.16,.18,.33),(0,.33,.45),'gold',.0075,900)
# ---------- 3. Chintu, the grandson
if want('chintu'):
    d='chintu'; part(d,'body.robe',pear,(-.72,-.03,-.72),(.72,1.36,.72),'robe',.026,4500,uv='cyl')
    arm(d,(-.35,.95,.06),(-.6,.66,.28),(-.28,.56,.6),'robe2',name='L',cuff=False); arm(d,(.36,.98,.06),(.66,.9,.3),(.56,1.1,.5),'robe2',name='R',cuff=False)
    s=np.array([.6,1.28,.56]); part(d,'body.stick',cap((.55,1.05,.56),s,.014),(.4,.95,.45),(.75,1.4,.68),'wood',.009,500)
    blades=[]; 
    for i in range(6): a=i*np.pi/3; c=s+np.array([.105*np.cos(a),.105*np.sin(a),.03]); blades.append(tr(ell((0,0,0),(.1,.048,.014)),c,0,0)) if False else blades.append(cap(s+np.array([0,0,.03]),s+np.array([.17*np.cos(a),.17*np.sin(a),.03]),.018,.05))
    part(d,'body.wheel',U(*blades,k=.01),s+np.array([-.25,-.25,-.04]),s+np.array([.25,.25,.12]),'pin',.0105,2500)
    head(d,ear=.1,cheek=.03,fat=1.06,nose=(.045,.1)); f=sub(ell((0,.37,-.015),(.372,.385,.355)),U(ell((0,.17,.3),(.36,.4,.34)),half(1,.2)),.02); part(d,'head.hair',U(f,chain([(0,.72,-.02),(0,.83,0),(.05,.9,.04),(.12,.9,.05)],[.07,.05,.035,.012],.03),k=.03),(-.5,.1,-.5),(.5,1.0,.5),'hair',.0145,4000)
    part(d,'head.tie',torus((0,.775,-.01),.055,.022,1),(-.12,.7,-.12),(.12,.85,.12),'red',.009,700)
# ---------- 4. cat (faces the camera)
if want('cat'):
    d='cat'; b=U(ell((0,.3,0),(.3,.31,.3)),ell((0,.52,.05),(.2,.28,.2)),mirror(ell((.2,.14,.12),(.13,.14,.2))),k=.09); part(d,'body.fur',U(b,mirror(cap((.085,.45,.17),(.085,.06,.25),.062,.055)),mirror(ell((.085,.045,.29),(.068,.045,.09))),mirror(ell((.21,.045,.27),(.075,.045,.1))),k=.035),(-.42,-.02,-.36),(.42,.86,.46),'fur',.0165,7000)
    h=U(ell((0,.2,0),(.29,.235,.235)),mirror(sphere((.075,.125,.2),.075)),sphere((0,.09,.17),.07),k=.05); ears=mirror(cap((.17,.33,.0),(.235,.5,-.01),.085,.018)); part(d,'head.fur',U(h,ears,k=.05),(-.4,-.06,-.32),(.4,.6,.36),'fur2',.0135,7000)
    part(d,'head.nose',U(ell((0,.17,.275),(.03,.021,.02))),(-.06,.12,.22),(.06,.22,.32),'pink',.007,500)
    part(d,'body.collar',torus((0,.665,.05),.175,.028,1,(.1,0)),(-.26,.58,-.2),(.26,.75,.3),'red',.0115,1500); part(d,'body.bell',U(sphere((0,.605,.24),.05),torus((0,.605,.24),.048,.01,1),k=.005),(-.08,.52,.15),(.08,.68,.32),'gold',.0095,900)
    part(d,'tail.fur',chain([(0,0,0),(.14,.03,-.02),(.27,.14,-.03),(.31,.32,-.02),(.24,.46,0),(.15,.5,.01)],[.06,.062,.06,.056,.05,.036],.04),(-.1,-.1,-.12),(.42,.6,.12),'fur3',.0145,2500)
# ---------- 5. goat on wheels (side on, looking right)
def wheels(d,xs,z,r,cart,name='cart',y=.0):
    part(d,f'body.{name}',box((0,cart[1],0),(cart[0],.035,z-.02),.02),(-cart[0]-.05,cart[1]-.08,-z-.02),(cart[0]+.05,cart[1]+.08,z+.02),'wood',.018,900)
    for i,x in enumerate(xs): 
        w=U(*[inter(cyl((0,0,s*z),r,.045,2,.015),lambda p: -np.minimum.reduce([length((p-V(r*.6*np.cos(a),r*.6*np.sin(a),0))[...,:2])-r*.17 for a in np.arange(0,6.2,1.2566)])) for s in(-1,1)]); part(d,f'wheel{i}.w',w,(-r-.03,-r-.03,-z-.08),(r+.03,r+.03,z+.08),'wheel',.0165,2600,pivot=(0,0,0)); OUT[-1]['at']=OUTL[-1]['at']=[x,r,0]
        part(d,f'wheel{i}.hub',U(*[sphere((0,0,s*(z+.045)),r*.22) for s in(-1,1)],cyl((0,0,0),.022,z,2)),(-r*.4,-r*.4,-z-.12),(r*.4,r*.4,z+.12),'gold',.014,900)
if want('goat'):
    d='goat'; wheels(d,(-.42,.42),.26,.15,(.62,.19))
    legs=[cap((x,.62,z),(x+.0,.27,z),.075,.052) for x in(-.3,.33) for z in(-.12,.12)]; bd=U(ell((-.0,.74,0),(.46,.24,.225)),ell((.3,.82,0),(.2,.22,.18)),cap((.36,.88,0),(.52,1.16,0),.14,.105),*legs,cap((-.42,.86,0),(-.53,1.0,0),.05,.025),k=.05); part(d,'body.fur',bd,(-.65,.2,-.32),(.75,1.36,.32),'fur',.0195,7000)
    part(d,'body.hoof',U(*[cap((x,.285,z),(x,.235,z),.056,.062) for x in(-.3,.33) for z in(-.12,.12)]),(-.4,.15,-.22),(.45,.35,.22),'dark',.014,900)
    hd=U(ell((.06,.06,0),(.17,.15,.13)),cap((.1,.04,0),(.29,-.05,0),.105,.075),k=.05); part(d,'head.fur',U(hd,mirror_z:=U(cap((0,.09,.1),(-.1,-.03,.23),.05,.03),cap((0,.09,-.1),(-.1,-.03,-.23),.05,.03)),k=.03),(-.25,-.2,-.32),(.42,.26,.32),'fur2',.0125,4500)
    part(d,'head.horn',U(*[chain([(.02,.16,s*.06),(-.05,.31,s*.09),(-.17,.38,s*.12),(-.27,.34,s*.14)],[.045,.037,.027,.011],.02) for s in(-1,1)]),(-.36,.08,-.24),(.12,.46,.24),'horn',.0115,2200); part(d,'head.beard',cap((.2,-.085,0),(.15,-.27,0),.05,.012),(.06,-.34,-.08),(.3,0,.08),'white',.0105,700)
    part(d,'body.cloth',inter(shell(U(ell((-.03,.75,0),(.475,.255,.245)),k=.05),.016),lambda p: np.maximum(np.abs(p[...,0]+.06)-.24,.66-p[...,1])),(-.4,.6,-.32),(.3,1.08,.32),'cloth',.0145,3500)
    part(d,'body.bell',U(sphere((.55,.93,.0),.06),k=0),(.45,.84,-.1),(.66,1.02,.1),'gold',.0105,700)
# ---------- 6. elephant (three-quarter is done by turning it; built looking right)
if want('elephant'):
    d='elephant'; wheels(d,(-.95,.95),.52,.27,(1.32,.36))
    legs=[cap((x,1.25,z),(x*1.02,.5,z),.27,.225) for x in(-.72,.72) for z in(-.27,.27)]; bd=U(ell((-.05,1.72,0),(1.14,.72,.62)),ell((.62,1.9,0),(.58,.58,.5)),*legs,k=.12); part(d,'body.hide',bd,(-1.35,.34,-.75),(1.35,2.6,.75),'hide',.036,9000)
    part(d,'body.toes',U(*[ell((x*1.02+.2*np.cos(a),.44,z+.2*np.sin(a)),(.05,.055,.05)) for x in(-.72,.72) for z in(-.27,.27) for a in np.arange(-2.2,2.3,.73)]),(-1.15,.34,-.6),(1.15,.54,.6),'ivory',.02,2500)
    part(d,'body.anklet',U(*[torus((x*1.015,.66,z),.25,.035,1) for x in(-.72,.72) for z in(-.27,.27)]),(-1.1,.56,-.62),(1.1,.76,.62),'gold',.021,3000)
    hd=U(ell((0,.12,0),(.5,.56,.44)),mirror_z(lambda p:p) if False else U(sphere((-.05,.5,.17),.27),sphere((-.05,.5,-.17),.27)),k=.13); hd=U(hd,U(ell((.26,.1,.27),(.09,.075,.06)),ell((.26,.1,-.27),(.09,.075,.06))),k=.03); part(d,'head.hide',hd,(-.62,-.55,-.55),(.62,.86,.55),'hide2',.028,6500)
    for z,n in((1,'earF'),(-1,'earB')): part(d,f'{n}.hide',sub(ell((0,0,0),(.42,.55,.06)),half(0,.26,-1),.05) if False else U(ell((-.18,-.05,0),(.36,.5,.055)),ell((-.12,-.38,0),(.2,.26,.045)),k=.08),(-.62,-.72,-.12),(.25,.52,.12),'ear',.022,3000)
    part(d,'trunk.hide',U(chain([(0,0,0),(.2,-.34,0),(.3,-.72,0),(.34,-1.02,0),(.5,-1.24,0),(.72,-1.24,0),(.8,-1.08,0)],[.24,.2,.16,.135,.115,.1,.085],.06),*[torus((.12+.028*i,-.2-.095*i,0),.205-.0125*i,.022,1,(0,.35-.03*i)) for i in range(9)],k=.03),(-.3,-1.45,-.34),(1.0,.26,.34),'trunk',.021,6000)
    part(d,'head.tusk',U(*[chain([(.3,-.24,s*.2),(.52,-.4,s*.26),(.74,-.36,s*.28)],[.075,.06,.022],.03) for s in(-1,1)]),(.18,-.55,-.4),(.86,-.12,.4),'ivory',.0165,2200); part(d,'head.ring',U(*[torus((.4,-.312,s*.225),.082,.022,0,(0,.62)) for s in(-1,1)],k=0),(.25,-.46,-.36),(.55,-.18,.36),'gold',.014,1500)
    cl=inter(shell(U(ell((-.05,1.74,0),(1.17,.75,.66)),k=.05),.026),lambda p: np.maximum(np.abs(p[...,0]+.12)-.62,1.42-p[...,1])); part(d,'body.cloth',cl,(-.85,1.3,-.8),(.6,2.6,.8),'cloth',.0275,6000)
    part(d,'body.fringe',U(*[sphere((x,1.40,s*(.625-.0*abs(x))),.042) for x in np.linspace(-.72,.48,15) for s in(-1,1)]),(-.85,1.3,-.75),(.6,1.5,.75),'gold',.02,3500)
    part(d,'head.cap',inter(shell(U(ell((0,.12,0),(.53,.59,.47)),sphere((-.05,.5,.17),.3),sphere((-.05,.5,-.17),.3),k=.13),.024),lambda p: np.maximum(.3-p[...,1]-p[...,0]*-.35+0*p[...,0],np.abs(p[...,2])*1.0-.30-(p[...,1]-.3)*.45)),(-.62,.0,-.6),(.66,.95,.6),'cap',.024,5000)
    part(d,'howdah.box',U(box((0,.06,0),(.44,.055,.36),.03),*[cyl((x,.42,z),.03,.36) for x in(-.38,.38) for z in(-.3,.3)],box((0,.24,.32),(.4,.022,.02),.01),box((0,.24,-.32),(.4,.022,.02),.01),k=.012),(-.55,-.03,-.45),(.55,.85,.45),'gold',.0205,4500)
    part(d,'howdah.roof',U(cap((0,.86,0),(0,1.12,0),.36,.12) if False else lathe([[0,.78],[.5,.79],[.5,.85],[.42,.98],[.26,1.1],[.1,1.19],[.03,1.28],[0,1.3]]),k=.01),(-.6,.72,-.6),(.6,1.36,.6),'roof',.0225,3000); part(d,'howdah.knob',U(sphere((0,1.34,0),.06),cone((0,1.36,0),.035,.006,.13),k=.01),(-.1,1.25,-.1),(.1,1.55,.1),'gold',.0135,900)
# ---------- 7. Dadi, the grandmother who is not quite there
if want('dadi'):
    d='dadi'; wis=lambda a,y: 1+.05*np.sin(a*7+y*9)*np.clip((.75-y)*1.6,0,1); f=U(lathe([[0,-.35],[.1,-.3],[.34,-.05],[.5,.25],[.55,.5],[.5,.76],[.4,.98],[.28,1.15],[.18,1.26],[0,1.3]],wis),k=.02)
    part(d,'body.robe',U(f,chain([(.02,-.2,0),(.16,-.45,.02),(.08,-.66,.05),(.2,-.84,.05)],[.16,.11,.065,.012],.06),k=.08),(-.7,-.95,-.7),(.7,1.36,.7),'ghost',.025,7000)
    arm(d,(-.33,.98,.06),(-.56,.7,.3),(-.33,.86,.56),'ghost',name='L',cuff=False,skin='ghostskin',r=.095); arm(d,(.33,.98,.06),(.56,.7,.3),(.33,.86,.56),'ghost',name='R',cuff=False,skin='ghostskin',r=.095)
    head(d,skin='ghostface',nose=(.06,.1)); part(d,'head.hair',sub(ell((0,.36,-.015),(.36,.39,.36)),U(ell((0,.2,.3),(.3,.36,.32)),half(1,.12)),.02),(-.5,0,-.5),(.5,.85,.5),'ghosthair',.017,3000)
    veil=sub(shell(ell((0,.37,-.05),(.44,.48,.44)),.018),U(half(2,.06,-1),half(1,-.06)),.02); part(d,'head.veil',veil,(-.54,-.15,-.58),(.54,.95,.2),'ghost',.0155,5000)
    part(d,'head.specs',U(mirror(torus((.12,.365,.36),.092,.0125,2)),chain([(-.035,.375,.375),(0,.39,.38),(.035,.375,.375)],.011,.005),mirror(cap((.21,.37,.34),(.335,.36,.03),.01)),k=.004),(-.4,.22,-.02),(.4,.5,.42),'gold',.0088,2500)
# ---------- 8. dancer
if want('dancer'):
    d='dancer'; pl=lambda a,y: 1+.045*np.cos(a*22)*np.clip((.95-y)*2,0,1); part(d,'body.stand',U(lathe([[0,0],[.34,0],[.36,.05],[.33,.13],[.2,.17],[.0,.18]]),k=0),(-.45,-.03,-.45),(.45,.24,.45),'dark',.02,1500)
    part(d,'body.feet',mirror(U(ell((.1,.21,.06),(.075,.05,.14)),cap((.1,.22,0),(.1,.5,0),.06,.06),k=.03)),(-.25,.12,-.2),(.25,.55,.26),'skin',.0145,1500)
    part(d,'body.skirt',lathe([[0,.36],[.45,.365],[.53,.38],[.5,.5],[.42,.72],[.31,.95],[.2,1.1],[.16,1.17],[0,1.18]],pl),(-.62,.32,-.62),(.62,1.22,.62),'skirt',.017,14000,uv='cyl')
    part(d,'body.fan',tr(inter(lathe([[0,0],[.34,.0],[.27,.2],[.12,.42],[0,.45]],lambda a,y:1+.06*np.cos(a*16)),half(2,-.0,-1)),(0,.7,.12),0,0),(-.45,.66,.0),(.45,1.2,.55),'fan',.0135,5000)
    part(d,'body.belt',U(torus((0,1.13,0),.185,.034,1),*[sphere((.2*np.sin(a),1.07,.2*np.cos(a)),.022) for a in np.arange(-1.5,1.6,.25)],k=.006),(-.28,1.0,-.28),(.28,1.2,.28),'gold',.0125,2500)
    part(d,'body.torso',U(ell((0,1.36,0),(.215,.25,.16)),mirror(sphere((.2,1.5,0),.085)),mirror(sphere((.08,1.4,.1),.09)),cap((0,1.55,0),(0,1.64,0),.075,.07),k=.05),(-.36,1.1,-.24),(.36,1.68,.26),'choli',.0145,4500,uv='flat')
    head(d,cheek=.01,nose=(.04,.1)); hair_cap(d); earring(d,'jhumka'); part(d,'head.crown',U(torus((0,.55,-.01),.33,.03,1,(-.22,0)),*[sphere((.33*np.sin(a),.575+.075*np.cos(a)+.03*(i%2),.33*np.cos(a)*.95),.028) for i,a in enumerate(np.linspace(-1.5,1.5,13))],lathe([[0,.62],[.3,.63],[.27,.74],[.18,.86],[.11,.96],[.05,1.06],[0,1.1]]),k=.012),(-.42,.42,-.42),(.42,1.14,.42),'gold',.014,5000); part(d,'head.gem',ell((0,.72,.27),(.045,.055,.03)),(-.08,.6,.2),(.08,.82,.34),'red',.009,600)
    part(d,'head.jas',U(*[sphere((.36*np.cos(a),.44+.3*np.sin(a),-.1),.036) for a in np.linspace(-.5,3.64,20)]),(-.46,.1,-.2),(.46,.84,.05),'pearl',.013,3000)
    part(d,'uparm.sleeve',U(cap((0,0,0),(0,-.13,0),.082,.075),k=.02),(-.12,-.24,-.12),(.12,.12,.12),'choli',.0125,1200); part(d,'uparm.skin',cap((0,-.1,0),(0,-.33,0),.06,.052),(-.1,-.42,-.1),(.1,-.02,.1),'skin',.0125,900); part(d,'uparm.band',torus((0,-.21,0),.06,.017,1),(-.1,-.25,-.1),(.1,-.17,.1),'gold',.0095,700)
    hd=U(cap((0,0,0),(0,-.27,0),.052,.04),ell((0,-.33,0),(.05,.06,.028)),*[cap((.013*(i-1.5)*1.6,-.36,0),(.028*(i-1.5)*1.5,-.47,.0),.0145) for i in range(4)],cap((.04,-.32,0),(.095,-.37,.01),.0145),k=.014); part(d,'forearm.skin',hd,(-.12,-.52,-.09),(.15,.08,.09),'skin',.0095,3000); part(d,'forearm.bangle',U(*[torus((0,-.2-.033*i,0),.052,.013,1) for i in range(3)]),(-.09,-.31,-.09),(.09,-.17,.09),'gold',.0085,1400)
# ---------- 9. Raja dressed as Ravana
if want('ravan'):
    d='ravan'; part(d,'body.robe',pear,(-.72,-.03,-.72),(.72,1.36,.72),'robe',.024,6000,uv='cyl')
    part(d,'body.collar',U(*[ell(on(1.0-.13*np.cos(a*1.1)**2,a,.02),(.075,.1,.05)) for a in np.linspace(-1.25,1.25,11)],k=.008),(-.62,.65,-.1),(.62,1.2,.75),'gold',.0145,4500); beads(d,[(1.19,.12,1.35)],'red',.03,'rubies',14)
    head(d,cheek=.0,nose=(.06,.1)); stache(d,1.12,1.25,1.25); earring(d)
    part(d,'head.crown',U(torus((0,.55,-.01),.335,.042,1,(-.18,0)),lathe([[0,.56],[.32,.57],[.34,.64],[.27,.7],[.29,.78],[.21,.84],[.22,.92],[.13,.98],[.12,1.06],[.05,1.12],[.02,1.24],[0,1.26]]),*[cap((.33*np.sin(a),.57,.33*np.cos(a)),(.37*np.sin(a),.74+.05*np.cos(a),.37*np.cos(a)),.045,.012) for a in np.linspace(-1.3,1.3,7)],k=.014),(-.48,.4,-.48),(.48,1.32,.48),'gold',.0145,8000); part(d,'head.gem',U(ell((0,.63,.375),(.05,.06,.035)),*[sphere((.36*np.sin(a),.6,.36*np.cos(a)*.98),.026) for a in(-.95,-.5,.5,.95)]),(-.4,.5,.1),(.4,.72,.46),'red',.0105,1800)
# ---------- 10. the photographer
if want('you'):
    d='you'; part(d,'body.robe',pear,(-.72,-.03,-.72),(.72,1.36,.72),'robe',.026,4500,uv='cyl')
    arm(d,(-.35,.98,.06),(-.6,.66,.28),(-.24,.7,.6),'robe',name='L',cuff=False); arm(d,(.35,.98,.06),(.6,.66,.28),(.24,.7,.6),'robe',name='R',cuff=False)
    part(d,'body.cam',U(box((0,.74,.74),(.2,.16,.11),.02),k=0),(-.26,.54,.58),(.26,.94,.9),'wood',.0145,1200); part(d,'body.lens',U(cyl((0,.74,.89),.095,.06,2,.012),torus((0,.74,.95),.09,.018,2),torus((0,.74,.86),.105,.016,2),k=.004),(-.16,.6,.8),(.16,.88,1.0),'gold',.0105,2000); part(d,'body.glass',sphere((0,.74,.92),.066),(-.09,.65,.84),(.09,.83,1.0),'dark',.0115,600)
    head(d,ear=.08); f=U(lathe([[0,.52],[.37,.53],[.385,.58],[.36,.72],[.25,.8],[0,.82]]),k=0); part(d,'head.cap',f,(-.45,.48,-.45),(.45,.88,.45),'hat',.0165,2500); part(d,'head.capband',torus((0,.565,0),.378,.02,1),(-.45,.52,-.45),(.45,.61,.45),'gold',.0135,1800); hair_cap(d)
save(sys.argv[1] if len(sys.argv)>1 else 'game/assets/cast')
