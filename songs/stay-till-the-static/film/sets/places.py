def shot(sec): 
    def d(f): f.n=int(math.ceil(sec*24))+2; return f
    return d
# ---- the road through the woods, from above, and beside it
rc=lambda x:26*np.sin(np.asarray(x)*.021)+13*np.sin(np.asarray(x)*.047+1.)
def woods(x0=-160,x1=260,y=150,n=4200,lights=26000.,fog=.0,mo=2.2,md=(.75,.55,-.42),gap=2.7,kind='pine',half=6.):
    def h(X,Y): d=np.abs(Y-rc(X)); r=np.clip((d-3.0)/3.,0,1); r=r*r*(3-2*r); return r*(.8+3.2*fbm(X*.03,Y*.03,4)+.4*fbm(X*.4,Y*.4,2))+.05*np.minimum(1,d/3)*vn(X*2,Y*2)
    grid('g',x0,x1,-y,y,900,SNOW,h); forest(n,x0,x1,-y,y,h,lambda a,b_:abs(b_-rc(a))>half,kind,gap=gap)
    E,W=sedan(lights,tail=6.); moon(md,mo,.6); sky(.012,fog)
    def drive(x):
        e=.5; y0,y1=float(rc(x-e)),float(rc(x+e)); put(E,W,x,float(rc(x))-1.2,.02,math.atan2(y1-y0,2*e),0,x); return x,float(rc(x))
    # two wheel tracks already pressed into the snow
    for s in (-1.95,-.45): X=np.linspace(x0,x1,700); Y=rc(X)+s; V=np.r_[np.c_[X,Y-.13,X*0+.055],np.c_[X,Y+.13,X*0+.055]]; k=len(X); mesh('track',V,[(i,i+1,k+i+1,k+i) for i in range(k-1)],WALL)
    return drive,h
def air():
    dr,h=woods()
    @shot(4.5)
    def f(t): dr(-52+7.5*t); y=float(rc(-34.)); look((-36,y-46,54),(-34,y+5,0),40,.06)        # the camera stands still, the car crosses
    return f
def air2():
    dr,h=woods()
    @shot(1.2)
    def f(t): dr(6+7.5*t); y=float(rc(15.)); look((15,y-1,30),(15.5,y+.5,0),34,.7)
    return f
def sundown():
    """the last picture: one road over open snow, and the sun from between the two of them standing at the end of it. They drive into it, it goes down, and it is only snowing"""
    global RES; RES=(1280,720)
    rx=lambda y:(lambda y:-13*np.sin((y-28)/82*2*np.pi)*np.clip((112-y)/84,0,1)**.8)(np.asarray(y,float))
    crest=lambda y:4.2*np.exp(-((np.asarray(y,float)-116)/34)**2)-14*np.clip((np.asarray(y,float)-117)/40,0,1)**1.3
    def h(X,Y): d=np.abs(X-rx(Y)); r=np.clip((d-3.1)/2.6,0,1); r=r*r*(3-2*r); return crest(Y)+r*(.55+1.5*fbm(X*.035,Y*.035,3)*np.clip((130-Y)/60,.25,1)+.22*fbm(X*.3,Y*.3,2))+.04*np.minimum(1,d/3)*vn(X*2,Y*2)
    grid('g',-95,95,14,190,900,SNOW,h)
    for x,y,s_ in ((-27,104,1.35),(-37,110,1.7),(-49,100,1.6),(-60,108,1.9),(28,108,1.5),(40,102,1.75),(51,111,1.5),(62,101,1.9)): o_=plant('bare',x,y,float(h(x,y))-.2,s_); o_.data.materials[0]=SNOW
    E,W=sedan(9000.,tail=1.); E.scale=(1.35,)*3; moon((.8,.25,-.36),2.0,.5); sky(.008)
    m=D.materials.new('sun'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); e=n.nodes.new('ShaderNodeEmission'); o=n.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=(.60,0,0,1); n.links.new(e.outputs[0],o.inputs[0])
    a=np.linspace(0,2*np.pi,181)[:-1]; mesh('sun',np.r_[[(0,0,0)],np.c_[np.cos(a),a*0,np.sin(a)]],[(0,i+1,(i+1)%180+1) for i in range(180)],m); sun=D.objects['sun']
    for s_ in (-.75,.75):
        Y=np.linspace(16,124,700); X=rx(Y)+s_; Z=crest(Y)+.055; V=np.r_[np.c_[X-.13,Y,Z],np.c_[X+.13,Y,Z]]; k=len(Y); mesh('track',V,[(i,i+1,k+i+1,k+i) for i in range(k-1)],WALL)
    @shot(7.3)
    def f(t):
        y=57+13.6*t; e=.6; put(E,W,float(rx(y)),y,float(crest(y))+.02,math.atan2(2*e,float(rx(y+e)-rx(y-e))),math.atan2(float(crest(y+e)-crest(y-e)),2*e),y)
        u=min(1.,t/5.9); sun.location=(0,600,31.-147*(.35*u+.65*u*u)); sun.scale=(87.4,1,87.4); look((0,0,9),(0,100,12.5),35)
    return f
