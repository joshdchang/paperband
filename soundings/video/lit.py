"""Lit places for a film: Blender as a Python module builds a scene, lights it and draws it, and the film draws in chalk where that light falls.
One render holds three things: blue is moonlight, red is every warm light, green is what gets coloured in (a car, a bus).

This is the kit: materials, a car, pines, bare trees, snow, fog, lamps, a camera. The film's own places are in film/sets/places.py, one function each, listed in SETS.
`soundings film sets` runs it, in Blender's own Python (models/blender), not this one's:  lit.py FOLDER PLACE [first last]
draws FOLDER/PLACE/0000.png, 0002.png ...: numbered as the film's 24 a second, and drawn for every other one, 12 a second.
A place with a car is drawn a second time into FOLDER/PLACE_id, which says what is what instead of how it is lit: see parts()."""
import bpy,sys,os,math,time,numpy as np
from mathutils import Vector,Matrix
OUT,SHOT=sys.argv[1:3]; rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; D=bpy.data; COL=S.collection
ez=lambda u:(lambda u:u*u*(3-2*u))(min(1.,max(0.,u))); lerp=lambda a,b,u:a+(b-a)*u
_L=np.random.default_rng(1).random((256,256))
def vn(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); i=np.floor(x).astype(int); j=np.floor(y).astype(int); u=x-i; v=y-j; u=u*u*(3-2*u); v=v*v*(3-2*v); g=lambda a,b:_L[a&255,b&255]
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v-.5
fbm=lambda x,y,n=4:sum(vn(x*2**k+9*k,y*2**k)/2**k for k in range(n))
# ---- materials
def mat(name,a=.8,g=0.,r=0.,rough=.8,b=0.,cam=0.):
    m=D.materials.new(name); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputMaterial'); d=n.nodes.new('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value=(a,a,a,1); d.inputs['Roughness'].default_value=rough; last=d.outputs[0]
    if g or r or b:
        e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1 if r else 0,1 if g else 0,1 if b else 0,1); e.inputs[1].default_value=g or r or b; ad=n.nodes.new('ShaderNodeAddShader'); n.links.new(last,ad.inputs[0])
        if g: mx=n.nodes.new('ShaderNodeMixShader'); bl=n.nodes.new('ShaderNodeEmission'); bl.inputs[1].default_value=0; lp=n.nodes.new('ShaderNodeLightPath'); n.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); n.links.new(bl.outputs[0],mx.inputs[1]); n.links.new(e.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],ad.inputs[1])
        else: n.links.new(e.outputs[0],ad.inputs[1])
        last=ad.outputs[0]
    if cam: e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,1,1); lp=n.nodes.new('ShaderNodeLightPath'); n.links.new(lp.outputs['Is Camera Ray'],e.inputs[1]); ad=n.nodes.new('ShaderNodeAddShader'); n.links.new(last,ad.inputs[0]); n.links.new(e.outputs[0],ad.inputs[1]); last=ad.outputs[0]     # seen by the camera, lights nothing
    n.links.new(last,o.inputs[0]); return m
SNOW=mat('snow',.86); BARK=mat('bark',.10); PINE=mat('pine',.55); BODY=mat('body',.5,g=.8,rough=.35); DARK=mat('dark',.03,rough=.4); CHROME=mat('chrome',.8,rough=.25); WALL=mat('wall',.35); PIPE=mat('pipe',.45)
def mesh(name,V,F,m,smooth=False,link=True):
    me=D.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.materials.append(m); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=D.objects.new(name,me)
    if link: COL.objects.link(o)
    return o
def box(name,c,s,m,bev=0.,par=None,rot=(0,0,0)):
    V=[(x*s[0]/2,y*s[1]/2,z*s[2]/2) for x in (-1,1) for y in (-1,1) for z in (-1,1)]; o=mesh(name,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m); o.location=c; o.rotation_euler=rot
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    if par: o.parent=par
    return o
