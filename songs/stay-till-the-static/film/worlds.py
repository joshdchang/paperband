"""Every world in the fall, drawn in crayon. Each returns World(...) in its own 1920x1080 plus the door to the next one."""
from soundings.video.stage import *
from soundings.video.stage import Door as _Door
from soundings.video.crayon import *
from soundings.video.props import *
from soundings.video.engine import _gx,_gy
from film import scenes as SC
from film.scenes import hill,school,small,tunnel
SC.quiet()
class Door(_Door):
    """a round way in is drawn twice as wide here: the next picture shows its middle"""
    def __init__(s,x,y,w,ang=0.,mask=None): w=w*1.95 if mask is None else w; super().__init__(x,y,w,ang,disc(x,y,w*.295,3) if mask is None else mask)
def w_dial(t,l):
    K_=Z(); G=.42*np.exp(-((np.hypot(_gx-960,_gy-1230)-800)/170)**2)*(.8+.2*np.sin(t*3))
    for R0,n,L in ((620,70,34),(760,110,24),(900,90,40),(1030,150,22)):
        cv2.circle(K_,(960,1230),R0,.9,4,cv2.LINE_AA)
        for i in range(n): q=-1.25+2.5*i/(n-1); k=L*(1.9 if i%5==0 else 1); cv2.line(K_,(int(960+np.sin(q)*R0),int(1230-np.cos(q)*R0)),(int(960+np.sin(q)*(R0+k)),int(1230-np.cos(q)*(R0+k))),1.,4,cv2.LINE_AA)
    q=lerp(-.75,.0,ease(t/5.6))+.10*np.sin(t*2.1)*(1-ease(t/5.6))+.05*env('Radio',t)*np.sin(t*31); up=ease(t/1.8)
    return World(1,np.maximum(G,K_)*up,Door(960,755,250),ln=[('orange',line([(960+np.sin(q)*330,1230-np.cos(q)*330),(960+np.sin(q)*1180,1230-np.cos(q)*1180)],19))],bg=[('ox',np.clip(G*1.6,0,1)*up,.7)])
def w_drive(t,l):
    g,_=plate(4521,1.5+l*.8,1.08); o=sstep(.18,.42,blur(g,3)); rd=road(t*11,.4*np.sin(t*.5),hor=430,rng=slow(1),snow=.7); return World(0,g*.62*(1-o)+rd*o,Door(962,420,410,0,disc(962,420,120,3)*o))
@lru_cache(4)
def wood(seed,n,x0,h,c):
    g=canvas(); q=np.random.default_rng(seed)
    for i in range(n): sd=-1 if i%2 else 1; f=(i/n); d=1/(1.25-f); x=960+sd*(170+q.uniform(0,170)+f*170)*d*x0; put_tree(g,x,500+170*d*.62,h*d*q.uniform(.8,1.2),int(q.integers(9)),c)
    return g