def run():
    """beside the road: the lights go by behind the trunks"""
    global FOG; FOG=[(140,60,9),(60,20,8)]; h=lambda X,Y:.25*fbm(np.asarray(X)*.15,np.asarray(Y)*.15,3); grid('g',-60,190,-14,70,500,SNOW,h); forest(105,-50,190,-1.5,5.5,h,lambda a,b_:True,'bare',(.9,1.7),2.); forest(260,-50,190,13,60,h,lambda a,b_:True,'bare',(.8,1.5),2.); E,W=sedan(60000.,tail=8.); moon((.35,-.8,-.5),1.5); sky(.012,.016,.35)
    @shot(6.8)
    def f(t): i=0 if t<2.2 else 1 if t<4.4 else 2; u=t-(0,2.25,4.45)[i]; c=(8,62,116)[i]; x=c-9+7*u; put(E,W,x,9,.05,.0,0,x); look((c,-7.5,1.2),(c+.8,9,2.3),30)     # standing among the trees while it goes by
    return f
def woodcar():
    """in front of the car, backing away through the trees"""
    global FOG; FOG=[(120,50,9),(30,0,8)]; dr,h=woods(-90,120,60,1500,2000.,.012,2.2,(-.5,.7,-.45),2.3,'pine',5.2)
    @shot(2.4)
    def f(t): x,y=dr(-20+8*t); X=x+9.-.7*t; look((X,float(rc(X))+3.1,1.25),(x+1,y-.6,1.35),42,.03)
    return f
def skyward():
    h=lambda X,Y:0*np.asarray(X); q=np.random.default_rng(3); 
    for k in range(9): a=k*2*math.pi/9+q.uniform(-.2,.2); r=5.5+(k%3)*1.6+q.uniform(-.3,.6); plant('bare',r*math.cos(a),r*math.sin(a),-1.,q.uniform(2.0,2.9))
    moon((.7,.4,-.35),16.); sky(.01); warm('POINT',(1.5,-1.,-.6),(0,0,9),9000,.2)
    @shot(2.4)
    def f(t): look((.3,.2,.6),(.8,.9,20),16,.05*t)
    return f