def tube(p,q,r,m,par=None,n=8,r2=None):
    p,q=Vector(p),Vector(q); d=(q-p); R=d.to_track_quat('Z','Y').to_matrix(); r2=r if r2 is None else r2; V=[]
    for k in range(n): a=2*math.pi*k/n; e=R@Vector((math.cos(a),math.sin(a),0)); V+=[p+e*r,q+e*r2]
    o=mesh('tube',V,[(2*k,2*((k+1)%n),2*((k+1)%n)+1,2*k+1) for k in range(n)]+[tuple(range(1,2*n,2)),tuple(range(2*n-2,-1,-2))],m,True)
    if par: o.parent=par
    return o
def grid(name,x0,x1,y0,y1,n,m,h):
    X,Y=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y0,y1,n),indexing='ij'); Z=h(X,Y); I=np.arange(n*n).reshape(n,n); return mesh(name,np.c_[X.ravel(),Y.ravel(),Z.ravel()],np.c_[I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel()],m,True)
def pine(k):
    """tiers of drooping, snow-heavy branches, each edge torn differently"""
    q=np.random.default_rng(k+50); V=[];F=[]; tiers=17; H_=9.
    for t in range(tiers):
        u=t/(tiers-1); z=1.1+(H_-1.6)*u; R=2.15*(1-u)**.85+.16; n=2*int(q.integers(12,17)); c=len(V); V.append((q.normal(0,.04),q.normal(0,.04),z+.95-.35*u))
        for i in range(n): a=2*math.pi*(i+q.uniform(-.25,.25))/n+t; r=R*(q.uniform(.85,1.18) if i%2 else q.uniform(.45,.62)); V.append((r*math.cos(a),r*math.sin(a),z-(.55*R*.5 if i%2 else -.05)+q.normal(0,.05)))
        F+=[(c,c+1+i,c+1+(i+1)%n) for i in range(n)]
    o=mesh(f'pine{k}',V,F,PINE,link=False); return o.data
def bare(k):
    q=np.random.default_rng(k+9); V=[];F=[]
    def seg(p,d,L,r,n):
        e=p+d*L; a=np.cross(d,(.3,.7,.2)); a/=np.linalg.norm(a); b=np.cross(d,a); c=len(V); m=5 if n>2 else 3; r2=r*.68
        for i in range(m): t=2*math.pi*i/m; w=a*math.cos(t)+b*math.sin(t); V.append(p+w*r); V.append(e+w*r2)
        F.extend([(c+2*i,c+2*((i+1)%m),c+2*((i+1)%m)+1,c+2*i+1) for i in range(m)])
        if n:
            for _ in range(int(q.integers(2,4))): g=d+q.normal(0,.42,3)+np.array([0,0,.10]); seg(e,g/np.linalg.norm(g),L*q.uniform(.6,.86),r2*q.uniform(.65,.9),n-1)
    seg(np.zeros(3),np.array([0,0,1.]),2.6,.17,6); return mesh(f'bare{k}',V,F,BARK,True,link=False).data
_P=None;_B=None
def plant(kind,x,y,z,s,a=0.):
    global _P,_B
    if kind=='pine': _P=_P or [pine(k) for k in range(7)]; me=_P[int(rng.integers(7))]
    else: _B=_B or [bare(k) for k in range(5)]; me=_B[int(rng.integers(5))]
    o=D.objects.new('t',me); o.location=(x,y,z); o.scale=(s,s,s*rng.uniform(.9,1.15)); o.rotation_euler=(rng.normal(0,.03),rng.normal(0,.03),rng.uniform(0,6.28)); COL.objects.link(o); return o
