"""Stay Till the Static: every shot, cut to the song. Narrator is red crayon, driver is yellow."""
from paperband.video.engine import *
from paperband.video.engine import _gx,_gy
from paperband.video.props import *
from paperband.video.song import BAR,END,b,ease,env,lerp
PLATE[2390]=dict(gamma=.55,hi=80)      # she sits in shade beside a white shirt
CHALK=(.86,.89,.92)
def specks(img,rng,n,col,t=0,sz=(1,4),wind=20):
    """falling snow that keeps its place from drawing to drawing"""
    q=np.random.default_rng(5); X=q.random(n)*W; Y=q.random(n)*H; V=q.uniform(60,170,n); S=q.integers(sz[0],sz[1]+1,n); m=np.zeros((H,W),f32)
    for x,y,v,s in zip(X,Y,V,S): cv2.circle(m,(int((x+wind*t+14*np.sin(t*1.3+x))%W),int((y+v*t)%H)),int(s),1.,-1,cv2.LINE_AA)
    return lay(img,m,col,.85)
def swap(g,a,L,t,rng,col,i=0,bias=None,prog=1.,body=None,line='orange',bg=None,night=False,tone=1.,dx=14,dy=-8,pg=None,lineK=1.):
    """the main trick: pencil, eaten by static, clumsily refilled in crayon"""
    p=page(night) if pg is None else pg
    if bg: p2=wax(p,np.ones((H,W),f32),bg,rng,.93,2,k=.9); halo=np.clip(blur(a,13)*2.2,0,1); p=p2*(1-halo[...,None])+p*halo[...,None]
    o=lay(p,pencil(g if not night else 1-g*a,rng,a if not night else None,tone=tone),CHALK if night else (.16,.155,.18))
    hm,rim=hole(L,t,i,bias); o=erase(o,p,hm,rim,rng,CHALK if night else (.2,.2,.23))
    if prog>0:
        b=a if body is None else a*body; o=wax(o,np.clip(b*hm*1.05,0,1),col,rng,prog,i)
        if body is not None: o=wax(o,np.clip(a*(1-body)*hm,0,1),'pink',rng,prog*.9,i+1,k=.8)
        o=waxline(o,contour(g*a+1-a,rng,dx=dx,dy=dy)*hm*min(1,prog*1.4)*lineK,line)
    return o
def soft(cx,cy,rx,ry): return np.exp(-(((_gx-cx)/rx)**2+((_gy-cy)/ry)**2))
# ---------- shots: f(t absolute, u 0..1, l seconds into shot, rng) ----------
@lru_cache(2)
def dialart():
    """a radio dial with stations that never existed; bright marks on dark"""
    g=np.zeros((H,W),f32); q=np.random.default_rng(2)
    rows=[('FM','88 90 92 94 96 98 100 102 104 106 108'),('MW','53 60 70 80 90 100 120 140 160'),('LW','150 175 200 225 250 275 300'),('SW','5.9 7.1 9.5 11.7 15.1 17.8 21.5')]; st=['HOLLIS','ALDER','FERN ST','MILL POND','UNION','ST. BREN','TAMARACK','THE LAKE','WREN','LOW ROAD','HOME']
    for k,(n,v) in enumerate(rows):
        y=170+k*225; v=v.split(); cv2.line(g,(150,y),(1840,y),.9,4,cv2.LINE_AA); g=np.maximum(g,text(n,70,y+4,64,'Gaegu-Bold',q,jit=0,bold=2))
        for i in range(86): x=int(170+i*19.6); cv2.line(g,(x,y),(x,y+(30 if i%5==0 else 16)),.85,3,cv2.LINE_AA)
        for i,a in enumerate(v): g=np.maximum(g,text(a,230+i*1560/(len(v)-1),y-42,62,'Gaegu-Bold',q,jit=1,bold=1))
        for i in range(5): g=np.maximum(g,.8*text(st[(k*3+i*2)%11],300+i*330+q.uniform(-40,40),y+76,54,'Gaegu-Bold',q,jit=1.5,bold=1))
    return g
def dial(u=0.,z=1.):
    a=np.float32([[0,0],[W,0],[W,H],[0,H]]); b=np.float32([[-140,130],[W+260,-170],[W+200,H+260],[-90,H-90]]); b=(b-[W/2,H/2])*z+[W/2+60*(1-2*u),H/2]
    return np.clip(cv2.warpPerspective(dialart(),cv2.getPerspectiveTransform(a,np.float32(b)),(W,H)),0,1)
def s_dial(t,u,l,r):
    o=lay(page(True),pencil(1-dial(u),r,tone=1.05),CHALK); L=.8-.7*ease(l/2.2); hm,rim=hole(L,t*2,1); o=erase(o,page(True),hm,rim,r,CHALK)
    x=lerp(520,1240,ease(u))+26*np.sin(t*5); return waxline(o,stroke([(x,60),(x-16,540),(x-6,1040)],11,r,amp=3),'orange')