def w_wood(t,l):
    sway=int(8*np.sin(t*.4)); T=1-wood(1,16,.62,220,0.); T=np.maximum(T*.40,np.roll(1-wood(2,16,1.1,430,0.),sway//2,1)*.62); T=np.maximum(T,np.roll(1-wood(7,8,1.55,760,0.),sway,1)*.95)
    P=full([(870,560),(1050,560),(1520,1080),(400,1080)]); T=np.maximum(T,.30*blur(P,5)*np.clip((_gy-520)/400,0,1)); cam=Cam((-8.6,1.95,.0),(3,1.05,0),1500); c=canvas(); car(c,cam,(0,0,.12*np.sin(t*1.7)),0,lw=5); m=solid(c,15)
    p,_=cam([(-1.55,.98,-.8),(-1.05,1.45,-.8),(-1.05,1.45,.8),(-1.55,.98,.8)]); x,y=p.mean(0); G=T*(1-m)+m*(1-c)*.9
    return World(1,G,Door(x,y,300,.0,full(p+np.sign(p-[x,y])*3)),wx=[('red',m*(c>.6),.95)],sn=snowfall(t,240,(3,7)))
def mirrorshape(k=1.): a=np.linspace(0,2*np.pi,120); q=lambda v,p:np.sign(v)*np.abs(v)**p; return full(np.c_[960+800*k*q(np.cos(a),.42),500+290*(1+(k-1)*2.4)*q(np.sin(a),.5)])
EYE=(448,578)
def w_mirror(t,l):
    g,_=plate(47560,2.6,2.15,cx=.555,cy=.50,gamma=1.1); m=mirrorshape(); F=mirrorshape(1.045); rd=road(t*11,.3,hor=930,rng=slow(1),snow=.7); return World(0,(rd*(1-F)+.03*F)*(1-m)+g*m,Door(*EYE,130))
@lru_cache(1)
def town():
    B_,L_=[],[]; P=[(330,330,.30),(700,205,.24),(1180,190,.24),(1600,320,.30),(200,640,.40),(1720,650,.40),(520,890,.46),(1400,900,.46),(960,560,.62)]
    for k,(x,y,s) in enumerate(P):
        g=small(6 if k==8 else k); M=np.float32([[s,0,x-W/2*s],[0,s,y-H/2*s]]); f=lambda a,v:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA,borderValue=v)
        body=(g<.5).astype(np.uint8); cv2.floodFill(body,None,(0,0),2); B_.append((f(g,1.),f((body!=2).astype(f32),0.))); L_.append(f(((g>.2)&(g<.42)).astype(f32),0.))
    return P,B_,L_
def w_town(t,l):
    P,BB,LL=town(); T=.04+.05*sstep(150,1000,_gy); wx=[]
    for k,((g,i),w) in enumerate(zip(BB,LL)):
        T=T*(1-i)+i*np.clip((1-g)*1.25,0,1)*.85; on=1. if k==8 else 1-ease((t-(b(11)+k*BAR/2))/.12); x,y,s=P[k]
        if on>0: wx+=[('orange',np.clip(glow(x,y,330*s)*.8,0,1)*on*(1-i),.30),('yellow',np.clip(cv2.dilate(w,np.ones((5,5)))*1.3,0,1)*on,1.)]
    return World(1,T,Door(960,560-.62*245,72),wx=wx,sn=snowfall(t,300,(2,6)))
def w_knob(t,l):
    g,_=plate(43374,2.0+np.clip(l+.6,0,4)*.55,1.08,gamma=.5,hi=94); g=thin(g,(470,120,900,1080),(1040,215,1300,320),(80,980,330,1080),(1130,1010,1340,1080),(1050,770,1240,910)); g=g+(1-g)*sstep(1660,1880,_gx); c=(1190,330); ln=[]
    for j,col in enumerate(('orange','red','yellow')):
        m=Z()
        for k in range(j,18,3):
            a=k*.349+t*.25; q=ease(l*1.3-k%4*.12)*(1+.25*env('Acoustic',t))
            if q>.02: m=np.maximum(m,line([(c[0]+np.cos(a)*230,c[1]+np.sin(a)*230),(c[0]+np.cos(a)*(230+q*(260+150*(k%2))),c[1]+np.sin(a)*(230+q*(260+150*(k%2))))],18))
        ln.append((col,m))
    return World(0,g,Door(*c,240,.5),ln=ln)
def w_spiral(t,l):
    r=np.hypot((_gx-960),(_gy-540)*1.12)+1e-3; a=np.arctan2(_gy-540,_gx-960); u=np.log(r/40)/.30; ph=np.modf((u-a)/(2*np.pi)+50)[0]; e=np.maximum(np.abs(ph-.12)<.012,np.abs(ph-.50)<.012).astype(f32); rd=sstep(.12,.15,ph)*sstep(.50,.47,ph); dash=((np.abs(ph-.31)<.011)&(np.sin(a*9*np.maximum(1,np.round(u/6.3)+1))>.0)).astype(f32)
    q=np.random.default_rng(4); g=canvas()
    for k in range(46):
        th=k*.92; R0=40*np.exp(.30*(th+2*np.pi*.78))
        if R0>1250: break
        put_tree(g,960+np.cos(th)*R0,540+np.sin(th)*R0/1.12,.42*R0,k%9,0.)
    G=np.maximum(np.maximum(e*.95,(1-rd)*(.16+.16*ph)),(1-g)*.95); return World(1,G,Door(960,540,240,1.1),ln=[('orange',dash)],sn=snowfall(t,160,(3,6)))
def w_palm(t,l):
    g,a=plate(45110,1.7+np.clip(l,-2,5)*.95,1.0); col=a[:,:1300]; y=int(np.argmax((col>.5).sum(1)>60)); xs=np.nonzero(col[min(y+300,H-1)]>.5)[0]; hx=float(xs.mean()) if len(xs) else 620.; hd=a*(_gx<1330)*sstep(y+800,y+640,_gy); L=.10+.18*env('Strings',t)
    return World(1,np.clip(g*1.1-.05,0,1)*a*.8,Door(hx,y+325,1160,.0,hd*.96),bg=[('red',halo(a,8),.93)],wx=[('pink',eat(a*(_gx>1330),.35+L,t,1),.95)])
def side(t,sp=760):
    g=canvas(); d=t*sp
    for layer,(s,y,h,c) in enumerate(((.28,800,340,.6),(.55,850,620,.36),(1.,930,980,.08))):
        gap=(210,330,640)[layer]; k0=int(d*s//gap)
        for k in range(k0-1,k0+int(W/gap)+3): q=np.random.default_rng(k*7+layer); put_tree(g,k*gap-d*s+q.uniform(0,gap*.6),y+q.uniform(-15,15),h*q.uniform(.75,1.15),int(q.integers(9)),c)
    return g
def w_car(t,l):
    g,a=plate(2390,10.0+np.clip(l,-1,4.4)*.8,1.12,cx=.44); s=side(t,520); L=.25+.3*env('Voices',t,3); e=eat(a,L,t,0); return World(0,s*(1-a)+g*a,Door(705,330,150),bg=[('deep',halo(a)*sstep(980,820,_gy),.86)],wx=[('pink',e*(_gy<640),.95),('yellow',eat(a,L+.1,t,2)*(_gy>690),.95)],ln=[('blue',contour(g*a+1-a,None,5,dx=12)*e)])
def w_hand(t,l):
    j=ease((l-1.6)/1.2); m=full(fivehand(W/2,H/2+120,1.35)); G=m*(.22+.45*glow(900,480,420)); y=Z(); o=Z()
    for c in ([(690,640),(820,560),(980,560),(1130,470)],[(700,720),(860,640),(1000,680),(1150,640)],[(800,560),(790,700),(850,850),(900,1070)],[(960,500),(985,640),(960,800),(985,960)]):
        k=curve(np.array(c,float)+[0,40]); G=G*(1-line(k,26)*m); y=np.maximum(y,line(k,7)*m)
    G=np.maximum(G,edge(m,2.5)); wx=[]
    if j>0: f=curve(np.array([(1125,760),(1290,520),(1345,380),(1400,395),(1395,480),(1300,700),(1140,900)],float),14); s=np.array([1125,800.]); wx=[('orange',full((f-s)*[j,j]+s),1.)]
    return World(1,G,Door(965,640,250,-.6),wx=wx,ln=[('yellow',y)],sn=snowfall(t,160,(2,5)))
def w_him(t,l):
    g,a=plate(134,2.5+np.clip(l,-2,5)*.5,1.0,cx=.56); hx,hy=SC.head(a); x=np.linspace(0,1,80); h=.2+1.2*env('Guide',t,5); L=.25+.35*env('Strings',t,3); ln=[('orange',ring(hx,hy,262,17))]
    for k,c in enumerate(('orange','yellow','pink')): ln.append((c,line(np.c_[hx+300+x*820,hy+70*(k-1)*(x+.4)+60*x*np.sin(x*15-t*7+k*.8)],16,None,ease(h*1.5-k*.2))))
    return World(0,g*.8*a+1-a,Door(hx,hy-5,700,.0,disc(hx,hy-5,205,3)),wx=[('red',eat(a,L,t,1)*(_gy>hy+230),.96)],ln=ln)
def w_school(t,l):
    g=school(1.); q=l-1.9*BAR; f=cv2.copyMakeBorder((g>.985).astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT,value=1); cv2.floodFill(f,None,(0,0),2); y=H*.60-150; s=full([(400,y-66),(1520,y-66),(1520,y+66),(400,y+66)]); G=np.clip((1-g)*1.15,0,.95)*(1-s)+edge(s,2.5)+s*.10; wx=[]; ln=[]
    if q>0:
        k=ease(q/.5); v=(_gx<W*ease((q-.2)/.9)).astype(f32); m=((g>.4)&(g<.5)).astype(f32); wx=[('orange',np.clip(blur(m*v,20)*1.3,0,.6)*(1-m),.4),('yellow',m*v,1.)]; ln=[('red',line([(420,y+22),(1500,y-20)],26,np.random.default_rng(4),k,8)),('orange',contour(g,None,4,amp=8,dx=-16,dy=-30)*v)]
    return World(1,G,Door(960,H*.6+172,290,.0,full([(848,H*.6+92),(1072,H*.6+92),(1072,H*.6+250),(848,H*.6+250)])),wx=wx,ln=ln,sn=snowfall(t,260,(2,6)))
def w_echo(t,l):
    c=lambda d:plate(939,3+l+d,1.05); g,a=c(0); ln=[]
    for d,x,col in ((-BAR*1.5,330,'pink'),(-BAR,220,'yellow'),(-BAR/2,110,'orange')): ln.append((col,contour(1-c(d)[1],None,4,amp=8,dx=x)*(1-a)))
    return World(0,1-a*(.92-.3*g),Door(960,330,425,.0,disc(960,330,125,3)*(1-a)),ln=ln)
def w_hill(t,l):
    cam=Cam((-1,3.0,-15),(9.5,4.6,3),1250); g,w,L=hill(None,cam,0,17); c=w.mean(0); wm=full((w-c)*1.6+c); (p,),(d,)=cam([(1.8+l*.32,max(0,(1.8+l*.32-4)*.33),-1.9)]); f=Z(); fig(f,*p,3.0*cam.f/d,l*6,1.); on=float(l>.6)
    return World(1,np.maximum((1-g)*.95,.16*sstep(500,1080,_gy)),Door(*c,170,.0,wm),wx=[('orange',np.clip(glow(*c,230),0,.9),.45),('yellow',wm,1.),('red',f*on,1.)],sn=snowfall(t,260,(2,6)))
FP=[(1650-k*k*2-k*95, 930-60*k+66*(-1)**k+k*k*1.2) for k in range(10)]
def sole(x,y,s,r): c,n=np.cos(r),np.sin(r); return full(SOLE*s@np.array([[c,n],[-n,c]])+[x,y])
def w_steps(t,l):
    G=ONE-.10*(np.sin(_gx/300+_gy/170)>.6)-.10*np.exp(-((np.modf((_gx*.35+_gy)/420)[0]-.5)/.05)**2); n=int(np.clip((t-79.6)/.39+1,0,10)); ln=[]
    for k in range(n): x,y=FP[k]; m=sole(x,y,.62+.045*k,-1.12+.03*k); G=G*(1-m*.97)
    if n>8: ln=[('orange',ring(*FP[9],190,15)*ease((t-83.0)/.4))]
    return World(0,G,Door(*FP[9],520,.35,sole(*FP[9],.62+.045*9,-1.12+.27)),ln=ln)
def w_lights(t,l):
    g=road(300,.3,hor=560); R_=lerp(40,95,ease(l/4)); d=lerp(70,150,ease(l/4)); wx=[]
    for s in (-1,1): wx+=[('orange',np.clip(glow(1010+s*d,570,R_*2.6),0,.9),.5),('yellow',disc(1010+s*d,570,R_*1.25,20),.97)]
    return World(1,(1-g)*.8,Door(1010,575,170),wx=wx,ln=[('white',disc(1010+s*d,570,R_*.6,6)) for s in (-1,1)],sn=snowfall(t,260,(2,6)))
def w_front(t,l):
    cam=Cam((6.6,1.05,.0),(0,.78,0),1500); g=canvas(); L=car(g,cam,(0,0,0),lerp(.55,.0,ease(l/2.5)),lw=6); k=1+2.6*ease((l-3.5)/5.2)**2; m=solid(g,15); wx=[]
    for x,y in L: wx+=[('orange',np.clip(glow(x,y,330*k)*1.3,0,1),.55),('yellow',np.clip(glow(x,y,220*k)*1.6,0,1),.93)]
    return World(1,m*np.clip(1.15-g,0.12,1)*.85,Door(*L[0],190),wx=wx,ln=[('white',disc(x,y,80*k**.6,8)) for x,y in L],sn=snowfall(t,220,(3,7)))
def w_clasp(t,l):
    g,a=plate(4624,2+l,1.05); L=.25+.35*env('Strings',t,3); e=eat(a,L,t,0); return World(0,g*a+1-a,Door(870,665,190,.5),bg=[('blue',halo(a),.95)],wx=[('yellow',e,.95)],ln=[('red',contour(g*a+1-a,None,5,dx=12)*e)])
def w_dance(t,l):
    g,a=plate(4636,1.0+l*1.15,1.05); return World(1,g*a*.85,Door(960,330,610,-.4,disc(960,330,180,3)*(1-a)),bg=[('orange',halo(a,8),.93)],wx=[('red',eat(a,.22+.3*env('Drums',t),t,1),.95)])
def w_hold(t,l):
    g,a=plate(42975,4+l*.9,1.08); return World(0,g*a+1-a,Door(850,500,170,.3),bg=[('ox',halo(a),.95)],wx=[('pink',eat(a,.22+.3*env('Strings',t,3),t,2),.95)])
def w_hum(t,l):
    g,a=plate(45110,4.6+np.clip(l,-1,5)*.28,1.0); mx,my=1070,850; r=np.hypot(_gx-mx,_gy-my); h=env('Guide',t,4); ln=[]
    for k,c in enumerate(('orange','yellow','red')): ln.append((c,((np.modf(r/330-t*.75+k/3+200)[0]<.055)).astype(f32)*(r<500+1500*h)*(1-a)))
    return World(1,g*a*.8,Door(mx+30,my-15,150),bg=[('deep',halo(a,8),.93)],ln=ln)
def w_tunnel(t,l):
    g=tunnel(t); vx=W/2+120*np.sin(t*1.3); c=canvas(); car(c,Cam((-7.5,2.4,0),(3,.9,0),1300),(.3*np.sin(t*3),.05*abs(np.sin(t*9)),.8*np.sin(t*2)),0,lw=5); m=solid(c,11); return World(1,(1-m)*.0+m*(1-c)*.95,Door(vx,430,150),bg=[('red',sstep(.25,.55,g)*(1-m),.95),('yellow',glow(vx,430,190),.9)],wx=[('yellow',m*(c>.6)*(_gy>480),.9)])
def w_rings(t,l):
    r=np.hypot(_gx-960,_gy-540); a=np.arctan2(_gy-540,_gx-960); K_=Z(); Y=Z()
    for i,R0 in enumerate((190,300,430,580,750,940,1080)):
        w=(1 if i%2 else -1)*t*(.55-.05*i); n=40+i*14; tick=((np.abs(r-R0-12)<(13+9*(i%3)))&(np.modf((a+w)/(2*np.pi)*n+100)[0]<.22)).astype(f32); q=np.maximum(tick,(np.abs(r-R0)<3).astype(f32)); 
        if i in(2,5): Y=np.maximum(Y,q)
        else: K_=np.maximum(K_,q)
    an=t*1.1; c=canvas(); car(c,Cam((0,1.0,-13),(0,.8,0),1300),(0,0,0),0,lw=5); m=solid(c,11); x,y=960+430*np.cos(an),540+430*np.sin(an); M=cv2.getRotationMatrix2D((960,600),-np.degrees(an)-90,.62); M[:,2]+=[x-960,y-600]; f=lambda z,v:cv2.warpAffine(z,M,(W,H),borderValue=v); mm=f(m,0.); cc=f(c,1.)
    return World(1,K_*(1-mm)*.9+mm*(1-cc),Door(960,540,260,.9),bg=[('ox',((r>R1)&(r<R1+60)).astype(f32),.9) for R1 in (505,865)],wx=[('red',mm*(cc>.6),1.)],ln=[('yellow',Y*(1-mm))])
def w_petals(t,l):
    p=1+.10*env('Acoustic',t)+.10*env('Strings',t); m=full(fivehand(960,520,1.0)); k=kal(m,7,t*.35,960,900,1/p); k2=kal(m,7,-t*.25+.45,960,930,.62/p); r=np.hypot(_gx-960,_gy-540)
    return World(0,1-k*.97*(.6+.4*(np.modf(r/90-t*.6+200)[0]<.7))-edge(k2,2.5)*(1-k),Door(960,540,230,-.8),bg=[('red',k2*halo(k,6),.95)],ln=[('orange',edge(k,3)*.9)])
def w_eyes(t,l):
    g,_=plate(47560,2.6,2.15,cx=.555,cy=.50,gamma=1.1); k=kal(g,6,t*.22,EYE[0],EYE[1]+470,1.0); r=np.hypot(_gx-960,_gy-540); return World(1,k*.9,Door(960,540,200,.7),wx=[('red',sstep(.45,.6,k)*sstep(560,600,r)*sstep(840,800,r),.9)])
SQ=np.array([(1190,690),(1420,690),(1530,905),(1110,905)],float)
def w_square(t,l):
    c=canvas(); q=ease((t-134.55)/1.3); car(c,Cam((3.6,2.4,-11.5),(3.6,.55,0),1500),(0,0,0),0,1.1*q,lw=4); dw=SC.doorway(Cam((3.6,2.4,-11.5),(3.6,.55,0),1500),(0,0,0),0,1.1*q) if q>.05 else Z(); m=solid(c,11); G=np.maximum(m*np.clip(c,.10,1)*.72,.10*sstep(480,1080,_gy)*(1-m)); return World(1,G,Door(*SQ.mean(0),440,.0,full(SQ)*(hole(ease((t-136.7)/2.3),t*.3,2)[0] if t>136.7 and t<152 else 0.)),wx=[('orange',np.clip(blur(full(SQ),70),0,.8)*q,.35),('yellow',full(SQ)*q,.97),('yellow',dw*q,1.)],sn=snowfall(t,230,(2,5),6))
def w_count(t,l):
    g,a=plate(134,2,1.0,cx=.42); hx,hy=SC.head(a); n=(t>=139.8)+(t>=142.0)+(t>=144.05); G=g*a*.95+edge(a,2)*.4
    for j in range(n): G=np.maximum(G,sole((590,365,500)[j],(965,865,610)[j],(.62,.60,.50)[j],-.22+.14*(-1)**j)*.95)
    return World(1,G,Door(330,430,190),wx=[('red',a*sstep(hy+238,hy+262,_gy),.95)],sn=snowfall(t,230,(2,5),6))
def w_her(t,l):
    g,a=plate(2390,11.3+np.clip(l,0,6)*.35,1.15,cx=.46); y=lerp(-30,1150,ease((t-145.55)/2.0)); f=ease((t-149.6)/2.7); pane=sstep(y-3,y+3,_gy); G=g*a*(1-.5*pane)+pane*.30; wx=[('yellow',a*sstep(715,735,_gy)*(1-pane),.95)]
    if f>0: wx+=[('orange',np.clip(glow(1900,600,2100*f)*1.7*f,0,1)*halo(a,8),.9),('yellow',np.clip(glow(1950,600,1500*f)*1.7*f,0,1)*halo(a,8),.9)]
    return World(1,G,Door(960,540,200),wx=wx,ln=[('white',(np.abs(_gy-y)<5).astype(f32))],sn=snowfall(t,230,(2,6),6))
def w_two(t,l):
    """the outermost world: everything happened in the space between them"""
    g,a=plate(4829,1.2+np.clip(l,0,9.5)*.8,1.25,cx=.37,cy=.5); sun=disc(960,560,262,3); h=halo(a,5); A=a*(_gx<960); B=a*(_gx>=960); L=np.clip((t-b(77)-1)/6,0,1)
    return World(0,1-a*(.95-.25*g),Door(960,560,900,.0,sun*(1-a)),bg=[('orange',sun*h,.96)],wx=[('red',eat(A,.30+.8*L,t,0),.96),('yellow',eat(B,.30+.8*L,t,2),.96)],ln=[('black',edge(a,3))])
IN=[(0,w_dial),(b(3),w_drive),(b(5),w_wood),(b(7),w_mirror),(b(10)+.35,w_town),(b(15)+.1,w_knob),(b(17)+.1,w_spiral),(b(19),w_palm),(b(21),w_car),(b(23),w_hand),(b(25),w_him),(b(27),w_school),(b(30),w_echo),(b(33),w_hill),(b(37)-.1,w_steps),(b(39)-.1,w_lights),(b(41),w_front),(b(45),w_clasp),(b(47),w_dance),(b(49),w_hold),(b(51),w_hum),(b(53),w_tunnel),(b(55),w_rings),(b(57),w_petals),(b(59),w_eyes),(b(61),w_square),(139.6,w_count),(145.2,w_her)]
OUT=[w_her,w_eyes,w_petals,w_hum,w_dance,w_clasp,w_echo,w_him,w_hand,w_palm,w_town,w_drive,w_two]; T_OUT=b(71)
