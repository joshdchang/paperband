"""Stay Till the Static, cut. Every cut is the needle landing on another station.
They are never in one picture until the lights stay on; the static keeps taking the picture, and the next cut brings something back."""
from functools import partial
from film.worlds import *
from soundings.video.engine import _gx,_gy
who=partial(who,push='Drums'); ez=ease; HB=BAR/2; E8=BAR/6; NO=None
@lru_cache(64)
def _man(k):
    """one drawing of the traced walk, feet on the bottom edge, middle of the chest in the centre: pale parts, coat"""
    g,a=clip(4855); a=a[k].astype(f32)/255; g=g[k].astype(f32)/255; n,lb,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8)); m=1+int(np.argmax(st[1:,4])); a=a*cv2.dilate((lb==m).astype(np.uint8),np.ones((3,3)))
    x0,y0,w_,h_=st[m][:4]; Y=(np.arange(720)[:,None]-y0)/h_; g=np.clip(g*2.4,0,1); tee=sstep(.165,.18,Y)*sstep(.545,.53,Y); skin=np.clip((g-.42)/.2,0,1); legs_=sstep(.53,.545,Y)
    ch=a[y0+int(.2*h_):y0+int(.45*h_)].sum(0); cx=float((ch*np.arange(1280)).sum()/ch.sum()); hand=sstep(.150,.160,np.abs(np.arange(1280)[None]-cx)/h_)*sstep(.36,.37,Y)*sstep(.56,.55,Y)
    shoe=sstep(.90,.93,Y)*sstep(.55,.75,g); face=sstep(.30,.45,cv2.GaussianBlur(g,(0,0),2.5))*sstep(.045,.06,Y); rim=np.clip(a-cv2.erode(a,np.ones((7,7))),0,1)
    return a*(1-tee*(1-hand))*np.maximum.reduce([legs_*(.20+.45*g),legs_*rim*.75,shoe,(1-legs_)*face,(1-legs_)*rim*.6,hand]),a*tee*(1-hand),a,cx,y0+h_,h_
def walker(x,y,h,q,left=False):
    """him, traced from a real walk, h pixels tall with his feet at y; q = seconds of walking"""
    p,c,b_,cx,fy,hh=_man(int(q*12)%140); s=h/hh; M=np.float32([[-s if left else s,0,x+(s*cx if left else -s*cx)],[0,s,y-s*fy]]); f=lambda m:np.clip(cv2.warpAffine(cv2.GaussianBlur(m,(0,0),max(.01,.35/s)),M,(W,H),flags=cv2.INTER_LINEAR),0,1); return f(p),f(c),f(b_)
def pine(g,x,y,h):
    for k in range(4):
        a,b_=y-h*(1-.20*k),y-h*(.62-.18*k); w=h*(.13+.075*k); cv2.polylines(g,[np.int32([(x-w,b_),(x,a),(x+w,b_)])],False,0.,3,cv2.LINE_AA)
    cv2.line(g,(int(x),int(y-h*.1)),(int(x),int(y)),0.,3,cv2.LINE_AA)
# ---------- new pictures ----------------------------------------------------
RD=curve([(-200,1010),(260,900),(560,640),(900,560),(1240,470),(1420,230),(2150,60)],40)
@lru_cache(1)
def _air():
    q=np.random.default_rng(12); g=canvas(); s=RD
    for _ in range(170):
        x,y=q.uniform(-20,W+20),q.uniform(60,H+60); d=np.hypot(s[:,0]-x,s[:,1]-y).min()
        if d>95 and (d<330 or q.random()<.28): pine(g,x,y+30,q.uniform(48,96))
    return 1-g
def air(home=False):
    def w(t,l):
        n=len(RD); u=(.20+.035*l) if not home else (.34+.05*l); p=RD[int(min(u,.99)*n)]; q=RD[min(n-1,int(min(u,.99)*n)+6)]; a=np.arctan2(*(q-p)[::-1]); R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); sc=1.45 if home else 1.; T=lambda P:full(np.array(P,float)*[sc,sc]@R+p)
        G=_air()*.42; G=np.maximum(G,(line(RD+[0,-26],4)+line(RD+[0,26],4)).clip(0,1)*.8); body=T([(-34,-15),(30,-15),(36,-9),(36,9),(30,15),(-34,15)]); cone=np.clip(blur(T([(30,-8),(330,-105),(330,105),(30,8)]),9),0,1)*np.exp(-np.hypot(_gx-p[0],_gy-p[1])/190); G=G*(1-body)
        ln=[('orange',line(RD[:max(2,int(u*n))],9,np.random.default_rng(3),1,3)*(1-body))] if home else []
        return World(1,G,NO,wx=[('yellow',np.clip(cone*2.4,0,1),.97),('red',body,1.),('black',T([(6,-10),(17,-11),(17,11),(6,10)]),1.)],ln=ln,sn=snowfall(t,300,(1,4),12))
    return w
