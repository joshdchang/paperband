"""The first film again with no lettering or numerals: every picture that leaned on words has one that says it without them."""
from soundings.video import song; song.use("first")
from film import first, scenes as SC
from film.scenes import *
from soundings.video.engine import _gx,_gy
SC.quiet()
def step(o,x,y,s,rot,col,r,prog=1.,k=0):
    c,n=np.cos(rot),np.sin(rot); P=SOLE*s@np.array([[c,n],[-n,c]])+[x,y]; m=poly(np.zeros((H,W),f32),P,1,1,1); q=(SOLE*s)[:,1]
    band=np.abs((_gx-x)*-n+(_gy-y)*c-45*s)<9*s; ry=(_gx-x)*-n+(_gy-y)*c; m=m*(1-band)*(ry<(-155+310*prog)*s); return wax(o,m,col,r,.98,k,edge=4)
def s_title(t,u,l,r):
    p=page(True); R=env('Radio',t); s=r.random((H//4,W//4),dtype=f32); s=(s<.05+.22*R).astype(f32)*r.random((H//4,W//4),dtype=f32); s=cv2.resize(s,(W,H),interpolation=cv2.INTER_NEAREST)
    m=poly(np.zeros((H,W),f32),fivehand(W/2,H/2+90,1.2),1,1,1); hm,_=hole(lerp(1,0,ease(l/1.5))+lerp(0,1,ease((u-.78)/.22)),t,2); o=lay(p,cv2.GaussianBlur(s,(0,0),.7)*(1-.9*blur(m,6)),CHALK)
    return wax(waxline(o,stroke(fivehand(W/2,H/2+90,1.2),13,r,amp=3)*(1-hm),'white'),m*(1-hm),'white',r,.55,1)
def card(o,g,x,y,s,rot,r,seed,cw=1300,ch=860):
    q=np.random.default_rng(seed); e=lambda n:np.cumsum(q.normal(0,3,n))*.7; n=24; X=np.linspace(-cw/2,cw/2,n); Y=np.linspace(-ch/2,ch/2,n)
    P=np.r_[np.c_[X,-ch/2+e(n)],np.c_[cw/2+e(n),Y],np.c_[X[::-1],ch/2+e(n)],np.c_[-cw/2+e(n),Y[::-1]]]; M=cv2.getRotationMatrix2D((W/2,H/2),rot,s); M[:,2]+=[x-W/2,y-H/2]
    P=(P+[W/2,H/2])@M[:,:2].T+M[:,2]; m=poly(np.zeros((H,W),f32),P,1,1,1); sh=np.roll(blur(m,7),(10,8),(0,1)); o=o*(1-.35*sh[...,None]*(1-m[...,None])); o=o*(1-m[...,None])+page(tint=(.985,.975,.94))*m[...,None]
    o=lay(o,edge(m)*.55); return lay(o,pencil(cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_AREA,borderValue=1.),r)*m)
def s_names(t,u,l,r):
    g=thin(plate(3323,l,1.1)[0],(320,740,460,930),(1070,350,1310,470),(70,450,270,570),(1820,700,1920,900)); o=lay(page(),pencil(g,r,tone=.6),k=.5)
    for k in range(8):
        b=l-k*BAR/2+.02
        if b<0: break
        q=np.random.default_rng(k+40); d=1-np.exp(-b*16); x=300+(k%4)*440+q.uniform(-18,18); y=(300,790)[k//4]+q.uniform(-20,20)+(1-d)*(-700 if k<4 else 700); o=card(o,small(k),x,y,.335,q.normal(0,3.2),r,k+1)
        for j,(a,c) in enumerate((((-120,-95),(120,95)),((120,-95),(-120,95)))):
            p=ease((b-.42-j*.12)/.12)
            if p>0: o=waxline(o,stroke(np.linspace((x+a[0],y+a[1]),(x+c[0],y+c[1]),20),15,np.random.default_rng(k*2+j),p,6),'red')
    return o
def s_ours(t,u,l,r):
    o=lay(page(),pencil(thin(plate(3323,l+8,1.3)[0],(210,740,370,960),(100,170,420,600)),r,tone=.5),k=.35); o=card(o,small(6),W/2,H/2,.86,2,r,3); a=np.linspace(-2,-2+7.4,70)
    return waxline(o,stroke(np.c_[W/2+640*np.cos(a)*(1+.012*a),H/2+430*np.sin(a)*(1+.012*a)],22,np.random.default_rng(3),prog=ease(l/.9),amp=9),'orange')
def s_newname(t,u,l,r):
    g=school(1+.10*u); y=H*.60-150*(1+.10*u); m=poly(np.zeros((H,W),f32),[(W/2-560,y-70),(W/2+560,y-70),(W/2+560,y+70),(W/2-560,y+70)],1,1,1); o=lay(page(),pencil(g,r)); q=l-1.9*BAR
    k=ease(l/.5); o=o*(1-m[...,None])+page(tint=(.98,.97,.94))*m[...,None]; o=lay(o,edge(m,2.2)); o=wax(o,m,'sky',r,.95*k,2,edge=5)      # a fresh coat of paint where the name goes
    if q>0:
        o=waxline(o,stroke([(W/2-520,y+20),(W/2+520,y-18)],20,np.random.default_rng(4),ease(q/.3),8),'red'); v=(_gx<W*ease((q-.2)/.9)).astype(f32)   # then the old school, drawn from memory
        o=waxline(o,contour(g,r,4,amp=8,dx=-16,dy=-34)*v,'orange'); o=wax(o,((g>.4)&(g<.5)).astype(f32)*v,'yellow',r,.97,1,edge=3)
    return specks(o,r,140,(.35,.35,.4),t,(1,3))
base_steps=SC.s_steps
def s_steps(t,u,l,r):
    o=base_steps(t,u,l,r); k=min(9,int(u*10)); left=k%2; c=('orange','blue','red','green','pink')
    for j in range(k+1): o=step(o,(1400,130)[left]+(j%5)*98,(360,720)[j//5]+(-34 if j%2 else 34),.56 if j<k else .72,.10*(1 if j%2 else -1),c[j%5],r,1,j)
    return o
def counted(f,n):
    x0,y0=((330,400),(1430,400),(1400,360))[n-1]
    def h(t,u,l,r):
        o=f(t,u,l,r); q=np.random.default_rng(5)
        for j in range(n): o=step(o,x0+j*150,y0+(-45 if j%2 else 45),.85,.12*(1 if j%2 else -1),'white',q,1 if j<n-1 else ease(l/.35),j)
        return o
    return h
def s_four(t,u,l,r):
    g,a=plate(4855,l*1.9,1.12,cx=lerp(.42,.52,u),cy=.56); o=lay(page(True),pencil(1-g*a,r),CHALK); o=wax(o,a*sstep(255,290,_gy)*(1-sstep(440,480,_gy)),'red',r,.95,1); o=specks(o,r,240,CHALK,t,(1,4),6)
    for j in range(4): o=step(o,190+j*150,360+(-45 if j%2 else 45),.85,.12*(1 if j%2 else -1),'white',r,1 if j<3 else .5*ease(l/1.2),j)   # the fourth is never finished
    return beams(o,r,[(1960,520)],60+1500*ease((u-.45)/.55)**2,1,1)
def s_up(t,u,l,r):
    P=SC.plate; SC.plate=lambda *a,**k:(lambda x:(thin(x[0],(470,120,900,1080),(1040,215,1300,320),(80,980,330,1080),(1130,1010,1340,1080),(1050,770,1240,910)),x[1]))(P(*a,**k))
    try: return OLD['s_up'](t,u,l,r)
    finally: SC.plate=P
def patched(name,*boxes):
    def h(t,u,l,r):
        P=SC.plate; SC.plate=lambda *a,**k:(lambda x:(thin(x[0],*boxes),x[1]))(P(*a,**k))
        try: return OLD[name](t,u,l,r)
        finally: SC.plate=P
    return h
OLD={f.__name__:f for _,f in SC.T}; c=0
NEW=dict(s_title=s_title,s_names=s_names,s_ours=s_ours,s_newname=s_newname,s_steps=s_steps,s_four=s_four,s_up=s_up,s_three=counted(OLD['s_three'],3),s_bend=patched('s_bend',(1760,540,1920,900)),s_socks=patched('s_socks',(60,220,580,840),(1300,180,1700,520)))
for i,(t0,f) in enumerate(SC.T):
    if t0 in (139.75,141.95): g=counted(f,1 if t0<140 else 2)
    else: g=NEW.get(f.__name__)
    if g: SC.T[i]=(t0,g)
FILM,grade=first.FILM,first.grade