def sedan(lights=0.,dome=0.,door=0.,snow=True,tail=.0,fog=1.):
    """an old square saloon, nose to +x, driver's side -y"""
    E=D.objects.new('car',None); COL.objects.link(E); st=[(-2.25,.78,.42,.86),(-2.12,.84,.30,.92),(-1.2,.87,.26,.95),(0,.88,.25,.94),(1.0,.87,.26,.93),(2.02,.83,.30,.84),(2.22,.78,.42,.78)]; V=[];F=[]
    pr=[(-1,.12),(-1,.72),(-.93,.94),(-.80,1.),(.80,1.),(.93,.94),(1,.72),(1,.12),(.9,0),(-.9,0)]
    for x,w,z0,z1 in st: V+=[(x,a*w,z0+(z1-z0)*b) for a,b in pr]
    n=len(pr)
    for i in range(len(st)-1): F+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
    F+=[tuple(range(n-1,-1,-1)),tuple((len(st)-1)*n+k for k in range(n))]; o=mesh('body',V,F,BODY); o.parent=E; q=o.modifiers.new('b','BEVEL'); q.width=.03; q.segments=2
    lo=[(-1.62,.74),(1.02,.74)]; hi=[(-1.12,.60),(.32,.60)]; zb,zt=.93,1.40
    P=lambda i,s,top:Vector(((hi if top else lo)[i][0],s*(hi if top else lo)[i][1],zt if top else zb))
    for s in (-1,1):
        for i in (0,1): tube(P(i,s,0),P(i,s,1),.045,BODY,E)
        a,b=P(0,s,0).lerp(P(1,s,0),.52),P(0,s,1).lerp(P(1,s,1),.50); tube(a,b,.05,BODY,E); tube(P(0,s,1),P(1,s,1),.04,BODY,E)
    roof=box('roof',(-.40,0,zt+.02),(1.52,1.26,.07),BODY,.05,E); gl=mat('glass',.03,r=dome*.55,rough=.12) if dome else DARK
    V=[P(0,-1,0),P(1,-1,0),P(1,1,0),P(0,1,0),P(0,-1,1),P(1,-1,1),P(1,1,1),P(0,1,1)]; c=sum(V,Vector())/8; V=[c+(v-c)*.975 for v in V]; mesh('glass',V,[(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7),(4,5,6,7)],gl).parent=E
    E['w']=[]; W=[]
    for x in (-1.38,1.40):
        for s in (-1,1):
            tube((x,s*.70,.31),(x,s*.886,.31),.36,DARK,E,28); w=D.objects.new('wh',None); COL.objects.link(w); w.location=(x,s*.76,.30); w.parent=E; tube((0,0,0),(0,s*.13,0),.30,mat('tyre',.05),w,28); tube((0,s*.12,0),(0,s*.145,0),.20,CHROME,w,14)
            for k in range(5): a=k*2*math.pi/5; tube((.13*math.cos(a),s*.146,.13*math.sin(a)),(.13*math.cos(a),s*.152,.13*math.sin(a)),.035,DARK,w,6)
            W.append(w)
    box('bumpF',(2.27,0,.45),(.10,1.70,.13),CHROME,.03,E); box('bumpR',(-2.29,0,.45),(.10,1.70,.13),CHROME,.03,E); box('grille',(2.235,0,.64),(.03,.86,.19),DARK,0,E); [box('slat',(2.256,0,.565+.05*k),(.012,.84,.012),CHROME,0,E) for k in range(4)]; box('badge',(2.262,0,.64),(.012,.07,.09),CHROME,.01,E); box('skirt',(2.14,0,.34),(.12,1.62,.16),DARK,.02,E); box('under',(0,0,.24),(3.9,1.5,.16),DARK,0,E); box('trim',(0,-.885,.62),(3.9,.012,.025),CHROME,0,E); box('trim',(0,.885,.62),(3.9,.012,.025),CHROME,0,E)
    for x in (-.32,): box('seam',(x,-.884,.60),(.012,.012,.62),DARK,0,E); box('seam',(x,.884,.60),(.012,.012,.62),DARK,0,E)
    for s in (-1,1):
        tube((2.23,s*.58,.64),(2.262,s*.58,.64),.115,mat('lamp',.9,r=60. if lights else .0,b=0 if lights else .25,cam=1. if lights else 0.),E,20); box('tl',(-2.262,s*.62,.68),(.02,.28,.13),mat('tail',.2,r=tail or .02),0,E); box('mir',(.80,s*.93,1.0),(.09,.16,.11),BODY,.02,E)
        if lights:
            l=D.lights.new('hl','SPOT'); l.energy=lights; l.color=(1,0,0); l.spot_size=math.radians(46); l.spot_blend=.6; l.shadow_soft_size=.05; o=D.objects.new('hl',l); COL.objects.link(o); o.parent=E; o.location=(2.33,s*.58,.66); o.rotation_euler=Vector((1,s*.02,-.035)).to_track_quat('-Z','Y').to_euler()
    if snow: 
        for (x,z,a,b_) in ((-.40,zt+.09,1.45,1.18),(1.5,.90,1.1,1.3),(-1.92,.96,.5,1.3)): o=grid('cap',x-a/2,x+a/2,-b_/2,b_/2,24,SNOW,lambda X,Y,x=x,z=z,a=a,b_=b_:z-.06+.16*np.sqrt(np.clip((1-np.abs(2*(X-x)/a)**4)*(1-np.abs(2*Y/b_)**4),0,1))+.03*fbm(X*4,Y*4,2)); o.parent=E
    if door is not None and door!=0:
        h=D.objects.new('hinge',None); COL.objects.link(h); h.parent=E; h.location=(.74,-.89,0); box('panel',(-.53,0,.60),(1.04,.05,.62),BODY,.02,h); 
        for a,b in (((-1.03,0,.9),(-.92,.1,1.36)),((-.92,.1,1.36),(-.42,.1,1.36)),((-.42,.1,1.36),(0,0,.92))): tube(a,b,.025,BODY,h)
        box('hole',(.21,-.886,.62),(1.02,.02,.60),mat('in',.05,r=1.2),0,E); box('hole2',(-.02,-.74,1.14),(.86,.02,.40),mat('in2',.05,r=1.6),0,E,rot=(.30,0,0)); box('seat',(.0,-.90,.66),(.50,.03,.42),DARK,.08,E); box('seat2',(-.18,-.80,1.05),(.16,.03,.42),DARK,.05,E); E['hinge']=h.name
    return E,W