def night_trees(t,l):
    s=side(t,700); y=300+90*np.sin(np.arange(0,W+20,20)*.0046+t*1.1); return World(1,(1-s)*.85,NO,sn=snowfall(t,240,(2,6),-420),ln=[('orange',line(np.c_[np.arange(0,W+20,20),y*.5+20*np.sin(np.arange(0,W+20,20)*.05+t*9)*env('Guide',t,4)],8))])
def mirror_night(t,l):
    g,_=plate(47560,2.3+l*.6,2.15,cx=.555,cy=.50,gamma=1.1); q=lambda v,p:np.sign(v)*np.abs(v)**p; a=np.linspace(0,2*np.pi,120); f=lambda k:full(np.c_[1180+640*k*q(np.cos(a),.42),380+225*(1+(k-1)*2.4)*q(np.sin(a),.5)]); m=f(1.); g=cv2.warpAffine(g,np.float32([[.8,0,412],[0,.8,-22]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return World(1,np.maximum(g*m*.98,edge(f(1.05),3)*.9)+full([(1150,0),(1215,0),(1205,140),(1160,140)])*.3,NO,sn=snowfall(t,120,(2,4))*(1-f(1.05)))
def one_school(k,x,y,s,off=.45):
    @lru_cache(1)
    def art():
        g=small(k); M=np.float32([[s,0,x-W/2*s],[0,s,y-H/2*s]]); return cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR,borderValue=1.)
    def w(t,l):
        g=art(); wn=((g>.27)&(g<.42)).astype(f32); on=float(l<off); wx=[('orange',np.clip(glow(x,y,420*s)*.9,0,1)*(1-wn),.4),('yellow',cv2.dilate(wn,np.ones((5,5))),1.)] if on else []
        return World(1,np.clip((1-g)*1.2,0,1)*(.95 if on else .5)*(1-wn*on),NO,wx=wx,sn=snowfall(t,200,(2,6)))
    return w
def ours(t,l):
    w=one_school(6,1330,800,.42,99)(t,l); k=ez((l-.15)/.8); a=np.linspace(-2,5.4,70); w.ln=[('orange',line(np.c_[1330+265*np.cos(a)*(1+.012*a),790+205*np.sin(a)*(1+.012*a)],17,np.random.default_rng(3),k,8))] if k>0 else []; return w
def only_snow(t,l): return World(1,.05*sstep(500,1080,_gy)+line([(0,905),(W,880)],4)*.6,NO,sn=snowfall(t,900,(2,8),40))
def fading(t,l):
    rd=road(400+11*(l-l*l/10),.4,hor=640,snow=0.); u=l/4.5; x=np.linspace(0,W,220); A=210*(1-ez(u*1.1)); y=330+A*np.sin(x*.021+t*9)*np.sin(x*.0043+t)+slow(4).normal(0,2,220); return World(1,(1-rd)*.62,NO,ln=[('orange',line(np.c_[x,y],15))],sn=snowfall(t,200,(2,5)))
def gap(t,l):
    """two hands that don't meet"""
    g,a=plate(4624,.0+min(l*.22,.35),1.25,.45,.62); return World(1,g*a*.9,NO,bg=[('ox',halo(a,8),.9)],wx=[('yellow',eat(a*(_gx>960),.4,t,0),.95),('red',eat(a*(_gx<960),.4,t,2),.95)])
def palm(t,l): w=w_hand(t,l); w.door=NO; return w
def nohead(t,l):
    """the part that's gone, hummed back as a ring"""
    g,a=plate(134,2.5+l*.5,1.0,cx=.60); hx,hy=SC.head(a); b_=sstep(hy+150,hy+215,_gy); x=np.linspace(0,1,80); h=.25+1.2*env('Guide',t,5); ln=[('orange',ring(hx,hy-10,178,16))]
    for k,c in enumerate(('orange','yellow','pink')): ln.append((c,line(np.c_[hx-225-x*900,hy+60*(k-1)*(x+.4)+60*x*np.sin(x*15-t*7+k*.8)],16,None,ez(h*1.5-k*.2))))
    return World(1,g*a*b_*.9,NO,wx=[('red',eat(a*b_,.5,t,1),.96)],ln=ln,sn=snowfall(t,140,(2,5)))
def school_big(t,l,o=0):
    w=w_school(t,min(l,1.)); y=H*.60-150; s=full([(400,y-66),(1520,y-66),(1520,y+66),(400,y+66)]); w.door=NO; w.wx=[('blue',s*(_gx<400+1120*ez((l+o-.25)/1.5)),1.)]; return w     # the new name is only paint
def school_back(t,l):
    w=w_school(t,l+1.9*BAR); y=H*.60-150; w.wx=[('blue',full([(400,y-66),(1520,y-66),(1520,y+66),(400,y+66)]),1.)]+list(w.wx); return w
def let_out(t,l):
    c=Cam((-2.5,1.9,-8.0),(.9,1.25,0),1500); d=ez((l-.1)/.6); g,wn,_=hill(None,c,1.0*d); q=max(0,l-.75); (p,),(z,)=c([(1.1,0,-2.2-.45*q)]); s=1.75*c.f/z; fc,f,bd=walker(p[0]-.8*s*q,p[1],s,q+.9,True) if l>.75 else (Z(),Z(),Z())
    cr=canvas(); car(cr,c,(0,0,0),0,1.0*d); m=solid(cr,11); dw=SC.doorway(c,(0,0,0),0,1.0*d) if d>.1 else Z(); G=np.where(m>.5,np.clip(cr,.1,1)*.72,(1-g)*.8)
    return World(1,np.maximum(G*(1-bd),fc),NO,wx=[('yellow',dw*(1-bd),1.),('red',f,1.)],sn=snowfall(t,200,(2,5)))
def dad(t,l):
    x=1230+70*np.sin(l*.9-.6); wn=full([(640,130),(1690,90),(1700,930),(650,950)]); fr=(line([(1165,110),(1175,940)],20)+line([(645,520),(1695,500)],16)).clip(0,1); a=np.linspace(0,2*np.pi,40)
    g,m=plate(134,.1+.12*l,1.,.5,.5); hx,hy=SC.head(m); s=sstep(.35,.65,blur(cv2.warpAffine(m,np.float32([[.8,0,x-.8*hx],[0,.8,440-.8*hy]]),(W,H),borderMode=cv2.BORDER_REPLICATE),2))*wn; fc,f,_=walker(560-215*l,1050,350,.3+l*.8,True)
    return World(1,np.maximum(edge(wn,4)*.9,fc),NO,wx=[('orange',np.clip(blur(wn,90)*1.2,0,.9)*(1-wn),.42),('yellow',wn*(1-s)*(1-fr),1.),('red',f,1.)],sn=snowfall(t,200,(3,7))*(1-wn))
def hiding(t,l):
    """the car, lights off, at the bottom of a very big dark"""
    c=canvas(); K_=Cam((3,3.2,-19),(3.3,3.9,0),1500); car(c,K_,(0,0,0),0,lw=3); m=solid(c,9); q,_=K_([(x,max(0,(x-4)*.33),2) for x in np.linspace(-12,20,40)]); f=lambda x,y,r:glow(x,y,r); p,_=K_([(9.5,3.9,2)]); x,y=p[0]
    h=full([(x-34,y-40),(x+34,y-40),(x+34,y+30),(x-34,y+30)]); return World(1,np.maximum(m*np.clip(1-c,0,1)*.9+m*.1,line(q,4)*.5*(1-m)),NO,wx=[('orange',np.clip(f(x,y,120),0,.9),.45),('yellow',h,1.)],sn=snowfall(t,300,(2,5)))
def print_n(n,x,y,s,r): 
    def w(t,l):
        G=ONE.copy()
        for j in range(n): G=G*(1-.97*sole(x-j*300*s*np.cos(r)*1.1+(-1)**j*70*s,y+j*250*s,s,.87+.1*(-1)**j))
        return World(0,G,NO)
    return w
def legs(i,t0,z,cx,cy,c='red'):
    def w(t,l): g,a=plate(i,t0+l*1.2,z,cx,cy,gamma=.62); hy=SC.head(a)[1] if i==134 else 0; return World(1,g*a*.95,NO,wx=[(c,a*(sstep(hy+140,hy+175,_gy) if i==134 else sstep(330,280,_gy) if i==4893 else sstep(475,435,_gy) if z<1.5 else 0*_gy),.96)],sn=snowfall(t,140,(2,6)))
    return w
def far_lights(t,l):
    g=road(300,.3,hor=700); wx=[]; R_=lerp(16,34,ez(l/2.3)); d=lerp(30,56,ez(l/2.3))
    for s in (-1,1): wx+=[('orange',np.clip(glow(1010+s*d,708,R_*3),0,.9),.5),('yellow',disc(1010+s*d,708,R_,8),1.)]
    gg,aa=plate(134,2+l*.3,1.0,.5,.5); M=np.float32([[.62,0,-140],[0,.62,430]]); q=lambda z:cv2.warpAffine(z,M,(W,H),flags=cv2.INTER_AREA); gg,aa=q(gg),q(aa); hy=430+.62*SC.head(plate(134,2+l*.3,1.0,.5,.5)[1])[1]; f=aa*sstep(hy+125,hy+150,_gy); return World(1,(1-g)*.6*(1-aa)+gg*aa*.95,NO,wx=[(c,m*(1-aa),p) for c,m,p in wx]+[('red',f,1.)],sn=snowfall(t,300,(2,6)))
def lamps(R0,sep,y=560,x=960):
    def w(t,l):
        wx=[]; R_=R0*(1+.05*np.sin(t*2)+.10*env('Drums',t))
        for s in (-1,1): wx+=[('orange',np.clip(glow(x+s*sep,y,R_*3.1)*1.3,0,1),.6),('yellow',np.clip(glow(x+s*sep,y,R_*2)*1.7,0,1),.95)]
        return World(1,Z(),NO,wx=wx,ln=[('white',disc(x+s*sep,y,R_*.62,6)) for s in (-1,1)],sn=snowfall(t,260,(3,8)))
    return w
def front(t,l):
    """the whole car stays readable in its own glare"""
    w=w_front(t,l*.6); g=canvas(); car(g,Cam((6.6,1.05,.0),(0,.78,0),1500),(0,0,0),lerp(.55,.0,ease(l*.6/2.5)),lw=7); w.door=NO; w.ln=[('black',(g<.30).astype(f32)*sstep(400,900,_gx))]+list(w.ln); return w
def clasp(bgc='blue',t0=5.,z=1.05,cx=.5,cy=.5): return who(4624,t0,z,cx,cy,bgc,[('red',0,900,0,H),('yellow',900,W,0,H)],L=.45,sp=.6)
def drivecar(t,l):
    """their car crossing the radio dial"""
    x=lerp(-200,1900,l/HB*.9); K_=Z()
    for j,y in enumerate((210,480,760,1000)):
        cv2.line(K_,(0,y),(W,y-24),.9,4,cv2.LINE_AA)
        for i in range(97): X=int(i*20-(t*340*(1+.2*j))%20); h=44 if (i+int((t*340*(1+.2*j))//20))%5==0 else 22; cv2.line(K_,(X,y-int(X*.0125)),(X,y-int(X*.0125)+h),.9,3,cv2.LINE_AA)
    c=canvas(); car(c,Cam((0,1.4,-9),(0,1.1,0),1500),((x-960)/170,-.22+.05*abs(np.sin(t*16)),0),0,lw=5); m=solid(c,11); return World(1,K_*(1-halo(m,5)*0-m)*.9+m*(1-c),NO,bg=[('deep',halo(m,8),.92)],wx=[('red',m*(c>.6),1.)])
def lift(t,l):
    """a hand takes the old school back"""
    q=ez((l-.5)/1.5); g=one_school(6,960,740-330*q,.95,0); w=g(t,1.); gg=w.g*1.7; M=cv2.getRotationMatrix2D((960,600),9*np.sin(t*4)*q,1); gg=cv2.warpAffine(np.clip(gg,0,1),M,(W,H)); y=lerp(-420,150,ez(l*2.4))-330*q; h=fivehand(0,0,1.); h=h*[1,-1]+[960,y]; m=full(h); return World(1,gg*(1-m),NO,bg=[('blue',(1-m)*halo((gg>.05).astype(f32),8),.9)],wx=[('orange',m,.97)],ln=[('red',line(h,10))])
def gold_wide(t,l):
    w=w_square(t,l); w.door=NO; return w
def gold_close(t,l):
    S=full([(560,240),(1330,180),(1560,900),(330,960)]); G=.10*sstep(100,1080,_gy)*(1-S); q=ez(l/.5); f=Z(); fig(f,1180,240+10,2000,.35,1.); f=f*0; return World(1,G,NO,wx=[('orange',np.clip(blur(S,80),0,.8)*(1-S),.4),('yellow',S,.98)],sn=np.maximum(snowfall(t,420,(3,9)),0))
def counted(n):
    P=[(1300,470,1.75,.25),(560,760,1.2,-.30),(1010,560,.62,.18)][n-1]
    def w(t,l):
        G=Z(); wx=[]
        if n==1: G=sole(P[0],P[1],P[2],P[3])*.95
        if n==2: G=np.maximum(sole(560,790,1.15,.2),sole(880,470,1.15,.32))*.95
        if n==3: 
            for x,y,s in ((250,890,.62),(420,770,.55),(560,680,.48)): G=np.maximum(G,sole(x,y,s,.75)*.95)
            fc,f,_=walker(690+135*l,712-14*l,350,1.2+l*.5); G=np.maximum(G*(1-f),fc); wx=[('red',f,1.),('orange',np.clip(glow(1560,470,190),0,.9),.45),('yellow',disc(1525,475,20,6)+disc(1600,472,20,6),1.)]
        return World(1,G,NO,wx=wx,sn=snowfall(t,230,(2,6),6))
    return w
def window(t,l): w=w_her(t,l); w.door=NO; return w
def turned(t,l):
    """he doesn't make it to four: the light arrives"""
    g,a=plate(4855,l*1.5,1.12,cx=lerp(.42,.50,l/4.4),cy=.475); f=ez((l-.45)/1.7); G=g*a*.95; wx=[('red',a*sstep(222,250,_gy)*(1-sstep(545,580,_gy)),.96)]
    if f>0: wx=[('orange',np.clip(glow(2000,560,2300*f)*1.8*f,0,1)*halo(a,8),.92),('yellow',np.clip(glow(2050,560,1700*f)*1.8*f,0,1)*halo(a,8),.95)]+wx
    return World(1,G,NO,wx=wx,sn=snowfall(t,230,(2,6),6))
def two(t,l):
    g,a=plate(4829,1.2+np.clip(l,0,9.5)*1.0,1.25,cx=.37,cy=.5); sun=disc(960,560,262,3); h=halo(a,5); q=blur(a,3)[:900,850:1080].sum(0); X=850+int(np.argmin(q+np.abs(np.arange(230)-110)*.15)); A=a*(_gx<X); B=a*(_gx>=X); L=np.clip((l-.2)/3.4,0,1)
    return World(0,1-a*(.95-.25*g),NO,bg=[('orange',sun*h,.96)],wx=[('red',eat(A,.30+.8*L,t,0),.96),('yellow',eat(B,.30+.8*L,t,2),.96)],ln=[('black',edge(a,3))])
def headlit(t,l):
    """both of them, in front of the lights that stayed on"""
    g,a=plate(939,3+l,1.05); w=lamps(230,430,520)(t,l); h=1-a; return World(1,edge(a,3)*.0,NO,wx=[(c,m*h,p) for c,m,p in w.wx]+[('red',eat(a*(_gx<945),.34,t,1),.95),('yellow',eat(a*(_gx>=945),.34,t,2),.95)],ln=[('white',w.ln[0][1]*h),('white',w.ln[1][1]*h)],sn=w.sn*h)
def steps_two(t,l):
    """the ten steps come back, and there are two of them walking"""
    n=1+int(l/STEP+.05); R_=Z(); Y=Z()
    for k in range(6):
        if k>=n+2: break
        s=.80-.06*k; x=250+k*262-k*k*8; y=905-k*140+k*k*4; sd=(-1)**k; ox,oy=.47*sd*62*s/.5,.88*sd*62*s/.5; R_=np.maximum(R_,sole(x-120+ox,y-150+oy,s,1.08)); Y=np.maximum(Y,sole(x+120-ox,y+105-oy,s*.92,1.08))
    return World(1,Z(),NO,wx=[('red',R_,1.),('yellow',Y,1.)],sn=snowfall(t,300,(2,7)))
def relit(t,l):
    """every school on the list comes back on, one a step"""
    P,BB,LL=town(); T_=.04+.05*sstep(150,1000,_gy); wx=[]
    for k,j in enumerate((8,0,3,5,1,6,2,7,4)):
        (g,i),w=BB[j],LL[j]; T_=T_*(1-i)+i*np.clip((1-g)*1.25,0,1)*.85; x,y,s=P[j]
        if l>=k*STEP/2-.02: wx+=[('orange',np.clip(glow(x,y,330*s)*.9,0,1)*(1-i),.45),('yellow',np.clip(cv2.dilate(w,np.ones((5,5)))*1.3,0,1),1.)]
    return World(1,T_,NO,wx=wx,sn=snowfall(t,300,(2,6)))
@lru_cache(1)
def _grove():
    g=canvas()
    for x,h,k in ((90,760,2),(420,560,4),(1500,600,1),(1830,800,7),(1250,380,3),(660,360,5)): put_tree(g,x,905,h,k,0.)
    return 1-g
def under_sun(t,l):
    """hand in hand, traced, over the top of the hill and into the sun"""
    sun=disc(960,520,430,3); tr=_grove(); gr=sstep(890,900,_gy); g,a=clip(939); k=min(155,int(124+l*12)); z=lerp(.98,.90,l/BAR); M=np.float32([[z,0,960-650*z],[0,z,905-706*z]]); a=cv2.warpAffine(a[k].astype(f32)/255,M,(W,H))*(1-gr); Y=(_gy-M[1,2])/z; X=(_gx-M[0,2])/z
    him=a*(X<652)*sstep(212,218,Y-.10*np.abs(X-535))*sstep(497,491,Y); her=a*(X>=652)*sstep(-3,3,Y-218-92*np.exp(-((X-738+.12*(Y-250))/56)**4))*sstep(571,565,Y); hand=a*np.exp(-(((X-652)/26)**4+((Y-500)/34)**4)); him,her=him*(1-hand),her*(1-hand)
    return World(1,np.maximum.reduce([tr*(1-sun)*.85*(1-a),line([(0,900),(W,900)],5)*.9*(1-sun),hand*.95]),NO,bg=[('orange',sun*(1-gr)*(1-tr)*(1-a),.98)],wx=[('red',him,1.),('yellow',her,1.)],sn=snowfall(t,320,(2,6)))
def filled(t,l):
    """the part that was gone, coloured in"""
    w=nohead(t,l+.2); r_=w.ln[0][1]; ys,xs=np.nonzero(r_>.5); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; w.wx=list(w.wx)+[('yellow',disc(cx,cy,166,3),.2+.8*ez(l/1.2))]; return w
def tun(t,l): w=w_tunnel(t,l); w.door=NO; w.bg=[('blue',w.bg[0][1],.95),w.bg[1]]; w.wx=[('red',w.wx[0][1],.95)]; return w
def hum(t,l): w=w_hum(t,l); w.door=NO; return w
def dialw(t,l): w=w_dial(t,l); w.door=NO; return w
def radio(t,l): w=w_knob(t,l); w.door=NO; return w
def drive(t,l): w=w_drive(t,l); w.door=NO; return w
def wood_(t,l): w=w_wood(t,l); w.door=NO; return w
def town_(t,l): w=w_town(t,l); w.door=NO; return w
def echo(t,l):
    """a beat behind: he walks, and the crayon walks after him"""
    c=lambda d:plate(4855,2+l*1.25+d,1.12,.42,.475); g,a=c(0); ln=[]
    for d,x,col in ((-BAR*.75,-690,'pink'),(-BAR/2,-460,'yellow'),(-BAR/4,-230,'orange')): ln.append((col,contour(1-c(d)[1],None,4,amp=8,dx=-x)*(1-a)))
    return World(0,1-a*(.92-.3*g),NO,ln=ln)
def hill_(t,l):
    cam_=Cam((-1,3.0,-15),(9.5,4.6,3),1250); g,w,L=hill(None,cam_,0,17); c=w.mean(0); wm=full((w-c)*1.6+c); return World(1,np.maximum((1-g)*.95,.16*sstep(500,1080,_gy)),NO,wx=[('orange',np.clip(glow(*c,230),0,.9),.45),('yellow',wm,1.)],sn=snowfall(t,260,(2,6)))
def walk2(t,l):
    g,a=plate(4661,1.2+l,1.0); q=blur(a,3)[60:560,900:1260].sum(0); X=900+int(np.argmin(q)); e=eat(a,.55,t,2); return World(1,g*a*.88,NO,bg=[('deep',halo(a,8),.94)],wx=[('yellow',e*(_gx<X),.95),('red',e*(_gx>=X)*sstep(200,250,_gy),.95)])
# people. red is the one who walks, yellow is the one who drives
HIM=who(134,2.0,1.0,.56,.5,'deep',[('red',0,W,470,H)],L=.75,sp=.5); HIM_=who(134,2.4,1.0,.56,.5,'yellow',[('red',0,W,470,H)],L=.8,sp=.5,k=2)
HER=who(2390,10.0,1.12,.44,.5,'deep',[('pink',0,W,0,640),('yellow',0,W,700,H)],L=.42,sp=.8,ln='orange'); HER_=who(2390,11.4,1.12,.44,.5,'ox',[('pink',0,W,0,640),('yellow',0,W,700,H)],L=.45,sp=.8,k=2)
PALM=who(45110,1.7,1.0,.5,.5,'red',[('pink',1330,W,0,H),('yellow',0,1330,830,H)],L=.5,sp=.95,k=1); PALM2=who(45110,3.4,1.0,.5,.5,'orange',[('pink',0,W,0,780),('yellow',0,W,830,H)],L=.4,k=1)
DANCE=who(4636,1.0,1.05,.5,.5,'orange',[('red',0,W,380,H)],L=.42,sp=1.1); DANCE2=who(4636,6.5,1.05,.5,.5,'yellow',[('red',960,W,380,H),('pink',0,960,0,H)],L=.4,sp=1.1,k=2)
HOLD_=who(42975,4,1.08,.5,.5,'ox',[('pink',0,W,0,H)],L=.4,sp=.9,k=2); HOLD2=who(42975,6.5,1.08,.5,.5,'blue',[('yellow',0,W,0,H)],L=.42,sp=.9,k=1)
ARMS=who(42508,3,1.05,.5,.5,'red',[('yellow',0,W,420,H)],L=.4,k=3); ARMS2=who(42508,6,1.05,.5,.5,'deep',[('yellow',0,960,300,H),('red',960,W,300,H)],L=.5,k=1)
WALK=walk2; BACK=who(939,2,1.05,.5,.5,'orange',[('red',0,945,250,H),('yellow',945,W,250,H)],L=.45,k=1); BACK2=who(939,7,1.05,.5,.5,'pink',[('red',0,945,250,H),('yellow',945,W,250,H)],L=.6,k=3)
MIR=mirror_night
def later(w,o): return lambda t,l:w(t,l+o)
D1=pic(dialw,(1.55,1.7),(700,420),(880,470),(.55,.05))
T=[(0,D1),(b(1),pic(MIR,(1.9,2.0),(1000,380),L=(.5,.5))),(b(1)+E8,pic(dialw,(1.9,2.),(1000,560))),(b(1)+3*E8,pic(palm,(1.35,1.4),L=(.45,.45))),(b(1)+4*E8,pic(dialw,(1.3,1.35),(960,540))),(b(2),pic(lamps(60,150),L=(.45,.45))),(b(2)+E8,pic(dialw,(2.3,2.5),(960,330))),(b(2)+3*E8,pic(HER_,(1.3,1.32),(800,400),L=(.5,.5))),(b(2)+4*E8,pic(dialw,(1.0,1.03),L=(.0,.9))),
 (b(3),pic(air(),(1.,1.10),(960,540),(1000,560))),(b(5),pic(drive,(1.,1.05))),(b(6),pic(night_trees)),(b(7),pic(wood_,(1.,1.35),(960,590))),(b(8),pic(MIR,(1.,1.05),(1180,380))),(b(9),pic(air(),(2.0,2.2),(660,610),(800,600),off=4.3)),(b(9)+HB,pic(MIR,(2.3,2.4),(1390,370),off=.8)),
 (b(10),pic(town_,(1.,1.12),(960,540))),(b(12)-.05,pic(one_school(0,560,560,1.35))),(b(12)+HB,pic(one_school(1,1420,820,.55))),(b(13),pic(one_school(2,1500,520,1.6))),(b(13)+HB,pic(one_school(3,420,300,.45))),(30.0,pic(only_snow)),
 (32.2,pic(radio,(1.08,1.2),(1150,400))),(34.2,pic(ours,(1.,1.06),(1330,790))),(36.55,pic(fading,(1.,1.),L=(0,.85),keep=(960,330,300))),
 (b(19),pic(PALM,(1.,1.06),L=(0,.18))),(b(20),pic(HIM,(1.12,1.18),(1060,560),L=(0,.18))),(b(21),pic(HER,(1.,1.06),(800,420),L=(0,.18))),(b(22),halves(pic(HIM,(1.25,1.3),(1390,470),off=1.5),pic(HER_,(1.2,1.25),(560,440)),960)),(b(22)+HB,halves(pic(HER,(1.6,1.65),(1118,430),off=2),pic(HIM_,(1.5,1.55),(860,440)),900,-.06)),
 (b(23),pic(palm,(1.,1.06),off=.7)),(b(24),pic(gap,(1.,1.10),(960,560),L=(0,.3))),(b(25),pic(nohead,(1.,1.04))),(b(26),pic(nohead,(1.45,1.55),(980,0),off=.2,L=(0,.45),keep=(1150,380,300))),
 (b(27),pic(school_big,(1.,1.06))),(b(28),pic(later(school_big,BAR),(1.6,1.75),(560,560))),(62.3,pic(school_back,(1.,1.05))),(b(30),pic(echo,(1.,1.06),(960,500))),(b(31),pic(night_trees)),(b(32),halves(pic(MIR,(1.5,1.55),(1000,380)),pic(who(134,5,1.6,.52,.35,None,[('red',0,W,640,H)],L=.8),(1.,1.04)),900,.05)),
 (b(33),pic(hill_,(1.,1.05))),(72.85,pic(let_out,(1.,1.05))),(74.9,pic(dad,(1.,1.05))),(77.2,pic(hiding))]
ST=[legs(4893,.3,1.35,.5,.62),print_n(2,1330,400,1.15,.3),legs(4855,1.,2.1,.5,.74),print_n(4,1330,330,.68,.4),legs(134,1.0,1.1,.5,.5),print_n(6,1370,260,.47,.4),legs(4893,1.6,1.9,.5,.8),print_n(8,1420,230,.37,.4),legs(4855,3,1.35,.45,.6),print_n(10,1480,190,.31,.4)]
STEP=BAR/4
T+=[(b(37)+k*STEP,pic(w,(1.,1.03))) for k,w in enumerate(ST)]
T+=[(b(37)+10*STEP,pic(far_lights,(1.,1.08),(1010,680))),(86.5,pic(front,(1.,1.08),(960,560))),(b(41)-.1,pic(lamps(70,170,560,1240))),(b(42),pic(lamps(120,290))),(b(43)-.1,pic(lamps(190,440))),(b(44),pic(lamps(330,640,540,1000),(1.,1.2))),
 (b(45),pic(clasp('blue',4.6),(1.,1.08),(880,640))),(b(46),pic(DANCE,(1.,1.05),off=.8)),(b(47),pic(HOLD_,(1.,1.06),(860,440))),(b(48),pic(ARMS,(1.,1.06),L=(0,.2))),(b(49),pic(BACK,(1.,1.05))),(b(49)+HB,pic(clasp('red',7,1.7,.46,.47))),(b(50),pic(DANCE2,(1.,1.05))),(b(50)+HB,halves(pic(HER,(1.25,1.3),(1184,420),off=2),pic(HIM_,(1.25,1.3),(740,470)),960)),
 (b(51),pic(hum,(1.,1.05))),(b(52),pic(later(hum,BAR),(1.7,1.8),(1080,700),L=(0,.6))),
 (b(53),pic(tun,(1.,1.05))),(b(54),pic(drivecar)),(b(54)+HB,pic(HER_,(1.5,1.55),(760,400),off=.5)),(b(55),pic(tun,(1.5,1.7),(1000,480))),(b(55)+HB,pic(MIR,(1.6,1.7),(1180,380))),(b(56),pic(lift)),(b(57),pic(BACK2,(1.,1.05))),(b(57)+HB,pic(drivecar)),(b(58),pic(PALM2,(1.,1.05))),(b(58)+HB,pic(HOLD_,(1.,1.05),(860,440),off=1.6))]
RUN=[(HOLD2,(1.,1.),(960,540)),(lamps(150,330),(1.,1.),(960,540)),(clasp('orange',6,1.5,.46,.47),(1.,1.),(960,540)),(MIR,(2.2,2.2),(900,380)),(ARMS2,(1.,1.),(960,540)),(palm,(1.2,1.2),(960,560))]
T+=[(b(59)+k*2*E8,pic(w,z,a,off=1.)) for k,(w,z,a) in enumerate(RUN[:3])]+[(b(60)+k*E8,pic(w,z,a,off=1.6)) for k,(w,z,a) in enumerate(RUN[3:])]+[(b(60)+HB,pic(BACK,(1.2,1.25),(960,440),L=(.35,1.02)))]
T+=[(b(61)-.15,pic(gold_wide,(1.,1.04),(1200,560))),(137.15,pic(gold_close,(1.,1.05))),(b(65)-.02,pic(counted(1))),(b(66)-.02,pic(counted(2))),(b(67)-.02,pic(counted(3))),(145.28,pic(window,(1.,1.06),(1000,430))),(148.0,pic(turned)),
 (b(70),pic(WALK,(1.,1.08),(960,480))),(b(71),pic(HOLD2,(1.,1.06),(860,440))),(b(72),pic(clasp('yellow',4.6),(1.,1.08),(880,640))),(b(72)+HB,pic(DANCE,(1.,1.05),off=1.)),(b(73),pic(ARMS2,(1.,1.06))),(b(73)+HB,pic(PALM,(1.,1.05),off=1.5)),
 (b(74),pic(HOLD_,(1.2,1.25),(860,440),off=2.2)),(b(74)+HB,pic(BACK,(1.,1.05),off=2.)),(b(75),pic(DANCE2,(1.,1.05))),(b(75)+HB,pic(clasp('red',7,1.7,.46,.47),(1.,1.06))),(b(76),pic(hum,(1.,1.05))),(b(77),pic(filled,(1.,1.06),(960,420)))]
Q=lambda w,z=1.,at=(960,540),off=1.:pic(w,(z,z*1.02),at,off=off)
T+=[(b(78),pic(headlit,(1.,1.06),(960,560))),(b(79),pic(steps_two)),(b(80),pic(relit,(1.12,1.0),(960,540))),(b(82),pic(under_sun,(1.,1.05),(960,560)))]
T+=[(b(81)+k*STEP,q) for k,q in enumerate((Q(HOLD2,off=2.),Q(MIR,1.6,(1180,380)),Q(clasp('orange',6)),Q(PALM2)))]
T+=[(b(83)+k*STEP,q) for k,q in enumerate((Q(ARMS,off=2.),Q(drivecar,off=.45),Q(DANCE,off=1.1),Q(palm,1.1)))]
T+=[(b(84)+k*STEP,q) for k,q in enumerate((Q(BACK2),Q(HER_,1.3,(800,420)),Q(HIM_,1.1),Q(clasp('blue',4.9),1.1,(880,640)),Q(HOLD_,off=1.6),Q(WALK),Q(lamps(190,440)),Q(lamps(330,640,540,1000),1.1)))]
T+=[(b(86),pic(two,(1.18,1.04),(960,590))),(b(88)+HB,pic(air(True),(1.35,1.0),(1000,560),(960,540),L=(0,.25)))]
T.sort(key=lambda x:x[0]); S=[x[0] for x in T]
LK=[(b(3),.7),(b(19),.8),(b(45),1.),(b(53),.8),(b(70),.9),(b(78),1.),(b(82),.7),(b(86),.8)]
class Cut(Cuts):
  def draw(s,f):
    n=f//2; t=n/12+.02; k=max(i for i,s in enumerate(S) if s<=t); e=S[k+1] if k+1<len(S) else END; l=t-S[k]; im=np.asarray(T[k][1](t,l/(e-S[k]),l),f32)
    for s in (b(1),b(3),b(19),b(53),b(61)-.15):                                  # a breath of radio snow between stations
        if 0<=t-s<.17: r=np.random.default_rng((8,n)); q=cv2.resize((r.random((H//4,W//4),dtype=f32)<.30).astype(f32),(W,H),interpolation=cv2.INTER_NEAREST); im=lay(im*.35+page(True)*.65,cv2.GaussianBlur(q,(0,0),.8)*.7,CHALK)
    return im
FILM=Cut(T)
def grade(im,f):
    t=f/24+.01; lk=max(a*np.exp(-(t-s)/1.1) if t>=s else a*np.exp(max(-9.,(t-s)/.2)) for s,a in LK); fl=max(.45*np.exp(-(t-b(45))*7)*(t>=b(45)),*(.85*ez((t-q+.7)/.7)*(t<q)+.85*np.exp(-max(0.,t-q)*7)*(t>=q) for q in (b(70),)),.6*ez((t-b(86)+.45)/.45)*(t<b(86))+.6*np.exp(-max(0.,t-b(86))*5)*(t>=b(86)))
    return film(im,f,lk*.8+.05,flash=float(fl))*(ez(t/.5)*(1-ez((t-195.0)/1.8)))