def swing_(both=False):
    global FOG; FOG=[(40,40,7),(0,0,6)]; h=lambda X,Y:.22*fbm(np.asarray(X)*.35,np.asarray(Y)*.35,3)+.10*np.exp(-((np.abs(np.asarray(X))-1.1)/.35)**2)*0-.12*np.exp(-(np.asarray(Y)/1.1)**2)*np.exp(-((np.abs(np.asarray(X))-1.05)/.45)**2)
    grid('g',-34,34,-14,60,600,SNOW,h); T=3.1; PIPE=mat('pp',.45,b=.62); st=BODY if both else PIPE
    for x in (-2.7,2.7):
        for y in (-1.5,1.5): tube((x*1.06,y,-.1),(x,0,T),.055,PIPE)
    tube((-2.8,0,T),(2.8,0,T),.06,PIPE); box('sn',(0,0,T+.09),(5.4,.12,.09),SNOW,.04); P=[]
    for x in (-1.05,1.05):
        e=D.objects.new('p',None); COL.objects.link(e); e.location=(x,0,T); P.append(e)
        for s in (-.27,.27):
            for k in range(25): z=-.1*k; tube((s,0,z),(s,0,z-.085),.017 if k%2 else .011,PIPE,e,5)
        box('seat',(0,0,-2.5),(.62,.26,.05),st,.01,e); o=box('sn',(0,0,-2.43),(.58,.24,.10),SNOW,.03,e)
    forest(60,-34,34,16,46,h,lambda a,b_:abs(a-9)>2,'bare',(1.,1.9),2.4); tube((5.2,9,0),(5.2,9,6.2),.07,PIPE); tube((5.2,9,6.2),(4.2,8.4,6.4),.05,PIPE); warm('SPOT',(4.1,8.3,6.3),(.2,-.6,0),5200,.05,ang=74,blend=.7); L=box('head',(4.1,8.3,6.38),(.5,.3,.12),mat('hd',.3,r=25.),.03); moon((-.4,-.7,-.5),.35); sky(.010,.02,.2)
    @shot(4.5 if not both else 2.3)
    def f(t):
        A=math.radians(40); w=2*math.pi/3.05; P[0].rotation_euler=(A*(math.exp(-t*.10) if not both else 1)*math.cos(w*t),0,0); P[1].rotation_euler=(math.radians(1.5)*math.sin(1.3*t) if not both else A*math.cos(w*t+.18),0,0)
        look((-4.9+.22*t,-6.5+.2*t,1.0),(.3,.1,1.62),31)
    return f
def bus():
    global FOG; FOG=[(40,30,8),(0,0,7)]; DR=lambda X,Y:.35*fbm(np.asarray(X)*.25,np.asarray(Y)*.25,4)+1.15*np.exp(-((np.asarray(Y)+1.9+.5*np.sin(np.asarray(X)*.5))/1.25)**2)*np.clip(1.15-np.abs(np.asarray(X)+1)/8.5,0,1)*(1+.5*vn(np.asarray(X)*.6,0*np.asarray(X)))+.7*np.exp(-((np.asarray(X)-6.6)/1.6)**2-(np.asarray(Y)/2.2)**2)
    grid('g',-40,40,-16,50,700,SNOW,DR); YB=mat('bus',.6,g=.8,rough=.4); box('b',(-.8,0,1.75),(9.6,2.4,2.5),YB,.16); box('h',(4.9,0,1.15),(1.9,2.0,1.25),YB,.2); box('sn',(-.8,0,3.12),(9.5,2.3,.34),SNOW,.16); box('sn',(4.9,0,1.9),(1.7,1.8,.24),SNOW,.11)
    LM=[]; 
    for k in range(9): m=mat('win',.05,r=2.4,rough=.2); LM.append(m); box('w',(-4.95+k*1.0,-1.205,2.18),(.80,.03,.72),m,.03)
    ws=mat('ws',.05,r=1.8,rough=.2); LM.append(ws); box('ws',(4.02,0,2.25),(.03,2.0,.85),ws)
    for z in (1.35,1.62): box('s',(-.8,-1.215,z),(9.4,.02,.06),DARK)
    for x in (-3.6,4.6): tube((x,-1.1,.5),(x,-1.24,.5),.5,DARK,n=24)
    a=[warm('AREA',(-4.95+k,-1.3,2.18),(-4.95+k,-5,.2),34,.8,.7,130) for k in range(9)]; forest(55,-36,36,8,40,DR,lambda a,b_:True,'pine',(1.,1.7),3.); moon((.55,.65,-.45),1.5); sky(.014,.01,.2)
    @shot(2.4)
    def f(t):
        for k in range(9):
            on=1. if t<.30+k*.09 else 0.; LM[k].node_tree.nodes['Emission'].inputs[1].default_value=2.4*on+.0; a[k].data.energy=34*on
        ws.node_tree.nodes['Emission'].inputs[1].default_value=1.8*(t<1.15); look((-7.6+.5*t,-9.6,1.5),(-.2,0,1.85),32)
    return f
