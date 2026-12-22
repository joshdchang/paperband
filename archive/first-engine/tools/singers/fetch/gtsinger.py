"""Pull a bounded sample of GTSinger: singing only, json + wav."""
import json,random,urllib.request,urllib.parse,os,time
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
R='/home/t3code/Music/Soundings/'
d=json.load(open(R+'lab/singers/tree.json')); rng=random.Random(1)
want=[]
for lang,files in d.items():
    size=dict(files); by=defaultdict(list)
    for p in size:
        if p.endswith('.wav') and 'Speech' not in p: by[p.split('/')[1]].append(p)
    cap=(850e6 if lang=='English' else 240e6)
    for s,L in by.items():
        g=defaultdict(list)
        for p in L: g[p.rsplit('/',1)[0]].append(p)   # whole takes, so phrases stay in order
        # plain takes first, then technique takes of every kind
        k=list(g); rng.shuffle(k); plain=[x for x in k if 'Control' in x]; tech=[x for x in k if 'Control' not in x]
        order=[x for pair in zip(plain,tech) for x in pair]+plain[len(tech):]+tech[len(plain):]
        tot=0
        for x in order:
            z=sum(size[p] for p in g[x])
            if tot+z>cap: continue
            tot+=z; want+=sorted(g[x])
        print(s,round(tot/1e6),flush=True)
json.dump(want,open(R+'lab/singers/want.json','w'))
def get(p):
    for q in (p[:-4]+'.json',p):
        o=R+'assets/gtsinger/x/'+q
        if os.path.exists(o): continue
        os.makedirs(os.path.dirname(o),exist_ok=True)
        for k in range(6):
            try:
                b=urllib.request.urlopen('https://huggingface.co/datasets/AaronZ345/GTSinger/resolve/main/'+urllib.parse.quote(q),timeout=60).read()
                open(o+'.part','wb').write(b); os.replace(o+'.part',o); break
            except Exception:
                time.sleep(5*2**k)
        else: print('failed',q,flush=True)
rng.shuffle(want)
with ThreadPoolExecutor(6) as ex:
    for i,_ in enumerate(ex.map(get,want)):
        if i%300==0: print(i,len(want),flush=True)
