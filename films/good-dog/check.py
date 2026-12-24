"""Two faults you only see in the finished film.   ./blend.sh check.py  -> frames where the camera looks past the end of what was drawn;   python check.py pops  -> drawings unlike both their neighbours (mostly blinks: look at them)"""
import sys
if sys.argv[1:] == ["pops"]:
    import cv2, numpy as np
    from multiprocessing import Pool
    def rd(i): return cv2.resize(cv2.imread(f'out/film/{i:05d}.jpg',cv2.IMREAD_REDUCED_COLOR_4),(240,135),interpolation=cv2.INTER_AREA).astype(np.float32)
    if __name__ == '__main__':
        cv2.setNumThreads(1)
        with Pool(6) as p: F=np.stack(p.map(rd,range(2002),40))
        out=[]
        for g in (1,2,4):
            for i in range(g,2002-g):
                a,b,c=F[i-g],F[i],F[i+g]; bl=lambda x: x.reshape(27,5,48,5,3).mean((1,3)); ab=np.abs(bl(b)-bl((a+c)/2)).max(-1); ac=np.abs(bl(a)-bl(c)).max(-1); s=np.clip(ab-1.2*ac-10,0,None); out.append((float(np.sort(s.ravel())[-6:].mean()),g,i,np.unravel_index(s.argmax(),s.shape)))
        out.sort(key=lambda q:-q[0]); seen=[]
        for v,g,i,p in out:
            if all(abs(i-j)>5 for j in seen): seen.append(i); print(i,'gap',g,round(v,1),'at',p[1]*40,p[0]*40)
            if len(seen)>=30: break
else:
    import film as F, world as w, numpy as np
    bad={}
    for T in range(F.END):
        name,a,b=next(s for s in F.SEGS if s[1]<=T<s[2]); f=T-a
        if name in("dark","up"): continue
        if name=="finale": g,u=F.held(f)
        else: g=u=f
        c=F.camera(name,u); s=F.shot(name,int(g)); r=s[3]; hw=c[2]/2; hh=hw*F.H/F.W; i=F.LEVEL[name]
        L=r[0]-(c[0]-hw); R=(c[0]+hw)-r[1]
        top=min(c[1]+hh,(w.EDGE[i]+.16) if i else F.TOP)-min(r[3],F.TOP if i==0 else 99); bot=r[2]-max(c[1]-hh,w.EDGE[i+1]-.1 if i<6 else -9)
        for k,v in dict(left=L,right=R,top=top,bottom=bot).items():
            if v>.004: bad.setdefault((name,s[0],s[1],k),[]).append((f,round(float(v),3)))
    for k,v in bad.items(): print(k,len(v),'worst',max(v,key=lambda q:q[1]),'first',v[0],'last',v[-1])