def small(k):
    q=np.random.default_rng(k+5); g=canvas(); w=int(q.integers(2,5)); X=lambda x,y:(W/2+x,H/2+y); a=130+w*95; h=(-150,-190,-120)[k%3]
    poly(g,[X(-a,230),X(-a,h),X(a,h),X(a,230)],.95,.05,9)
    if k%2: poly(g,[X(-a-30,h),X(0,h-170),X(a+30,h)],.6,.05,9)
    else: poly(g,[X(-80,h),X(-80,h-130),X(0,h-220),X(80,h-130),X(80,h)],.85,.05,9); cv2.circle(g,(W//2,int(H/2+h-95)),32,.2,8,cv2.LINE_AA)
    for i in range(w):
        for sd in (-1,1):
            for y in ((h+45,40) if h<-130 else (h+60,)): x=sd*(130+i*95); poly(g,[X(x-30,y),X(x+30,y),X(x+30,y+85),X(x-30,y+85)],.35,.05,6)
    poly(g,[X(-48,95),X(48,95),X(48,230),X(-48,230)],.3,.05,8); poly(g,[X(-a-90,230),X(a+90,230)],None,.2,8); return g
def quiet():
    """no lettering anywhere, not even on a school"""
    global text; text=lambda *a,**k:np.zeros((H,W),f32)
def s_title(t,u,l,r):
    p=page(True); R=env('Radio',t); s=r.random((H//4,W//4),dtype=f32); s=(s<.05+.22*R).astype(f32)*r.random((H//4,W//4),dtype=f32); s=cv2.resize(s,(W,H),interpolation=cv2.INTER_NEAREST)
    m=text('stay till',W/2-150,400,300,rng=r,jit=4,bold=3)+text('the static',W/2+90,680,300,rng=r,jit=4,bold=3); m=np.clip(m,0,1)
    hm,_=hole(lerp(1,0,ease(l/1.3))+lerp(0,1,ease((u-.78)/.22)),t,2); o=lay(p,cv2.GaussianBlur(s,(0,0),.7)*(1-blur(m,10)),CHALK); return waxline(o,m*(1-hm),'white')
def s_knob(t,u,l,r):
    g,a=plate(41338,.5+l*.45,1.05); g=smudge(g,0,500,290,680); return lay(page(),pencil(g,r,tone=1.05))
def s_drive(t,u,l,r):
    g,a=plate(4521,l,1.08,cy=.5); w=sstep(.18,.42,blur(g,3)); rd=road(t*11,.5*np.sin(t*.5),hor=430,rng=r,snow=.7); x=g*.75*(1-w)+rd*w; return lay(page(),pencil(x,r))
def s_bend(t,u,l,r):
    g,_=plate(3317,l+.4,1.02+.10*u,cx=.5+.05*u); o=lay(page(),pencil(g,r,gamma=1.5)); return specks(o,r,260,(.97,.96,.94),t,(3,7))
def mirror(t,l,r,o,L=0.):
    a=np.linspace(0,2*np.pi,90); sq=lambda v,p:np.sign(v)*np.abs(v)**p; P=np.c_[960+640*sq(np.cos(a),.42),400+215*sq(np.sin(a),.5)]; m=poly(np.zeros((H,W),f32),P,1,1,1); F=poly(np.zeros((H,W),f32),(P-[960,400])*[1.055,1.13]+[960,400],1,1,1)
    g,_=plate(47560,2.3+l*.6,1.75,cx=.55,cy=.555,gamma=1.15); e=lay(page(),pencil(g,r)); 
    if L>0: hm,rim=hole(L,t,1); e=erase(e,page(),hm,rim,r); e=waxline(wax(e,hm,'sky',r,.85,1),contour(g,r,dx=10)*hm,'red')
    k=canvas(); poly(k,[(925,0),(995,0),(985,200),(935,200)],.15,.05,4); o=lay(o,pencil(k,r)); o=o*(1-F[...,None])+page()*F[...,None]; o=lay(o,F*(1-m)*(.8+.2*crop('hatch0',r))); return o*(1-m[...,None])+e*m[...,None]
def s_eyes(t,u,l,r): return mirror(t,l,r,lay(page(),pencil(road(t*11,.5*np.sin(t*.5),hor=690,rng=r,snow=.7),r)))
NAMES=['ALDER HILL ELEM.','ST. BRENDAN\'S','TAMARACK COUNTY DAY','UNION VALLEY','MILL POND MIDDLE','OUR LADY OF THE LAKE','FERN STREET SCHOOL','LITTLE WREN PRE-K']
def strip(o,s,x,y,rot,r,seed,w=1120,h=128,sub='CLOSED'):
    q=np.random.default_rng(seed); n=36; xs=np.linspace(-w/2,w/2,n); top=-h/2+np.cumsum(q.normal(0,2.4,n))*.6; bot=h/2+np.cumsum(q.normal(0,2.4,n))*.6; P=np.r_[np.c_[xs,top],np.c_[xs[::-1],bot]]; c,sn=np.cos(rot),np.sin(rot); P=P@np.array([[c,sn],[-sn,c]])+[x,y]
    m=poly(np.zeros((H,W),f32),P,1,1,1); sh=np.roll(blur(m,7),(9,7),(0,1)); o=o*(1-.35*sh[...,None]*(1-m[...,None])); pg=page(tint=(.985,.975,.94)); o=o*(1-m[...,None])+pg*m[...,None]
    o=lay(o,edge(m)*.55); d=-np.degrees(rot); tx=text(s,x-(w*.13 if sub else 0),y,min(int(h*.62),int(1.15*w*(.68 if sub else .85)/max(6,len(s))/.62)),'NothingYouCouldDo' if seed%3 else 'Gaegu-Bold',r,jit=1.5,rot=d,bold=1); o=lay(o,wobble(tx,r,1.5)*(.6+.5*fix('paper')))
    if sub: o=waxline(o,wobble(text(sub,x+w*.37,y+sn*w*.37,66,'Gaegu-Bold',r,jit=2,rot=d,bold=2),r,2),'red')
    return o
def s_names(t,u,l,r):
    g,_=plate(3323,l,1.1); o=lay(page(),pencil(g,r,tone=.6),k=.5)
    for k,s in enumerate(NAMES):
        b=l-k*BAR/2+.02
        if b<0: break
        q=np.random.default_rng(k+40); d=1-np.exp(-b*16); o=strip(o,s,W/2+q.uniform(-170,170)+(1-d)*900*(1 if k%2 else -1),130+k*118+(1-d)*60,q.normal(0,.045),r,k+1)
    return o
def s_up(t,u,l,r):
    g,_=plate(43374,1.5+l*1.2,1.08,gamma=.5,hi=94); g=smudge(g,470,140,920,250); o=lay(page(),pencil(g,r)); c=(1255,300)
    for k in range(11):
        a=-2.9+k*.36; q=ease(l*1.4-k*.07); R=170+20*np.sin(t*20+k); 
        if q>0: o=waxline(o,stroke([(c[0]+np.cos(a)*R,c[1]+np.sin(a)*R),(c[0]+np.cos(a)*(R+q*(170+90*(k%2))),c[1]+np.sin(a)*(R+q*(170+90*(k%2))))],13,r,amp=3),('orange','yellow','red')[k%3])
    return o
def s_ours(t,u,l,r):
    z=1+.05*u; o=lay(page(),pencil(plate(3323,l+8,1.3)[0],r,tone=.5),k=.35); o=strip(o,'HOLLIS HIGH',W/2,H/2,-.035,r,3,w=1500,h=300,sub=None)
    a=np.linspace(-2,-2+7.4,70); o=waxline(o,stroke(np.c_[W/2-20+690*np.cos(a)*(1+.012*a),H/2+215*np.sin(a)*(1+.02*a)],20,np.random.default_rng(3),prog=ease(l/.9),amp=9),'orange'); return o
def s_slow(t,u,l,r):
    d=400+11*(l-l*l/10); rd=road(d,.4,rng=r,snow=.7*(1-u)+.1); p=page(); o=lay(p,pencil(rd,r)); hm,rim=hole(.62*ease(u)**1.3,t,0,bias=.0); o=erase(o,p,hm,rim,r)
    x=np.linspace(0,W,160); A=150*(1-ease(u*1.15)); y=235+A*np.sin(x*.021+t*9)*np.sin(x*.0043+t)+r.normal(0,3,160); return waxline(o,stroke(np.c_[x,y],13),'orange')
def s_girl1(t,u,l,r):
    g,a=plate(45110,1.7+l*1.0,1.0+.05*u); return swap(g,a,.02+.44*ease(u)+.05*env('Drums',t),t,r,'yellow',0,.2*soft(800,480,400,380),prog=ease(l/1.6)*.96,body=sstep(800,860,_gy))
def s_girl2(t,u,l,r):
    g,a=plate(2390,10.0+l*.88,1.12,cx=.44); return swap(g,a,.26+.45*ease(u),t,r,'yellow',1,.25*soft(840,420,220,260),prog=.96,body=sstep(690,760,_gy),line='blue',dx=-26,dy=10)
def sixhand(o,r,cx,cy,s,col='orange',prog=1.,fill=None,fy=1):
    P=[(-150,330),(-175,150),(-300,20),(-345,-60),(-300,-95),(-215,-20),(-165,10),(-215,-230),(-190,-285),(-140,-260),(-105,-40),(-110,-330),(-75,-385),(-35,-330),(-35,-50),(0,-360),(40,-410),(75,-350),(45,-45),(105,-300),(150,-340),(175,-285),(110,-20),(200,-215),(245,-240),(260,-190),(165,25),(275,-90),(318,-95),(318,-50),(190,120),(165,330)]
    q=curve(np.array(P)*[s,s*fy]+[cx,cy],14)
    if fill: o=wax(o,poly(np.zeros((H,W),f32),q,1,1,1),fill,r,prog,1)
    return waxline(o,stroke(q,15*s**.5,np.random.default_rng(8),prog,amp=5),col)
def s_hand(t,u,l,r):
    g=canvas(); poly(g,fivehand(W/2+6*np.sin(t*2),H/2+90+4*np.sin(t*3),1.25),.22,.05,4); g=np.clip(g+.30*soft(W/2-60,H/2+130,230,260)*(g<.5),0,1); p=page(); o=lay(p,pencil(g,r)); hm,rim=hole(ease(u*1.5),t,3); o=erase(o,p,hm,rim,r); return sixhand(o,r,W/2,H/2+90,1.25,'orange',ease((l-1.0)/2.2),'pink' if l>2.2 else None)
def face(o,r,cx,cy,s,prog=1.,col='orange',hum=0.,t=0):
    a=np.linspace(-1.9,-1.9+6.9,60); o=waxline(o,stroke(np.c_[cx+190*s*np.cos(a),cy+235*s*np.sin(a)],17,np.random.default_rng(2),prog,7),col)
    if prog>.6:
        for x,y,k in ((-70,-30,30),(75,-52,42)): b=np.linspace(0,7,24); o=waxline(o,stroke(np.c_[cx+s*(x+k*np.cos(b)*.8),cy+s*(y+k*np.sin(b))],13,r,amp=2),'blue')
        o=waxline(o,stroke(curve([(cx-60*s,cy+95*s),(cx,cy+(110+30*hum)*s),(cx+70*s,cy+85*s)]),15,r,amp=3),'red')
    if hum>0:
        x=np.linspace(0,1,70); 
        for k in range(3): o=waxline(o,stroke(np.c_[cx+s*(250+x*560),cy+s*(20+70*(k-1)*(x+.4)+46*x*np.sin(x*17-t*8+k))],11,r,ease(hum*1.6-k*.25),2),('orange','yellow','pink')[k])
    return o
def head(a):
    """middle of the head, read off the matte"""
    y=int(np.argmax((a>.5).sum(1)>40)); x=np.nonzero(a[y+60:y+200].mean(0)>.5)[0]; return float(x.mean()),y+175.
def s_hum1(t,u,l,r):
    g,a=plate(134,2.5+l*.55,.0+1.0,cx=.56); hx,hy=head(a); b=.9*soft(hx,hy,200,230); o=swap(g,a,.10+.05*u+.02,t,r,'red',2,b,prog=.96,body=sstep(hy+170,hy+260,_gy)); return face(o,r,hx,hy,.95,ease(l/1.1),hum=.15+env('Guide',t,5)*1.1,t=t)
def school(z=1.,oy=0):
    g=canvas(); q=lambda x,y:(W/2+x*z,H*.60+oy+y*z)
    poly(g,[q(-820,250),q(-820,-110),q(-210,-110),q(-210,-190),q(210,-190),q(210,-110),q(820,-110),q(820,250)],.95,.05,5); poly(g,[q(-230,-190),q(0,-330),q(230,-190)],.8,.05,5)
    for sd in (-1,1):
        for i in range(4):
            for j in range(2): x=sd*(290+i*130); y=-60+j*140; poly(g,[q(x-40,y),q(x+40,y),q(x+40,y+95),q(x-40,y+95)],.45,.1,3); poly(g,[q(x,y),q(x,y+95)],None,.95,4); poly(g,[q(x-40,y+45),q(x+40,y+45)],None,.95,4)
    for x in (-60,60): poly(g,[q(x-55,90),q(x+55,90),q(x+55,250),q(x-55,250)],.35,.05,4)
    poly(g,[q(-1200,250),q(1200,250)],None,.3,4); poly(g,[q(0,-330),q(0,-470)],None,.1,5); poly(g,[q(0,-470),q(110,-440),q(0,-405)],.6,.1,3)
    for x,h,s in ((-960,520,2),(930,600,4)): put_tree(g,*q(x,255),h*z,s)
    return g
def s_newname(t,u,l,r):
    z=1+.10*u; g=school(z); y=H*.60-150*z; o=lay(page(),pencil(g,r)); m=np.zeros((H,W),f32); poly(m,[(W/2-560,y-70),(W/2+560,y-70),(W/2+560,y+70),(W/2-560,y+70)],1,1,2); o=o*(1-m[...,None])+page(tint=(.98,.97,.94))*m[...,None]; o=lay(o,edge(m,2.2))
    o=lay(o,text('NORTHGATE ACADEMY',W/2,y,96,'Gaegu-Bold',r,jit=1)); q=l-1.9*BAR
    if q>0: 
        o=waxline(o,stroke([(W/2-520,y+20),(W/2+520,y-18)],20,np.random.default_rng(4),ease(q/.3),8),'red'); T=text('HOLLIS!',W/2+30,y-185,250,'Gaegu-Bold',r,jit=5,rot=5,bold=5); o=waxline(o,T*(_gx<W/2-450+ease((q-.25)/.8)*1050),'orange')
    return specks(o,r,140,(.35,.35,.4),t,(1,3))
def s_behind(t,u,l,r):
    g,a=plate(939,l+3,1.05); o=lay(page(),pencil(1-a*(.86-.2*g),r)); _,b=plate(939,l+3-BAR/2,1.05); hold=np.random.default_rng(int(t*6))
    o=waxline(o,contour(1-b,hold,4,amp=8,dx=-90,dy=-6),'orange'); return waxline(o,contour(1-plate(939,l+3-BAR,1.05)[1],hold,4,amp=9,dx=-180,dy=-14),'yellow',.7)
def s_trees(t,u,l,r):
    """out of the side window: trees and wires going past"""
    g=canvas(); d=t*760; poly(g,[(-10,800),(W+10,780),(W+10,H+10),(-10,H+10)],.97,.35,3)
    for layer,(sp,y,h,c) in enumerate(((.28,770,300,.62),(.55,810,520,.4),(1.,880,860,.12))):
        gap=(210,330,620)[layer]; k0=int(d*sp//gap)
        for k in range(k0-1,k0+int(W/gap)+3): q=np.random.default_rng(k*7+layer); put_tree(g,k*gap-d*sp+q.uniform(0,gap*.6),y+q.uniform(-15,15),h*q.uniform(.75,1.15),int(q.integers(9)),c)
    x0=-(d*.8%1100)
    for k in range(4): 
        x=x0+k*1100; cv2.line(g,(int(x),0),(int(x),900),.1,16,cv2.LINE_AA)
        for y in (90,150): s=np.linspace(0,1,20); cv2.polylines(g,[np.int32(np.c_[x+s*1100,y+130*4*s*(1-s)])],False,.3,3,cv2.LINE_AA)
    o=lay(page(),pencil(g,r)); return specks(o,r,240,(.4,.4,.45),t,(1,4),700)
def hill(r,cam,door=0.,hx=33):
    g=canvas(); X=np.linspace(-40,60,60); hy=lambda x:np.clip((x-4)*.33,0,9.5)
    for z in (-3.2,3.4): q,_=cam(np.c_[X,hy(X),np.full(60,z)]); cv2.polylines(g,[np.int32(q)],False,.15,4,cv2.LINE_AA)
    for i in range(26,-1,-1):
        q=np.random.default_rng(i+70); x=q.uniform(-26,44); z=q.uniform(6,24); (p,),(d,)=cam([(x,hy(x),z)]); 
        if d>1: put_tree(g,*p,q.uniform(5,8)*cam.f/d,i%9,.35)
    b=hy(hx); F=lambda P,f,w=4:poly(g,cam(P)[0],f,.06,w); F([(hx-4,b,9),(hx+4,b,9),(hx+4,b+4,9),(hx-4,b+4,9)],.93); F([(hx-4.7,b+4,8.8),(hx+4.7,b+4,8.8),(hx,b+7,8.8)],.55); F([(hx+1.2,b,8.9),(hx+2.6,b,8.9),(hx+2.6,b+2.6,8.9),(hx+1.2,b+2.6,8.9)],.4)
    w=cam([(hx-2.8,b+1.3,8.8),(hx-.6,b+1.3,8.8),(hx-.6,b+3,8.8),(hx-2.8,b+3,8.8)])[0]; poly(g,w,1.,.05,4); L=car(g,cam,(0,0,0),0,door); return g,w,L
def s_foot(t,u,l,r):
    cam=Cam((-2.5+1.2*u,1.9,-8.5+.5*u),(1.2+.6*u,1.3,0),1500); g,w,L=hill(r,cam,1.0*ease(l/.8)); (p,),(d,)=cam([(1.2-.6*ease((l-1)/2),0,-2.2-1.2*ease((l-1)/2))])
    if l>.9: fig(g,*p,1.75*cam.f/d,l*6); 
    o=lay(page(),pencil(g,r))
    if l>.9: m=np.zeros((H,W),f32); fig(m,*p,1.75*cam.f/d,l*6,1.); o=wax(o,m*(_gy>p[1]-.84*1.75*cam.f/d)*(_gy<p[1]-.4*1.75*cam.f/d),'red',r,1,1,edge=4)
    return specks(o,r,160,(.4,.4,.45),t,(1,3))
def s_dad(t,u,l,r):
    cam=Cam((-1+2.5*u,3.0,-15),(9.5+1.5*u,4.6,3),1250); g,w,L=hill(r,cam,0,17); o=lay(page(),pencil(g,r)); m=poly(np.zeros((H,W),f32),w,1,1,1); o=wax(o,m,'yellow',r,1,1,edge=3); o=wax(o,np.clip(blur(m,40)*1.6,0,.8),'yellow',r,.45,2)
    c=w.mean(0); s=(w[1,0]-w[0,0]); d=np.zeros((H,W),f32); x=c[0]+s*.35*np.sin(l*.9); cv2.circle(d,(int(x),int(c[1])),max(2,int(s*.12)),1.,-1,cv2.LINE_AA); poly(d,[(x-s*.2,w[0,1]),(x-s*.17,c[1]+s*.13),(x+s*.17,c[1]+s*.13),(x+s*.2,w[0,1])],1,1,1); return specks(lay(o,d),r,160,(.4,.4,.45),t,(1,3))
def s_steps(t,u,l,r):
    k=min(9,int(u*10)); q=np.random.default_rng(k+3); i,z,cx=((4855,2.1,.5),(134,1.0,.55),(4893,1.05,.5))[k%3]; g,a=plate(i,l*1.1+k*.3,z+k*.02,cx=cx,cy=.74 if i==4855 else .5); tint=np.array((.955,.945,.915))-q.uniform(0,.05,3)
    o=lay(page(tint=tint),pencil(g,r,a)); o=wax(o,a*(sstep(520,600,_gy) if i==134 else (_gy<330)*(i==4893)),'red',r,.95,1) if i!=4855 else o
    x=(1560,360)[k%2]; return waxline(o,text(str(k+1),x,480+q.integers(-60,60),760,'Gaegu-Bold',r,jit=0,rot=q.uniform(-9,9),bold=9),('orange','blue','red','green','pink')[k%5])
def beams(o,r,pts,R,k=1.,prog=1.):
    for i,(x,y) in enumerate(pts):
        m=np.clip(1.25-np.hypot(_gx-x,_gy-y)/max(R,1),0,1); o=wax(o,np.clip(m*2.2,0,1)*k,'yellow',r,.35+.6*prog,i,edge=16)
        c=(np.hypot(_gx-x,_gy-y)<R*.42).astype(f32); o=waxline(o,wobble(c,r,6),(1.,.97,.80))
    return o
def s_lights(t,u,l,r):
    g=road(300,.3,hor=540); o=lay(page(True),pencil(1-(1-g)*.8,r,tone=.8),CHALK,.5); o=specks(o,r,240,CHALK,t,(1,4)); R=lerp(26,64,ease(u))*(1+.05*np.sin(t*21)); d=lerp(60,150,ease(u)); return beams(o,r,[(1010-d,560),(1010+d,556)],R,1,.6)
def s_jeep(t,u,l,r):
    q=np.array([(-17,0),(-8,-.0),(0,0)]); cam=Cam((8.5,1.15,-2.0+1.2*u),(0,.9,0),1500); g=canvas(); L=car(g,cam,(0,0,0),lerp(1.25,.12,ease(u*1.1)),lw=4)
    o=lay(page(True),pencil(g*.0+1-np.where(g<.999,g,0)*.75,r,tone=1.0),CHALK,.95); o=specks(o,r,220,CHALK,t,(1,4)); f=.22+.78*ease((u-.15)/.6); return beams(o,r,L,30+130*f+25*env('Mallet',t),f,f) if f>0 else o
def s_flood(t,u,l,r):
    cam=Cam((7.5-2.6*ease(u),1.0,.0),(0,.75,0),1500); g=canvas(); L=car(g,cam,(0,0,0),0,lw=4); o=lay(page(True),pencil(1-np.where(g<.999,g,0)*.75,r),CHALK,.95); return beams(o,r,L,130+900*ease(u)**2.2,1,.5+.5*u)
def shot(i,t0,z,cx,cy,col,bg,line='orange',y0=0,L=(.12,.4),k=0,sp=1.,night=False,split=None,flip=False):
    """a compact chorus shot"""
    def f(t,u,l,r):
        g,a=plate(i,t0+l*sp,z*(1+.05*u),cx,cy,flip); b=None if not y0 else sstep(y0-50,y0+50,_gy); LL=lerp(*L,ease(u))+.06*env('Drums',t)
        if split: 
            m=(_gx<split).astype(f32); o=swap(g,a,LL,t,r,col[0],k,body=m if b is None else m*b,bg=bg,line=line,night=night,prog=.96); hm,_=hole(LL,t,k); return wax(o,a*(1-m)*hm*(1 if b is None else b),col[1],r,.96,k+1)
        return swap(g,a,LL,t,r,col,k,body=b,bg=bg,line=line,night=night,prog=.96)
    return f
def s_hum2(t,u,l,r):
    o=shot(45110,4.75,1.0,.5,.5,'yellow',None,'orange',830,(.2,.5),0,.5)(t,u,l,r); x=np.linspace(0,1,70); h=.15+1.1*env('Guide',t,5)
    for k in range(3): o=waxline(o,stroke(np.c_[1110+x*700,850-230*x+60*(k-1)*(x+.4)+46*x*np.sin(x*17-t*8+k)],12,r,ease(h*1.6-k*.25),2),('orange','red','pink')[k])
    return o
def s_socks(t,u,l,r):
    g,_=plate(2729,l,1.02); o=lay(page(),pencil(g,r)); m=np.zeros((H,W),f32); poly(m,[(690,130),(960,110),(985,420),(930,560),(700,560)],1,1,1); m*=sstep(.30,.42,blur(g,4)); s=(np.modf(_gy/52)[0]<.5); o=wax(o,m*s,'red',r,.98,1,edge=4); return wax(o,m*(1-s),'yellow',r,.98,2,edge=4)
def s_mirror(t,u,l,r):
    o=wax(page(),np.ones((H,W),f32),'violet',r,.94,2); return mirror(t,l+2,r,o,lerp(.08,.42,u))
def tunnel(t):
    g=canvas(.16); cx,hy,f=W/2+120*np.sin(t*1.3),430,900; P=lambda X,Y,Z:(cx+X*f/Z,hy+(1.4-Y)*f/Z); poly(g,[P(-5,0,2),P(5,0,2),P(5,0,90),P(-5,0,90)],.78,.05,5); d=t*26
    for k in range(16,-1,-1):
        Z=(k+1)*5-d%5; 
        if Z<1.5: continue
        a=np.linspace(0,np.pi,30); q=[P(5*np.cos(x),6*np.sin(x)**.8,Z) for x in a]; cv2.polylines(g,[np.int32(q)],False,.62 if (k+int(d//5))%2 else .42,max(3,int(110/Z)),cv2.LINE_AA)
        if (k+int(d//5))%2: x,y=P(0,5.3,Z); cv2.ellipse(g,(int(x),int(y)),(max(3,int(330/Z)),max(2,int(90/Z))),0,0,360,1.,-1,cv2.LINE_AA)
        x=[P(-.1,0,Z),P(.1,0,Z),P(.1,0,Z+2),P(-.1,0,Z+2)]; poly(g,x,1.,.3,1)
    return g
def s_tunnel(t,u,l,r):
    g=tunnel(t); col=('red','orange','violet','blue')[int(l/(BAR/2))%4]; o=wax(page(),sstep(.25,.55,g),col,r,.97,int(t*6),edge=4,boil=np.random.default_rng(int(t*12))); o=lay(o,pencil(g,r,tone=1.1)); c=canvas(); cam=Cam((-7.5,2.4,0),(3,.9,0),1300); car(c,cam,(.3*np.sin(t*3),.05*abs(np.sin(t*9)),.8*np.sin(t*2)),0,lw=4); m=(c<.999).astype(f32); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))); h=np.clip(blur(m,6)*2.5,0,1)[...,None]; o=o*(1-h)+page()*h; o=lay(o,pencil(c,r)); return wax(o,m*(_gy>H*.45),'yellow',r,.8,3,edge=3,k=.8)
def s_dialcar(t,u,l,r):
    g=dial(u,1.12); o=wax(page(),1-g,'blue',r,.96,1,edge=3); o=lay(o,pencil(g,r,tone=.8)); c=canvas(); cam=Cam((0,1.6,-13),(0,1.2,0),1500); car(c,cam,(lerp(-7,7,u),-1.6+.12*abs(np.sin(t*16)),0),0,lw=4); m=cv2.morphologyEx((c<.999).astype(f32),cv2.MORPH_CLOSE,np.ones((9,9))); h=np.clip(blur(m,6)*2.5,0,1)[...,None]; o=o*(1-h)+page()*h; return wax(lay(o,pencil(c,r)),m,'yellow',r,.75,3,edge=3,k=.8)
def s_grab(t,u,l,r):
    q=ease(u*1.3); g=school(.62,oy=150-420*q); g=cv2.warpAffine(g,cv2.getRotationMatrix2D((W/2,H/2),16*np.sin(u*5)*q,1),(W,H),borderValue=1.); o=wax(page(),np.ones((H,W),f32),'green',r,.9,2); m=np.clip(blur(cv2.morphologyEx((g<.99).astype(f32),cv2.MORPH_CLOSE,np.ones((31,31))),7)*2,0,1)[...,None]; o=o*(1-m)+page()*m; o=lay(o,pencil(g,r)); 
    return sixhand(o,r,W/2+30,lerp(-120,250,ease(u*4))-420*q,1.05,'red',1,'pink',fy=-1)
def s_wild(ids,cols):
    def f(t,u,l,r):
        k=min(len(ids)-1,int(u*len(ids))); i=ids[k]; g,a=plate(i,l*1.4+k,1.08); return swap(g,a,.35+.2*env('Drums',t),t*3,r,cols[k%len(cols)],k,bg=cols[(k+2)%len(cols)],line=cols[(k+1)%len(cols)],prog=.97,dx=(-1)**k*30)
    return f
def s_whirl(t,u,l,r):
    k=int(l*3.5); q=np.random.default_rng(k); i=(45110,134,939,4624,2390,4636,4829,924)[k%8]; g,a=plate(i,(10.5 if i==2390 else k*.4)+l,1+q.random()*.3); c=list(C)[k%8]; o=wax(page(),np.ones((H,W),f32),c,r,.94,k,boil=q); h=np.clip(blur(a,12)*2.2,0,1)[...,None]; o=o*(1-h)+page()*h; o=lay(o,pencil(g,r,a)); hm,rim=hole(ease(u)**1.6,t,2); return erase(o,page(),hm,rim,r)
GOLD=[(850,640),(1140,640),(1270,930),(760,930)]
def gold(o,r,k=1.): m=poly(np.zeros((H,W),f32),GOLD,1,1,1); o=wax(o,np.clip(blur(m,60)*.9,0,1),'yellow',r,.20*k,2,edge=20,k=.6); return wax(o,m,'yellow',r,k,1,edge=7)
def s_square(t,u,l,r):
    o=page(True); q=ease((l-BAR*1.9)/1.5); cam=Cam((.4,2.5,-8),(.35,.25,0),1650); g=canvas(); car(g,cam,(0,0,1.0),0,1.15*ease((l-BAR*1.5)/1.2),lw=3); g=np.where(g<.999,g,0)
    o=lay(o,pencil(1-g*.55,r,tone=.8),CHALK,.62*ease(l/2)); dw=1.15*ease((l-BAR*1.5)/1.2); o=wax(o,doorway(cam,(0,0,1.0),0,dw),'yellow',r,q,3,edge=3) if q>0 else o; o=gold(o,r,q) if q>0 else o; return specks(o,r,230,CHALK,t,(1,4),6)
def count(n,i,ct,z,cx,cy=.5):
    def f(t,u,l,r):
        r=np.random.default_rng(n*7+int(l*3)); g,a=plate(i,ct,z,cx,cy); o=page(True); o=lay(o,pencil(1-g*a*.95,r,tone=.95),CHALK,.95); o=wax(o,a*(sstep(520,620,_gy) if i==134 else 0),'red',r,.9,1) if i==134 else o
        o=specks(o,r,200,CHALK,t,(1,4),6); return waxline(o,text(('one','two','three')[n-1],(430,1480,1500)[n-1],(330,330,330)[n-1],300,rng=np.random.default_rng(n),jit=5,bold=4)*(_gx<(100+l*2600 if n==1 else 1100+l*2600)),'white')
    return f
def s_three(t,u,l,r):
    r=np.random.default_rng(21+int(l*3)); g=road(300,.25,hor=560); o=lay(page(True),pencil(1-(1-g)*.8,r,tone=.8),CHALK,.55); m=np.zeros((H,W),f32); fig(m,800,900,430,1.3,1.); o=lay(o,m,CHALK,.9); o=wax(o,m*(_gy>540)*(_gy<730),'red',r,1,1,edge=4)
    o=beams(o,r,[(1010,575),(1062,574)],30,1,.6); o=specks(o,r,200,CHALK,t,(1,4),6); return waxline(o,text('three',1500,330,300,rng=np.random.default_rng(3),jit=5,bold=4)*(_gx<1100+l*2600),'white')
def s_window(t,u,l,r):
    g,a=plate(2390,11.3+l*.9,1.15,cx=.46); o=lay(page(True),pencil(1-g*a,r),CHALK); o=wax(o,a*sstep(700,770,_gy),'yellow',r,.95,0); y=lerp(-30,H*.86,ease((l-.25)/2.0)); m=sstep(y-3,y+3,_gy); fog=o*.45+np.array((.40,.44,.50),f32)*.55; fog=lay(fog,crop('hatch2',np.random.default_rng(3))<.16,(.75,.78,.82),.35); o=o*(1-m[...,None])+fog*m[...,None]
    o=waxline(o,stroke([(0,y),(W,y+4)],9,r,amp=2),'white'); return specks(o,r,200,CHALK,t,(1,4),6)
def s_four(t,u,l,r):
    g,a=plate(4855,l*1.9,1.12,cx=lerp(.42,.52,u),cy=.56); o=lay(page(True),pencil(1-g*a,r),CHALK); o=wax(o,a*sstep(255,290,_gy)*(1-sstep(440,480,_gy)),'red',r,.95,1); o=specks(o,r,240,CHALK,t,(1,4),6)
    P=[(520,190),(400,560),(760,540)]; o=waxline(o,stroke(np.vstack([np.linspace(P[0],P[1],20),np.linspace(P[1],P[2],20)]),24,np.random.default_rng(5),ease(l/1.2)*.8),'white')
    R=1500*ease((u-.45)/.55)**2; return beams(o,r,[(1960,520)],60+R,1,1)
def s_end(t,u,l,r):
    """the static takes every pencil line; only the crayon is left, and it is the two of them"""
    z=lerp(1.35,1.02,ease((u-.27)/.73)); T=np.random.default_rng(int(t*(12 if l<5 else 6))); g,a=plate(4829,1.5+min(l,9)*.8,z,cx=.37,cy=.5); L=lerp(.42,1.02,ease(l/4.6)); p=page()
    o=lay(p,pencil(np.where(a>.5,g*.5,.55+.45*g),T,tone=.9)); hm,rim=hole(L,t,1); o=erase(o,p,hm,rim,r); s=max(0,l-1); v=ease((l+1)/4)
    sun=np.hypot(_gx-960,_gy-540-60*z)<270*z; o=wax(o,sun*hm,'orange',T,.80*v,2); h=np.clip(blur(a,8)*2,0,1)[...,None]*hm[...,None]; o=o*(1-h)+p*h
    o=wax(o,a*hm*(_gx<960),'red',T,.97*v,1); o=wax(o,a*hm*(_gx>=960),'yellow',T,.97*v,0); o=waxline(o,contour(1-a,T,4,amp=7,dx=6,dy=-5)*hm,(.20,.13,.16),.9)
    return specks(o,r,int(150),(.45,.45,.5),t,(1,4),6)
# start time, shot. bars are numbered from the first downbeat
def chor(i): return [
 shot(2390,10.6,1.12,.44,.5,'yellow','sky','blue',720,(.10,.35),1), shot(4636,1,1.05,.5,.5,('red','yellow'),'pink','blue',420,(.12,.35),0,split=930), shot(4624,1,1.05,.5,.5,'red','yellow','orange',0,(.15,.45),2),
 shot(42508,3,1.05,.5,.5,'blue','orange','red',520,(.15,.45),3), s_socks, s_mirror, shot(939,2,1.05,.5,.5,('red','yellow'),'green','orange',300,(.2,.5),1,split=940)][i]
T=[(0,s_dial),(2.75,s_title),(b(3),s_knob),(b(5),s_drive),(b(7),s_bend),(b(9),s_eyes),(23.50,s_names),(32.20,s_up),(34.20,s_ours),(36.55,s_slow),
 (b(19),s_girl1),(b(21),s_girl2),(b(23),s_hand),(b(25),s_hum1),(b(27),s_newname),(b(30),s_behind),(b(31),s_trees),(b(33),s_foot),(b(35),s_dad),(b(37)-.05,s_steps),(83.50,s_lights),(b(41)-.25,s_jeep),(b(43),s_flood),
 (b(45),chor(0)),(b(46),chor(1)),(b(47),chor(2)),(b(48),chor(3)),(b(49),chor(4)),(b(50),chor(6)),
 (b(51),s_hum2),(b(52),chor(5)),
 (b(53),s_tunnel),(b(55),s_dialcar),(b(56),s_grab),(b(57),s_wild((4636,4661,4624,42508),('red','sky','yellow','violet','green'))),(b(58),s_wild((134,2390,4855,939),('orange','blue','pink','green','yellow'))),(b(59),s_tunnel),(b(60),s_whirl),
 (b(61)-.4,s_square),(139.75,count(1,134,2,1.0,.45)),(141.95,count(2,4855,1.2,2.1,.5,.74)),(144.02,s_three),(145.30,s_window),(148.0,s_four),
 (b(71),shot(4661,2,1.05,.5,.5,('yellow','red'),'sky','blue',250,(.3,.45),2,split=1010)),(b(72),shot(42975,4,1.08,.5,.5,'violet','yellow','red',480,(.3,.5),3)),(b(73),s_wild((4636,939),('orange','sky','yellow','pink','green'))),(b(74),shot(45110,.2,1.0,.5,.5,'yellow','red','blue',800,(.4,.65),0)),
 (b(75),shot(134,5,1.0,.55,.5,'red','sky','yellow',540,(.5,.75),1)),(b(76),shot(4624,5,1.08,.5,.5,'red',None,'orange',0,(.6,.85),2)),(b(77)-.2,s_end)]
S=[x[0] for x in T]
LEAKS=[(b(3),1.),(b(19),.7),(b(45),1.),(b(49),.7),(b(53),1.),(b(57),.8),(b(71),1.),(b(73),.8),(b(77),.6)]
def smudge(g,x0,y0,x1,y1): m=np.zeros((H,W),f32); m[y0:y1,x0:x1]=1; m=blur(m,14); return g*(1-m)+blur(g,16)*m
def draw(n):
    BEAT[0]=n//2; t=n/12+.02; k=max(i for i,s in enumerate(S) if s<=t); t0=S[k]; t1=S[k+1] if k+1<len(S) else END; return T[k][1](t,(t-t0)/(t1-t0),t-t0,np.random.default_rng((11,n)))
def finish(img,f):
    t=f/24; lk=max([a*np.exp(-(t-s)/1.0) if t>=s else a*np.exp((t-s)/.18) for s,a in LEAKS]); fl=max([.75*a*np.exp(-(t-s)*9) for s,a in LEAKS if t>=s-.01]+[0]); fl=max(fl,.9*sstep(151.9,152.45,t)*(t<b(71)))
    x=film(img,f,lk+.10,flash=fl); k=sstep(0,.5,t)*(1-sstep(180.3,181.95,t)); return x*k
