"""Write the listening page: players, words that light up in time, and ratings."""

import base64
import json
import subprocess
from pathlib import Path
from . import songs, songs2

ROOT = Path(__file__).resolve().parents[2]
OUT = Path("/home/t3code/sapien-core/.local/t3-artifacts/soundings")

HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Soundings · __TITLE__</title>
<style>
:root{--bg:#14171a;--card:#1d2226;--ink:#e9e6df;--dim:#8d949b;--line:#2c3339;--hot:#f2b36b;--cool:#7fb6c9}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Georgia,'Iowan Old Style',serif}
main{max-width:760px;margin:0 auto;padding:44px 20px 120px}
h1{font-size:34px;font-weight:400;margin:0 0 6px;letter-spacing:.2px}
h2{font-size:24px;font-weight:400;margin:0}
p.lede{color:var(--dim);margin:0 0 30px;max-width:620px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px 22px 18px;margin:0 0 22px}
.num{color:var(--hot);font:600 12px/1 system-ui,sans-serif;letter-spacing:1.6px;text-transform:uppercase;margin-bottom:8px}
.idea{color:var(--dim);font-size:15px;margin:6px 0 14px}
audio{width:100%;height:38px;margin:2px 0 14px}
.words{font-size:21px;line-height:1.5;min-height:1em}
.words div{margin:0 0 2px}
.words span{color:#6f767d;transition:color .12s}
.words span.on{color:var(--ink)}.words span.now{color:var(--hot)}
.chord{font:600 13px/1 ui-monospace,Menlo,monospace;color:var(--cool);height:16px;margin:0 0 10px}
.rate{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:16px 0 0;font:14px system-ui,sans-serif}
.rate button{background:transparent;color:var(--dim);border:1px solid var(--line);border-radius:999px;padding:7px 13px;font:inherit;cursor:pointer}
.rate button.sel{background:var(--hot);border-color:var(--hot);color:#1b1307;font-weight:600}
textarea{width:100%;margin-top:12px;background:#15191c;border:1px solid var(--line);border-radius:9px;color:var(--ink);font:15px/1.4 system-ui,sans-serif;padding:9px 11px;min-height:44px;resize:vertical}
.bar{position:fixed;left:0;right:0;bottom:0;background:#0f1214ee;border-top:1px solid var(--line);padding:12px 20px;display:flex;justify-content:center;gap:14px;align-items:center;font:14px system-ui,sans-serif;color:var(--dim)}
.bar button{background:var(--hot);border:0;border-radius:9px;padding:10px 18px;font:600 14px system-ui,sans-serif;color:#1b1307;cursor:pointer}
.ab{display:grid;grid-template-columns:1fr 1fr;gap:14px}.ab div{font:13px system-ui,sans-serif;color:var(--dim)}
@media(max-width:560px){.ab{grid-template-columns:1fr}.words{font-size:19px}h1{font-size:28px}}
</style></head><body><main>
<h1>__TITLE__</h1>
<p class="lede">__LEDE__</p>
<div id="list"></div>
__ALSO__</main>
<div class="bar"><span id="count"></span><button id="copy">Copy my ratings</button></div>
<script>
const DATA=__DATA__;
const store=JSON.parse(localStorage.getItem('__KEY__')||'{}');
const save=()=>{localStorage.setItem('__KEY__',JSON.stringify(store));tally()};
const LABELS=['Nothing','Fine','Something there','Want it again','Chills'];
const list=document.getElementById('list');
DATA.forEach((d,i)=>{
  const c=document.createElement('div');c.className='card';
  c.innerHTML=`<div class="num">${d.lines.length?'Sketch':'Version'} ${i+1}</div><h2>${d.title}</h2><p class="idea">${d.idea}</p>
  <audio controls preload="none" src="${d.src}"></audio><div class="chord"></div><div class="words"></div>
  <div class="rate" data-k="${d.slug}"></div><textarea data-k="${d.slug}" placeholder="Which moment, if any?"></textarea>`;
  const w=c.querySelector('.words'),spans=[];
  d.lines.forEach(line=>{const div=document.createElement('div');
    line.forEach(([t,s])=>{const sp=document.createElement('span');const join=s.endsWith('-');
      sp.textContent=s.endsWith('--')?s.slice(0,-1):join?s.slice(0,-1):s+' ';sp.dataset.t=t;div.appendChild(sp);spans.push(sp)});w.appendChild(div)});
  const a=c.querySelector('audio'),ch=c.querySelector('.chord');
  const tick=()=>{const t=a.currentTime+0.03;let last=null;
    spans.forEach(sp=>{const on=t>=+sp.dataset.t;sp.classList.toggle('on',on);sp.classList.remove('now');if(on)last=sp});
    if(last&&!a.paused)last.classList.add('now');
    let name='';d.chords.forEach(([ct,n])=>{if(t>=ct)name=n});ch.textContent=a.currentTime>0?name+(d.capo?'   capo '+d.capo:''):'';
    if(!a.paused)requestAnimationFrame(tick)};
  a.addEventListener('play',()=>{document.querySelectorAll('audio').forEach(o=>{if(o!==a)o.pause()});tick()});
  a.addEventListener('seeked',tick);a.addEventListener('ended',()=>spans.forEach(sp=>sp.classList.remove('now')));
  list.appendChild(c)});
document.querySelectorAll('.rate').forEach(r=>{const k=r.dataset.k;
  const labels=k==='held'?['Yes','No difference','Worse']:LABELS;
  labels.forEach((l,j)=>{const b=document.createElement('button');b.textContent=k==='held'?l:(j+1)+' · '+l;
    if(store[k]&&store[k].r===j+1)b.classList.add('sel');
    b.onclick=()=>{store[k]=store[k]||{};store[k].r=j+1;store[k].l=l;r.querySelectorAll('button').forEach(x=>x.classList.remove('sel'));b.classList.add('sel');save()};
    r.appendChild(b)})});
document.querySelectorAll('textarea').forEach(t=>{const k=t.dataset.k;t.value=(store[k]&&store[k].n)||'';
  t.oninput=()=>{store[k]=store[k]||{};store[k].n=t.value;save()}});
function tally(){const n=DATA.filter(d=>store[d.slug]&&store[d.slug].r).length;document.getElementById('count').textContent=n+' of '+DATA.length+' rated'}
tally();
document.getElementById('copy').onclick=async e=>{
  const rows=DATA.map(d=>{const s=store[d.slug]||{};return `${d.title}: ${s.r?s.r+'/5 ('+s.l+')':'not rated'}${s.n?' — '+s.n:''}`});
  if(document.querySelector('[data-k=held]')){const h=store.held||{};rows.push(`Cold Enough held back: ${h.l||'not rated'}${h.n?' — '+h.n:''}`)}
  const text=rows.join('\n');try{await navigator.clipboard.writeText(text);e.target.textContent='Copied — paste it to me'}catch(x){prompt('Copy this:',text)}};
</script></body></html>
"""


COLD = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Soundings · Cold Enough held back</title>
<style>
:root{--bg:#14171a;--card:#1d2226;--ink:#e9e6df;--dim:#8d949b;--line:#2c3339;--hot:#f2b36b;--cool:#7fb6c9}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Georgia,'Iowan Old Style',serif}
main{max-width:760px;margin:0 auto;padding:44px 20px 120px}
h1{font-size:34px;font-weight:400;margin:0 0 6px;letter-spacing:.2px}
h2{font-size:24px;font-weight:400;margin:0}
p.lede{color:var(--dim);margin:0 0 30px;max-width:620px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px 22px 18px;margin:0 0 22px}
.num{color:var(--hot);font:600 12px/1 system-ui,sans-serif;letter-spacing:1.6px;text-transform:uppercase;margin-bottom:8px}
.idea{color:var(--dim);font-size:15px;margin:6px 0 14px}
audio{width:100%;height:38px;margin:2px 0 14px}
.words{font-size:21px;line-height:1.5;min-height:1em}
.words div{margin:0 0 2px}
.words span{color:#6f767d;transition:color .12s}
.words span.on{color:var(--ink)}.words span.now{color:var(--hot)}
.chord{font:600 13px/1 ui-monospace,Menlo,monospace;color:var(--cool);height:16px;margin:0 0 10px}
.rate{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:16px 0 0;font:14px system-ui,sans-serif}
.rate button{background:transparent;color:var(--dim);border:1px solid var(--line);border-radius:999px;padding:7px 13px;font:inherit;cursor:pointer}
.rate button.sel{background:var(--hot);border-color:var(--hot);color:#1b1307;font-weight:600}
textarea{width:100%;margin-top:12px;background:#15191c;border:1px solid var(--line);border-radius:9px;color:var(--ink);font:15px/1.4 system-ui,sans-serif;padding:9px 11px;min-height:44px;resize:vertical}
.bar{position:fixed;left:0;right:0;bottom:0;background:#0f1214ee;border-top:1px solid var(--line);padding:12px 20px;display:flex;justify-content:center;gap:14px;align-items:center;font:14px system-ui,sans-serif;color:var(--dim)}
.bar button{background:var(--hot);border:0;border-radius:9px;padding:10px 18px;font:600 14px system-ui,sans-serif;color:#1b1307;cursor:pointer}
.ab{display:grid;grid-template-columns:1fr 1fr;gap:14px}.ab div{font:13px system-ui,sans-serif;color:var(--dim)}
@media(max-width:560px){.ab{grid-template-columns:1fr}.words{font-size:19px}h1{font-size:28px}}
</style></head><body><main>
<h1>Cold Enough</h1><p class="lede">One change only: who is allowed to play, and when.</p>
<div class="card"><div class="num">Same song, different patience</div><h2>Cold Enough, with the band made to wait</h2>
<p class="idea">Nothing was replayed. The first verse is guitar alone, the first hook has bass and a soft kick but no kit, and the full band only arrives at the second hook.</p>
<div class="ab"><div>Band held back<audio controls preload="none" src="__HELD__"></audio></div><div>As delivered<audio controls preload="none" src="__ORIG__"></audio></div></div>
<p class="idea">Mark your answer on the <a style="color:var(--cool)" href="hooks.html">hooks page</a>.</p></div>
</main></body></html>
"""


def uri(path):
    return "data:audio/mpeg;base64," + base64.b64encode(Path(path).read_bytes()).decode()


ALSO = r"""<div class="card"><div class="num">Also</div><h2>Cold Enough, with the band made to wait</h2><p class="idea">The same recording with the band held back until the second hook, next to the version you heard. <a style="color:var(--cool)" href="cold-enough-held-back.html">Open the comparison</a>, then mark it here.</p><div class="rate" data-k="held"><span>Better held back?</span></div><textarea data-k="held" placeholder="Anything you noticed"></textarea></div>
"""
LEDE1 = "Each is about half a minute: one guitar, and a piano playing the tune at singing pitch. The words light up as the piano plays them, so sing along in your head. Rate each on one thing only: did it get to you?"
LEDE2 = "Five new ones and a ruler. Same form as before: one guitar, a piano on the tune, words lighting up in time. The last card is a hook you already love, played this same way, so we learn whether the form itself can carry feeling."

LEDE3 = "The same fifteen seconds of Feels Like each time. Only who carries the tune and who plays behind it changes. Rate each the same way: did it get to you? The point is to find which ingredient lets the feeling through, so the sketches of new songs can use it."

LEDE4 = "The same fifteen seconds of Feels Like again. The first one is the version you gave 5. The rest use a rebuilt voice: it breathes in before a phrase, its tone gets brighter as it pushes, and its mouth opens from a hum toward an ah when the line gets loud. Rate each the same way."
LEDE5 = "No piano this time. Each sketch three ways: my original hand-set playing, the learned playing you found more real but scratchy, and the learned playing with a firmer touch. Rate how real and how pleasant the guitar sounds."

LEDE6 = "The same fifteen seconds, the same band, the same phrasing every time. Only the sound carrying the tune changes, and none of them is trying to pass for a person. Rate on one thing: is it pretty, and does it carry the melody?"

LEDE7 = "Your favourite first, then five steps from it: the swell with more edge, and the hum given a second voice two different ways. Same fifteen seconds, same band, same phrasing."

LEDE8 = "Version 6 first, then seven answers to less whiny amp, more texture. The two hums and the harmony stay the same throughout; only the guitar part under them changes. Same fifteen seconds, same band, same phrasing."

LEDE9 = "Your ratings said the edge is worth a point, and that ringing strings and the halo each add something. So: the full edge with only its peak tamed, then those two textures added back. Hums unchanged."

LEDE10 = "Version 6 first, then six ideas that are different in kind, not degree. Some of these will be wrong. Tell me which ones point somewhere, even if the execution is rough. Same fifteen seconds, band and phrasing."


def write(name, title, key, lede, sketches, also, folder="build/sketch"):
    data = []
    for sk in sketches:
        d = sk if isinstance(sk, dict) else json.loads((ROOT / folder / (sk.slug + ".json")).read_text())
        d["src"] = uri(ROOT / folder / (d["slug"] + ".mp3"))
        data.append(d)
    page = HTML.replace("__DATA__", json.dumps(data)).replace("__TITLE__", title).replace("__KEY__", key)
    (OUT / name).write_text(page.replace("__LEDE__", lede).replace("__ALSO__", also))
    print(OUT / name, (OUT / name).stat().st_size // 1000, "kB")


def main():
    # The Kraken server only serves .html, so the audio travels inside the page.
    OUT.mkdir(parents=True, exist_ok=True)
    write("hooks.html", "Six hooks", "soundings-hooks-1", LEDE1, songs.SKETCHES, ALSO)
    write("hooks-2.html", "Hooks, second batch", "soundings-hooks-2", LEDE2, songs2.SKETCHES, "")
    bold = ROOT / "build/ladder/bold.json"
    if bold.exists():
        write("bolder.html", "Six bolder textures", "soundings-bold-1", LEDE10, json.loads(bold.read_text()), "", "build/ladder")
    peak = ROOT / "build/ladder/peak.json"
    if peak.exists():
        write("edge-kept.html", "Edge kept, peak tamed", "soundings-peak-1", LEDE9, json.loads(peak.read_text()), "", "build/ladder")
    texture = ROOT / "build/ladder/texture.json"
    if texture.exists():
        write("texture.html", "Less amp, more texture", "soundings-texture-1", LEDE8, json.loads(texture.read_text()), "", "build/ladder")
    edge = ROOT / "build/ladder/edge.json"
    if edge.exists():
        write("hum-and-swell.html", "Hum and swell, pushed", "soundings-edge-1", LEDE7, json.loads(edge.read_text()), "", "build/ladder")
    pretty = ROOT / "build/ladder/pretty.json"
    if pretty.exists():
        write("pretty-carriers.html", "Six ways to carry the tune", "soundings-pretty-1", LEDE6, json.loads(pretty.read_text()), "", "build/ladder")
    second = ROOT / "build/ladder/ladder2.json"
    if second.exists():
        write("the-voice.html", "The new voice", "soundings-voice-2", LEDE4, json.loads(second.read_text()), "", "build/ladder")
    touch = ROOT / "build/touch/touch.json"
    if touch.exists():
        write("guitar-touch.html", "Guitar alone, three ways", "soundings-touch-1", LEDE5, json.loads(touch.read_text()), "", "build/touch")
    ladder = ROOT / "build/ladder/ladder.json"
    if ladder.exists():
        write("one-hook-seven-ways.html", "One hook, seven ways", "soundings-ladder-1", LEDE3, json.loads(ladder.read_text()), "", "build/ladder")
    held = ROOT / "build/held/cold-enough-held-back-160.mp3"
    orig = ROOT / "build/held/cold-enough-delivered-160.mp3"
    for src, dst in ((ROOT / "build/held/cold-enough-held-back.wav", held), ("/home/t3code/Downloads/Cold-Enough/Instrumental.flac", orig)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-b:a", "160k", str(dst)], check=True)
    (OUT / "cold-enough-held-back.html").write_text(COLD.replace("__HELD__", uri(held)).replace("__ORIG__", uri(orig)))


if __name__ == "__main__":
    main()
