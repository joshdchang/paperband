# Making it

## The folder

`film/film.py` is the film: its idea, look, pictures, `FILM`, and `grade`. Split it
when it gets long (`from film.pictures import *`). The plumbing is `~/soundings/paperband/video/`.
`song.json` and `env.npz` come from `paperband film listen`. Shared between films: paper and wax
textures and fonts in `~/soundings/banks/video`, the model that cuts people out in `~/soundings/models`.

## Notation

Pictures are 1920×1080 float arrays, 0 to 1. Masks are 0 or 1 with soft edges.
Twelve drawings a second, shown twice; the camera still glides at 24.

```python
b(33)                      # when bar 33 starts          env('lead',t)    # 0..1, a player's name in out/song.png
start('c1')                # when that section begins    said('static',2) # when that word is sung for the third time
def w_moon(t,l):           # t: song time, l: seconds since this picture arrived
    m=disc(1400,300,180)
    return World(1,.8*m,Door(1400,300,300),ln=[('orange',ring(1400,300,230,14))])
FILM=Fall([(0,w_moon),(b(5),w_road)],LOOK,hold={w_moon:6.2},erase=[(0,0),(b(5)-.3,.4),(b(5)+1,0)])
FILM=Cuts([(0,pic(w_moon)),(b(5),pic(w_road,(1.,1.2)))])   # or any s(t,u,l) -> a finished colour picture
```

- `World(night,g,door,bg,wx,ln,sn)`: dark paper with chalk, or light with pencil;
  colour under it, colour over it, fat lines, snow.
- `pic(world,(z0,z1),at,to,L=(0,.4),keep=(x,y,r))`: a world as a shot, with a slow zoom and the
  static taking its share. `halves(A,B)`: two shots with a torn seam. `who('her',t0,…)`: a traced
  person as a world. `snowfall`, `line`, `solid` for snow, lines and the shape a drawing fills.
- `Door(x,y,w,ang,mask)`: where the next picture sits. No mask: a circle. With a
  mask, `w*9/16` must cover its height, or its edges show mirrored copies.
- `hold`: wait for the word, then rush in. `out=[inner…outer], t_out=…` pulls back
  through pictures one per half bar.
- `plate('her',t)` → grey and person mask of a traced clip. `eat(mask,share,t)`
  gives drifting patches, `halo(mask)` room round a figure, `kal` a kaleidoscope.
- `paperband.video.props`: a car, trees, road, walker, hand and footprint as examples of
  drawing in code, with a small 3-D camera.
- `FILM.jumps()` is the camera's largest step in one frame, in doublings. Over
  about 0.5 looks like a cut.

Another structure, or a mixture of both, is a small class with the same two
methods. Write it in the film.

## Real movement

Search [mixkit.co](https://mixkit.co/free-stock-video/) for the *motion* (a head
turning, hands meeting, a walk from behind), plain backgrounds, bodies apart.

**Licences differ clip by clip.** Run `paperband film licence ID …` before using one. Only
`videoFree` goes in a film; `videoRestricted` never does, not even traced;
`UNKNOWN` counts as no. Write ids and the date in `NOTES.md`, and tell him to read
the licence himself before a release. Never trace someone else's music video, or
make a film of a real, known person. No invented act by a recognisable person, no
sexual content.

`paperband film clip her FILE --person --crop .1 0 .86` traces it; open `film/plates/her.jpg`.
Dark or washed-out faces: `PLATE['her']=dict(gamma=.55,hi=80)`. Lettering and logos
in clips: blank them with `thin(grey,(x0,y0,x1,y1))`. A phone or bag that doesn't
belong: draw over it or pick another clip.

## What breaks

| You see | Because | Do |
| --- | --- | --- |
| encode shorter than the song | one frame missing; ffmpeg stops there | `check`, then `render` again |
| a file that won't open | it is still being written | wait for `encode`'s `ok` lines |
| solid colour where rings should be | `np.modf` of a negative number is negative | add a large whole number first |
| mirrored heads or houses at an edge | the next picture is smaller than its opening | a wider `Door`, or centre it |
| dust or static hides the best picture | clouds land anywhere, often dead centre | `hole(..., bias=-.6*glow(cx,cy,470))` keeps a place clear |
| every second frame smeared at the edges | an in-between frame shrunk while pulling back | draw it instead (`draw.two` does). Look at neighbouring frames, not only even ones |
| chevrons in the wax | a texture folded back at its edge | textures must tile (`crayon._w`) |
| a mark appears and nobody sees it | the camera had moved, or a figure covers it | peek at that exact second; `hold` |
| an "open" thing that looks stuck on | nothing drawn behind it | draw what opening it reveals |
| NameError on `_gx` | `import *` skips underscores | `from paperband.video.engine import _gx,_gy` |
| random read errors in workers | one `.npz` handle shared between processes | load it into a dict first |
| colour pulsing unpleasantly | texture or hue changing on every frame | six redraws a second, three hues |
| very slow pixels | numpy over two million pixels, many times | one numba loop, as in `kern.py` |

The machine is shared: at most 10 workers, always `nice`d. Look tests and peeks
finish in about a minute; anything longer runs in the background.

A film's code, `song.json` and `env.npz` are committed with its song: name the files, never
`git add -A`. `film/out/`, `film/plates/`, `film/ref/` and the sound stay out of git: frames alone
are 3 to 4 GB. When a film is settled, its `film/out/frames` can go; the rest can draw it again.

## When something is missing

`paperband film setup` makes the paper and wax again and names anything else that is gone.
`~/soundings/banks/README.md` says where the fonts and `models/rvm.onnx` come from. A missing
Python library: `cd ~/soundings && uv sync --extra listen --extra video --extra test`.