def lockers():
    """the corridor of the one we went to: one door left open"""
    LK=mat('lk',.5,rough=.45); FL=mat('fl',.4,rough=.18); box('fl',(0,14,-.05),(3.2,34,.1),FL); box('c',(0,14,3.05),(3.2,34,.1),WALL); 
    for s in (-1,1):
        box('w',(s*1.7,14,1.5),(.1,34,3.1),WALL)
        for k in range(62):
            y=-2+k*.46
            if s==1 and k==15: 
                box('in',(1.60,y,1.02),(.02,.42,1.9),mat('i',.3,r=1.3)); d=box('d',(0,0,0),(.03,.42,1.95),LK,.006); d.location=(1.06,y+.24,1.03); d.rotation_euler=(0,0,1.45); warm('AREA',(1.32,y,1.2),(-1,y-.4,.6),70,.36,1.7,150); continue
            box('l',(s*1.50,y,1.02),(.40,.43,1.97),LK,.012)
            for z in (1.70,1.76,1.82): box('v',(s*1.297,y,z),(.01,.2,.022),DARK)
            box('hd',(s*1.285,y+.13,1.05),(.03,.035,.12),CHROME)
    l=D.lights.new('e','AREA'); l.energy=260; l.color=(0,0,1); l.size=2.4; o=D.objects.new('e',l); COL.objects.link(o); o.location=(0,27,1.9); o.rotation_euler=Vector((0,-1,-.12)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
    for i in (-1,0,1): box('win',(i*.75,30.8,1.9),(.6,.05,1.5),mat('wn',.5,b=2.6))
    sky(.0)
    @shot(2.6)
    def f(t): look((-.42,-.3+.35*t,1.25),(.30,9,1.15),26,-.02)
    return f
# ---- the foot of the hill
def hillset(lights=0.,dome=0.,door=None):
    hz=lambda x:9.5*(lambda u:u*u*(3-2*u))(np.clip((-np.asarray(x)-3)/34,0,1)); ry=lambda x:0*np.asarray(x)
    def h(X,Y): d=np.abs(np.asarray(Y)); r=np.clip((d-2.7)/2.2,0,1); return hz(X)+r*(.45+.9*fbm(np.asarray(X)*.08,np.asarray(Y)*.08,4)+.18*fbm(np.asarray(X)*.7,np.asarray(Y)*.7,2))+.5*r*np.exp(-((d-4.6)/1.1)**2)
    grid('g',-90,70,-40,70,900,SNOW,h); forest(330,-88,66,5.5,66,h,lambda a,b_:not(-52<a<18 and b_<(21 if a<-24 else 17)),'pine',(.7,1.35),2.8); forest(26,-88,66,-34,-9,h,lambda a,b_:b_<-19 and a<-34,'pine',(.8,1.2),3.)
    hx,hy=-37,11.; b=float(h(hx,hy)); box('house',(hx,hy,b+1.7),(8,6,4.2),WALL); RF=[(hx-4.6,hy-3.7,b+3.7),(hx+4.6,hy-3.7,b+3.7),(hx+4.6,hy+3.7,b+3.7),(hx-4.6,hy+3.7,b+3.7),(hx-4.6,hy,b+6.6),(hx+4.6,hy,b+6.6)]; mesh('roof',RF,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)],SNOW); box('ch',(hx+2.4,hy+.8,b+6.6),(.8,.8,2.2),WALL)
    wm=mat('win',.1,r=5.); box('win',(hx-1.4,hy-3.02,b+1.9),(2.1,.05,1.7),wm); box('win2',(hx+4.03,hy-.4,b+1.9),(.05,2.2,1.7),wm); box('mul',(hx+4.07,hy-.4,b+1.9),(.05,.07,1.7),DARK); box('mul',(hx-1.4,hy-3.06,b+1.9),(.07,.05,1.7),DARK); box('mul',(hx-1.4,hy-3.06,b+1.9),(2.1,.05,.07),DARK); box('dr',(hx+2,hy-3.02,b+1.2),(1.1,.05,2.2),DARK); warm('AREA',(hx-1.4,hy-3.2,b+1.9),(hx-.6,hy-10,b-1.6),1500,2.,1.6,110)
    E,W=sedan(lights,dome,door,tail=3. if lights else 0.); moon((.62,.60,-.42),1.6,.7); sky(.014); return E,W,h