def warm(kind,loc,to,power,size=.3,size2=None,spread=None,ang=60,blend=.4):
    l=D.lights.new('w',kind); l.energy=power; l.color=(1,0,0); o=D.objects.new('w',l); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA': l.shape='RECTANGLE'; l.size=size; l.size_y=size2 or size; l.spread=math.radians(spread or 180); o.visible_camera=False
    if kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=blend; l.shadow_soft_size=size
    if kind=='POINT': l.shadow_soft_size=size
    return o
def moon(d,power,soft=1.):
    l=D.lights.new('m','SUN'); l.energy=power; l.color=(0,0,1); l.angle=math.radians(soft); o=D.objects.new('m',l); COL.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); return o
def sky(v,fog=0.,aniso=.5):
    w=D.worlds.new('w'); S.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes.get('Background') or n.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(0,0,1,1); bg.inputs[1].default_value=v; o=n.nodes.get('World Output') or n.nodes.new('ShaderNodeOutputWorld'); n.links.new(bg.outputs[0],o.inputs[0])
    if fog:                                                             # fog fills a box, so the moon still gets in
        f=box('fog',(0,0,0),(2,2,2),SNOW); f.scale=FOG[0]; f.location=FOG[1]; m=D.materials.new('fog'); m.use_nodes=True; q=m.node_tree; q.nodes.clear(); a=q.nodes.new('ShaderNodeVolumeScatter'); a.inputs['Density'].default_value=fog; a.inputs['Anisotropy'].default_value=aniso; b=q.nodes.new('ShaderNodeOutputMaterial'); q.links.new(a.outputs[0],b.inputs['Volume']); f.data.materials.clear(); f.data.materials.append(m)
