"""The first chorus alone, sung several ways, for `soundings audition singing 24 14 build/try/v-*.wav`."""
import sys
import soundfile as sf
from soundings.sound import put, silence
from song import voice
from song.score import SCORE as s, TUNE
WAYS = dict(b={}, c=dict(his=False), d=dict(down=0), e=dict(dark=.5, air=.4, much=.7))
rows = [r for k, r in TUNE if k == "c1"]
out = silence(s.N); a, y = voice.person("c1", rows, **WAYS[sys.argv[1]]); put(out, y, a); sf.write(f"build/try/v-{sys.argv[1]}.wav", out, 48000)
