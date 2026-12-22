import json,sys,urllib.request,re,urllib.parse
out={}
for lang in sys.argv[1:]:
    url=f"https://huggingface.co/api/datasets/AaronZ345/GTSinger/tree/main/{lang}?recursive=true&limit=1000"
    L=[]
    while url:
        r=urllib.request.urlopen(url,timeout=60); L+=json.load(r)
        m=re.search(r'<([^>]+)>; rel="next"',r.headers.get('Link') or ''); url=m and m.group(1)
    out[lang]=[(x['path'],x['size']) for x in L if x['type']=='file']
    from collections import Counter
    c=Counter();s=Counter()
    for p,z in out[lang]:
        k=(p.split('/')[1],); c[k]+=p.endswith('.wav') and 'Speech' not in p; s[k]+=z*('Speech' not in p)
    print(lang,{k[0]:(c[k],s[k]//10**6) for k in c},flush=True)
json.dump(out,open('/home/t3code/Music/Soundings/lab/singers/tree.json','w'))