FOG=[(120,120,14),(0,0,13)]
cam_=D.objects.new('cam',D.cameras.new('cam')); COL.objects.link(cam_); S.camera=cam_; cam_.data.clip_end=2000
def look(eye,at,lens=35,roll=0.): cam_.location=eye; q=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y'); cam_.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cam_.data.lens=lens
def put(E,W,x,y,z,yaw,pitch=0.,dist=0.): E.location=(x,y,z); E.rotation_euler=(0,-pitch,yaw); [setattr(w,'rotation_euler',(0,dist/.30,0)) for w in W]
def forest(n,x0,x1,y0,y1,h,ok,kind='pine',s=(.7,1.25),gap=2.2):
    P=[]; cell={}
    for _ in range(n*4):
        x,y=rng.uniform(x0,x1),rng.uniform(y0,y1); c=(int(x//gap),int(y//gap))
        if not ok(x,y) or c in cell: continue
        cell[c]=1; plant(kind,x,y,float(h(x,y))-.15,rng.uniform(*s)); P.append((x,y))
        if len(P)>=n: break
SAMPLES=int(os.environ.get('SM','6')); RES=(960,540)      # a place can ask for more: global RES
exec(open(os.environ['PLACES']).read())
f=SETS[SHOT](); N=f.n
def parts():
    """instead of light, say what is what: red = any of the car, green = its paint (more where a face looks up or forward), blue = its bright parts"""
    def flat(name,rgb,shade=False):
        m=D.materials.new(name); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); e=n.nodes.new('ShaderNodeEmission'); o=n.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=(*rgb,1); n.links.new(e.outputs[0],o.inputs[0])
        if shade:
            g=n.nodes.new('ShaderNodeNewGeometry'); d=n.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.inputs[1].default_value=(.28,-.42,.86); n.links.new(g.outputs['Normal'],d.inputs[0]); r=n.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=-.3; r.inputs[2].default_value=1.; r.inputs[3].default_value=.16; r.inputs[4].default_value=1.; n.links.new(d.outputs['Value'],r.inputs[0]); c=n.nodes.new('ShaderNodeCombineColor'); c.inputs[0].default_value=1.; n.links.new(r.outputs[0],c.inputs[1]); n.links.new(c.outputs[0],e.inputs[0])
        return m
    no,pa,dk,ch,la=flat('i0',(0,0,0)),flat('i1',(1,1,0),True),flat('i2',(1,0,0)),flat('i3',(1,0,.22)),flat('i4',(1,0,1)); done=set()
    for o in list(S.objects):
        if o.type=='LIGHT' or o.name.startswith('fog'): o.hide_render=True; continue
        if o.type!='MESH' or o.data.name in done: continue
        p=o; 
        while p and not p.name.startswith('car'): p=p.parent
        nm=o.data.materials[0].name; done.add(o.data.name); o.data.materials[0]=no if not p else pa if nm.startswith('body') else la if nm.startswith('lamp') else ch if nm.startswith(('chrome','snow')) else dk
    S.world.node_tree.nodes['Background'].inputs[1].default_value=0
S.render.engine='CYCLES'; c=S.cycles; c.samples=SAMPLES; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'; c.denoising_quality='FAST'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.volume_bounces=0; c.transparent_max_bounces=4; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.sample_clamp_indirect=4
S.render.resolution_x,S.render.resolution_y=RES; S.render.threads_mode='FIXED'; S.render.threads=int(os.environ.get('TH','4')); S.render.use_persistent_data=os.environ.get('PD','1')=='1'; S.view_settings.view_transform='Standard'; c.debug_use_spatial_splits=False; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
a=[int(x) for x in sys.argv[3:]]; R_=range(a[0],min(a[1],N),a[2] if len(a)>2 else 1) if a else range(0,N,2)
def draw(out):
    os.makedirs(out,exist_ok=True)
    for k in R_:
        p=f'{out}/{k:04d}.png'
        if os.path.exists(p): continue
        t0=time.time(); f(k/24.); S.render.filepath=p+'.part.png'; bpy.ops.render.render(write_still=True); print('FRAME',k,round(time.time()-t0,1),'cpu',round(time.process_time()),flush=True); os.replace(p+'.part.png',p)
draw(OUT+'/'+SHOT)
if 'car' in D.objects: parts(); c.samples=8; c.use_denoising=False; c.use_adaptive_sampling=False; draw(OUT+'/'+SHOT+'_id')
print('SET',SHOT,N,'done',flush=True)
