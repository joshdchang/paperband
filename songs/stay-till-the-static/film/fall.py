"""Film 3, The Fall: one unbroken move, in for 2:32 and back out in twelve beats. He liked the cuts better; its pictures live on in film.py."""
from paperband.video import song; song.use("first")
from film.worlds import *
from paperband.video.stage import ez
IT=[x[0] for x in IN]; HOP=BAR/2; HOLD={w_square:136.6,w_count:143.75}; T_END=T_OUT+12*HOP
FL=[(0,0),(b(17)+1,0),(b(19)-.3,.30),(b(19)+1,0),(b(24),0),(b(27)-.2,.34),(b(27)+1.2,0),(b(51),0),(b(53)-.2,.34),(b(53)+1,0),(b(58),0),(b(61)-.25,.72),(b(61)+.9,0),(b(71),0),(b(71)+.6,.12),(T_END-.5,.34),(T_END+1,0),(b(80),0),(181,1.02),(190,1.02)]
def flake(t): return float(np.interp(t,[x[0] for x in FL],[x[1] for x in FL]))
class Unbroken(Fall):
    def state(s,t):
        """(outer, inner, innermost, p): p=0 outer fills the frame, p=1 inner does"""
        if t<T_OUT:
            k=max(i for i,x in enumerate(IT) if x<=t+1e-6); g=lambda i:IN[i] if i<len(IN) else None; e=IT[k+1] if k+1<len(IN) else None
            if e is None: return IN[k],None,None,.10*(t-IT[k])/7,k
            h=HOLD.get(IN[k][1])                                                  # wait for the words, then rush
            if h: return IN[k],g(k+1),g(k+2),.07*ease((t-IT[k])/(h-IT[k])*.5)+.93*ez(np.clip((t-h)/(e-h),0,1),.12)+.035*np.clip((t-h)/(e-h),0,1),k
            return IN[k],g(k+1),g(k+2),ez((t-IT[k])/(e-IT[k])),k
        n=(t-T_OUT)/HOP
        if n<12: i=int(n); f=lambda j:(None if j<0 else (T_OUT+j*HOP if j else IT[-1],OUT[j])); return f(i+1),f(i),f(i-1),1-ez(n-i,.55),-i-1
        return (T_END,w_two),None,None,-.16*ease((t-T_END-4)/11),-13
    def cam(s,t):
        o,c,g,p,k=s.state(t); w=o[1](t,t-o[0]); D=w.door; r=D.w/W*np.exp(1j*D.ang); q=(complex(D.x,D.y)-r*C0)/(1-r); a=np.exp(-p*np.log(r)); s.p=p; return o,c,g,k,w,(a,q-a*q),q
    def draw(s,f):
        t=f/24+.01; o,c,g,k,w,A,_=s.cam(t); im=s.world(o,t,A,[c,g],w); fl=flake(t)
        if fl>0:
            n=False if t>=T_OUT else w.night if s.p<.5 or c is None else c[1](t,t-c[0]).night; hm,rim=hole(fl,t*.6,1,bias=None if t>T_END+1 else -.6*glow(960,540,470)); im=erase(im,page(bool(n)),hm,rim,np.random.default_rng((5,f//2)),CHALK if n else (.2,.18,.22))
        return im.astype(f32)
    def glide(s,f): return super().glide(f) or (0j,0j)          # a new picture is drawn, never held
FILM=Unbroken(IN,render)
def grade(im,f):
    t=f/24+.01; lk=max([a*np.exp(-(t-s)/1.1) if t>=s else a*np.exp(max(-9.,(t-s)/.2)) for s,a in ((b(3),.7),(b(19),.6),(b(45),.8),(b(53),.8),(b(71),1.),(T_END,.8))]); fl=max([.45*np.exp(-(t-s)*7) for s in (b(3),b(45)) if t>=s-.01]+[.85*ease((t-151.7)/.8)*(t<T_OUT),.85*np.exp(-max(0.,t-T_OUT)*7)*(t>=T_OUT)])
    x=film(im,f,lk*.8+.05,flash=float(fl)); return x*(ease(t/.6)*(1-ease((t-180.3)/1.6)))
