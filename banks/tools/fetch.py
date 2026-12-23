"""Download chosen files from a GitHub repository without cloning it.

    gh api "repos/<owner>/<repo>/git/trees/HEAD?recursive=1" \
        -q '(.truncated|tostring), (.tree[]|select(.type=="blob")|"\(.size)\t\(.path)")' > <owner>__<repo>.txt
    python -I banks/tools/fetch.py <owner>__<repo>.txt '<regex on path>' <downloads>/<instrument>

Files are checked against the size GitHub lists. 4 downloads at a time.
"""
import sys,re,urllib.parse,urllib.request,pathlib,concurrent.futures as cf
tf,rx,dest=sys.argv[1:4]; repo=pathlib.Path(tf).stem.replace('__','/',1)
rows=[l.rstrip('\n').split('\t') for l in open(tf)][1:]
rows=[(int(s),p) for s,p in rows if re.search(rx,p)]
d=pathlib.Path(dest); d.mkdir(parents=True,exist_ok=True)
def g(r):
    s,p=r; o=d/p.replace('/','__')
    if o.exists() and o.stat().st_size==s: return 0
    for k in range(4):
        try:
            b=urllib.request.urlopen('https://raw.githubusercontent.com/%s/HEAD/%s'%(repo,urllib.parse.quote(p)),timeout=60).read()
            if len(b)!=s: raise IOError((len(b),s))
            o.write_bytes(b); return s
        except Exception as e: err=e
    print('FAIL',p,err); return 0
with cf.ThreadPoolExecutor(4) as ex: t=sum(ex.map(g,rows))
print(repo,rx,len(rows),'files',round(t/1e6,1),'MB fetched')