def hillwide():
    E,W,h=hillset(9000.)
    @shot(2.1)
    def f(t): x=9-4.5*ez(t/1.8)*1.; put(E,W,x+0,-1.1,.03,math.pi,0,-x); look((17,-23+.5*t,3.4),(-14.5,4,5.4),30)
    return f
def hillout():
    E,W,h=hillset(5000.,.0,.01); put(E,W,0,-1.1,.03,math.pi); H=D.objects[E['hinge']]; a=warm('AREA',(-.2,.0,1.1),(-.2,3.2,-.1),420,1.,.8,95)
    @shot(2.2)
    def f(t): d=ez((t-.1)/.55); H.rotation_euler=(0,0,1.15*d); a.data.energy=420*d; look((9.2-.2*t,6.4,1.7),(-10,-1.5,3.6),27)
    return f
def hillhide():
    E,W,h=hillset(0.); put(E,W,2,-1.1,.03,math.pi)
    @shot(2.6)
    def f(t): look((10+.3*t,-34,4.2),(-13,6,8.2),25)
    return f
# ---- prints in the snow, with the lights behind them
SOLE=[(-.022,-.158),(.012,-.158),(.036,-.140),(.040,-.105),(.032,-.055),(.030,-.015),(.044,.030),(.056,.075),(.052,.115),(.030,.148),(.002,.158),(-.026,.142),(-.046,.105),(-.050,.060),(-.040,.015),(-.026,-.030),(-.032,-.070),(-.040,-.110),(-.038,-.140)]
def printfield(P,rough=1.):
    """P: x,y,angle,size. The snow is pushed down and a lip pushed up round each one"""
    yl=max(p[1] for p in P)+.5; xs=np.r_[-np.geomspace(24,.72,70),np.arange(-.7,.7,.0045),np.geomspace(.72,24,70)]; ys=np.r_[np.linspace(-4,-.05,60),np.arange(0,yl,.0045),yl+np.geomspace(.01,42,140)]
    X,Y=np.meshgrid(xs,ys,indexing='ij'); Z=rough*(.05*fbm(X*.7,Y*.7,2)+.004*fbm(X*4,Y*4,2)); S_=np.array(SOLE)
    for x,y,a,s in P:
        m=(np.abs(X-x)<.45*s)&(np.abs(Y-y)<.45*s); u=((X[m]-x)*math.cos(a)+(Y[m]-y)*math.sin(a))/s; v=(-(X[m]-x)*math.sin(a)+(Y[m]-y)*math.cos(a))/s/1.22; d=np.full(u.shape,9.); ins=np.zeros(u.shape,bool)
        for (ax,ay),(bx,by) in zip(S_,np.roll(S_,-1,0)):
            q=np.clip(((u-ax)*(bx-ax)+(v-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1); d=np.minimum(d,np.hypot(u-ax-q*(bx-ax),v-ay-q*(by-ay))); c=((ay>v)!=(by>v)); ins^=c&(u<(bx-ax)*(v-ay)/(by-ay+1e-9)+ax)
        d=np.where(ins,-d,d); Z[m]+=s*(-.050*(lambda q:q*q*(3-2*q))(np.clip(.5-d/.036,0,1))+.012*np.exp(-((d-.030)/.024)**2)+.007*np.clip(-d/.02,0,1)*np.sin(v*95)*(np.abs(v+.055)>.018))
    I=np.arange(X.size).reshape(X.shape); mesh('snow',np.c_[X.ravel(),Y.ravel(),Z.ravel()],np.c_[I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel()],SNOW,True)
trail=lambda n,x0=0.,y0=.35,st=.62,w=.13,bend=.0:[(x0+(-1)**k*w+bend*k*k,y0+k*st,-.10*(-1)**k*-1+bend*-2*k,1.) for k in range(n)]
def prints(n):
    def g():
        printfield(trail(n,bend=.006)); moon((-.55,-.55,-.24),4.2,.5); warm('SPOT',(-2.4,15,.75),(.3,.4,0),2600,.05,ang=40); warm('SPOT',(-1.1,15,.75),(.6,.4,0),2600,.05,ang=40); sky(.006)
        @shot(.55)
        def f(t): u=n/10; look((.12+.05*t,-.75-.25*u,.62+.75*u),(.05,1.15+1.5*u,0),lerp(38,30,u),.02)
        return f
    return g
def one(n):
    def g():
        printfield(trail(n,st=.60)); moon((.6,-.5,-.24),2.6,.5); sky(.006); warm('SPOT',(4.5,13,1.),(0,.6,0),1500*(n-1),.05,ang=40)
        @shot(2.2)
        def f(t): look((.55-.10*t,-.50-.1*n,.62+.26*n),(.10+.02*n,.30+.27*(n-1),0),36,-.10+.03*t)
        return f
    return g
def pair(n):
    def g():
        a=trail(n,-.34); b_=trail(n,.36,.47,.58,.10); printfield([(x,y,r,1.05) for x,y,r,s in a]+[(x,y,r,.88) for x,y,r,s in b_]); moon((-.5,-.5,-.25),3.6,.5); sky(.006); warm('SPOT',(-1.,16,.9),(0,.4,0),5200,.05,ang=44); warm('SPOT',(.4,16,.9),(0,.4,0),5200,.05,ang=44)
        @shot(.6)
        def f(t): look((.25,-1.2,1.25),(.03,2.1,0),30,.02)
        return f
    return g
# ---- the lights that stayed on
def headset(lights,fog,n=700,mo=.6,md=(.5,-.6,-.45)):
    global FOG; FOG=[(60,60,8),(0,10,7)]; h=lambda X,Y:np.clip((np.abs(np.asarray(X))-3)/2.4,0,1)*(.5+.7*fbm(np.asarray(X)*.12,np.asarray(Y)*.12,4))+.03*fbm(np.asarray(X)*1.5,np.asarray(Y)*1.5,2)
    grid('g',-50,50,-35,90,800,SNOW,h); forest(n,-46,46,-20,85,h,lambda a,b_:abs(a)>5.5 and not(a<0 and a>-13 and -17<b_<2),'pine',(.8,1.6),2.6); E,W=sedan(lights); put(E,W,0,0,.03,-math.pi/2); moon(md,mo); sky(.006,fog,.55); return E,W
def far():
    headset(3600.,.02)
    @shot(2.6)
    def f(t): look((-.6,-31+1.1*t,1.7),(1.2,0,3.1),30)
    return f
def front():
    headset(1500.,.018,mo=2.4,md=(.55,.5,-.5))
    @shot(1.9)
    def f(t): look((-3.7+.4*t,-6.9+.35*t,1.25),(.35,-.6,.95),32)
    return f
def beam():
    headset(1300.,.028)
    @shot(9.)                                                             # four shots of 27 frames, each much nearer
    def f(t): i=min(3,int((t+.01)/2.25)); d=lerp(*((26,22),(14,11),(7,4.8),(2.8,1.5))[i],(t-2.25*i)/2.25); look((.25*math.sin(t*.5),-2.3-d,.95),(0,0,.95+.05*d),34)
    return f
def tunnel():
    global FOG; FOG=[(6,90,4),(0,60,3)]; R=5.2; a=np.linspace(-.12,math.pi+.12,40); Y=np.linspace(-20,190,240); V=[(R*math.cos(q)*(1+.01*vn(q*9,y)),y,R*.92*math.sin(q)+.4) for y in Y for q in a]; k=len(a); TW=mat('tw',.55); mesh('tun',V,[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(Y)-1) for j in range(k-1)],TW); box('rd',(0,85,-.02),(12,210,.04),mat('rd',.22,rough=.3)); lm=mat('lm',.5,r=14.)
    for i in range(26):
        y=-16+i*8
        for q in (.75,math.pi-.75): box('l',(R*.95*math.cos(q),y,R*.87*math.sin(q)+.4),(.22,1.6,.12),lm,0,None,(0,-(q-math.pi/2),0))
        V=[(rr*math.cos(q),y+4+dy,rr*.92*math.sin(q)+.4) for dy in (-.18,.18) for rr in (R*.965,) for q in a]; mesh('rib',V,[(j,j+1,k+j+1,k+j) for j in range(k-1)],mat('rb',.9))
    for i in range(50): box('d',(0,-18+i*4,.012),(.13,1.8,.01),mat('da',.9))
    E,W=sedan(12000.,tail=9.,snow=False); l=D.lights.new('b','AREA'); l.energy=160; l.color=(0,0,1); l.size=4; o=D.objects.new('b',l); COL.objects.link(o); o.visible_camera=False; sky(.02,.006)
    @shot(3.3)
    def f(t): y=8+17*t; x=1.7+.25*math.sin(t*2); put(E,W,x,y,.02,math.pi/2-.05*math.cos(t*2),0,y); o.location=(0,y-7,4.4); o.rotation_euler=(.6,0,0); look((-.6+.5*math.sin(t*1.3),y-7.6-.3*t,1.7),(.9,y+3,1.5),24,.05*math.sin(t*1.5))
    return f
def sidecar():
    E,W=sedan(0.,snow=False); moon((.25,.6,-.55),3.2,3); sky(.10)
    @shot(1.2)
    def f(t): put(E,W,0,0,.03*abs(math.sin(t*7)),0,.006*math.sin(t*5),t*13); look((1.2,-9.2,1.5),(0,0,.80),50)
    return f
def gold():
    """the radio is off; the light overhead"""
    h=lambda X,Y:.30*fbm(np.asarray(X)*.16,np.asarray(Y)*.16,4)+.06*fbm(np.asarray(X)*1.2,np.asarray(Y)*1.2,3); grid('g',-30,30,-14,46,900,SNOW,h); forest(150,-34,34,13,48,h,lambda a,b_:True,'pine',(.9,1.7),2.6); E,W=sedan(0.,.0,snow=True); z=float(h(0,0)); put(E,W,1.6,1.4,z+.04,.12); gm=[m for m in D.materials if m.name.startswith('glass')]; dm=mat('dome',.05,r=1.2,rough=.2); [o.data.materials.__setitem__(0,dm) for o in COL.objects if o.name.startswith('glass')]
    a=warm('AREA',(1.3,.4,3.4),(.9,-2.3,0),900,2.0,1.7,9); moon((.45,.35,-.55),.65); sky(.008); return a,dm
def goldwide():
    a,dm=gold()
    @shot(6.5)
    def f(t): o=ez((t-2.3)/1.2); a.data.energy=900*o; dm.node_tree.nodes['Emission'].inputs[1].default_value=1.2*o; look((-3.2+.22*t,-8.6+.12*t,2.5),(.75,-.5,.62),29)
    return f
def goldstep():
    """from the snow: the light lies between us and the car, and he walks through it"""
    a,dm=gold()
    @shot(2.6)
    def f(t): look((.45+.10*t,-7.5+.10*t,1.0),(.75,0,1.12),32)
    return f
SETS=dict(air=air,air2=air2,sundown=sundown,run=run,woodcar=woodcar,skyward=skyward,swing=swing_,swings=lambda:swing_(True),bus=bus,lockers=lockers,hillwide=hillwide,hillout=hillout,hillhide=hillhide,far=far,front=front,beam=beam,tunnel=tunnel,sidecar=sidecar,goldwide=goldwide,goldstep=goldstep,**{f'prints{n}':prints(n) for n in (2,4,6,8,10)},**{f'one{n}':one(n) for n in (1,2,3)},**{f'pair{n}':pair(n) for n in (2,3,4,5)})
