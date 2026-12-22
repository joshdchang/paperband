"""Words, stresses and sung rhythm. The first consonant leads each written vowel."""
from .score import Note

LEX = """
from F R AH M
the DH AH
pas P AE S
sen AH N
ger JH ER
side S AY D
i AY
can K AH N
see S IY
my M AY
kitch K IH CH
en AH N
light L AY T
swing S W IH NG
a AH
lit L IH
tle T AH L
to T AH
left L EH F T
and AH N
out AW T
of AH V
sight S AY T
you Y UW
let L EH T
blink B L IH NG
er K ER
run R AH N
for F ER
half HH AE F
mile M AY L
know N OW
short SH AO R T
cut K AH T
it IH T
takes T EY K S
all AO L
night N AY T
sleep S L IY P
if IH F
like L AY K
so S OW
close K L OW Z
eyes AY Z
i've AY V
nev N EH
er2 ER
been B IH N
less L EH S
tired T AY ER D
in IH N
life L AY F
there's DH EH R Z
row R OW
hous HH AW
es Z IH Z
at AE T
old OW L D
drive D R AY V
some S AH M
bod B AH
y's IY Z
hung HH AH NG
sheet SH IY T
right R AY T
where W EH R
screen S K R IY N
had HH AE D
sec S EH
ond K AH N D
there DH EH R
we W IY
are AA R
two T UW
lefts L EH F T S
could K UH D
have AH V
walked W AO K T
five F AY V
knew N UW
way W EY
too T UW
"""
pron={s.split()[0]:' '.join(s.split()[1:]) for s in LEX.strip().splitlines()}
def score():
    music=[]
    rows=[]
    def sing(b,text,syllables,onsets,pitches,stop,accents,rests=None):
        sy=syllables.split()
        assert len(sy)==len(onsets)==len(pitches)==len(accents),text
        for j,(w,t,n,v,nxt) in enumerate(zip(sy,onsets,pitches,accents,[*onsets[1:],stop])):
            end=(rests or {}).get(j,nxt)
            assert t<end<=nxt and (not music or music[-1].end <= b*4+t+.001), (text,w,t,end)
            phones=pron[w]
            music.append(Note(w.replace('2',''),phones,4*b+t,4*b+end,n,v/100,len(rows)))
        rows.append((4*b+onsets[0],4*b+stop,text))
    def chorus(base,lap):
        # The first two words lead *into* bar one. The first long downbeat is NIGHT.
        sing(base,"I know a shortcut","i know a short cut",[-1.68,-1.35,-.7,-.22,.55],
             [52,55,57,60,59] if lap!=2 else [55,59,57,60,59],1.42,[62,87,49,102,83])
        sing(base,"It takes all night","it takes all night",[2.29,2.63,3.32,3.987],[52,54,57,59] if lap!=2 else [55,57,59,62], 6.38 if lap==0 else 6.61,[48,83,88,104])
        sing(base,"You can sleep","you can sleep",[7.35,7.69,8.12],[59,57,62] if lap!=2 else [59,57,59],9.71,[74,53,95])
        sing(base,"if you like","if you like",[10.5,10.88,11.46],[54,57,55] if lap!=1 else [54,57,59],13.29,[53,67,86])
        sing(base,"So I close my eyes","so i close my eyes",[14.61,15.06,15.76,16.84,17.39],[55,57,60,59,55] if lap!=2 else [55,57,62,60,59],19.07,[58,76,97,65,90])
        sing(base,"I've never been less tired","i've nev er2 been less tired",[19.66,20.04,20.53,20.85,21.39,22.21],[50,55,55,54,57,59] if lap==0 else [50,55,55,57,59,62],23.68,[49,85,52,63,91,97])
        sing(base,"in my life","in my life",[24.67,25.04,25.76] if lap!=2 else [24.16,24.64,25.49],[52,57,55] if lap==0 else [57,60,59] if lap==1 else [57,60,55],28.27 if lap==1 else 29.25,[51,77,99])
    sing(4,"From the passenger side","from the pas sen ger side",[3.29,3.62,4.04,4.63,5.03,5.58],[50,52,54,52,50,57],7.23,[65,50,79,50,47,84])
    sing(4,"I can see my kitchen light","i can see my kitch en light",[8.06,8.39,8.89,9.57,10.09,10.53,11.32],[52,54,55,52,55,54,52],13.22,[60,48,80,63,87,46,84])
    sing(4,"swing a little to the left","swing a lit tle to the left",[15.81,16.64,17.04,17.47,18.04,18.38,19.07],[59,57,55,54,52,50,54],20.18,[82,44,75,49,50,43,83])
    sing(4,"and out of sight.","and out of sight",[22.64,23.08,23.86,24.49],[50,57,55,52],27.31,[48,84,49,79])
    sing(12,"You let the blinker run","you let the blink er run",[-1.16,-.64,-.21,.28,1.02,1.71],[52,55,55,57,55,52],3.7,[57,69,44,91,49,78])
    sing(12,"for half a mile.","for half a mile",[5.1,5.64,6.72,7.66],[52,55,57,59],11.41,[50,84,55,95])
    chorus(16,0)
    sing(26,"There's a row of little houses","there's a row of lit tle hous es",[-.66,-.31,.09,.75,1.15,1.52,2.07,2.95],[50,50,55,54,52,50,55,52],4.01,[55,43,85,50,70,46,85,54])
    sing(26,"at the old drive-in.","at the old drive in",[5.34,5.66,6.12,7.49,8.28],[52,52,55,59,57],9.76,[54,42,79,90,74])
    sing(26,"Somebody's hung a sheet","some bod y's hung a sheet",[12.58,13.04,13.45,14.04,14.99,15.55],[57,54,50,54,52,59],17.56,[78,45,48,74,48,89])
    sing(26,"right where the screen had been.","right where the screen had been",[18.73,19.27,19.64,20.25,21.94,22.46],[52,54,55,60,59,55],24.19,[72,68,49,91,52,74])
    sing(26,"And for a second","and for a sec ond",[26.37,26.79,27.13,27.67,28.32],[50,52,54,57,54],29.16,[46,62,43,83,55])
    sing(34,"there we are.","there we are",[.19,.88,1.61],[52,55,57],4.26,[81,58,90])
    chorus(36,1)
    def turn(base,dt,p,stop,vel):
        sing(base,"Two lefts and a right","two lefts and a right",dt,p,stop,vel)
    turn(44,[.04,.72,1.78,2.13,2.71],[52,55,54,52,50],3.72,[81,85,46,43,75])
    turn(44,[4.13,4.75,5.76,6.1,6.76],[52,55,54,52,54],7.91,[90,87,48,49,88])
    sing(44,"I could have walked it in five.","i could have walked it in five",[8.48,8.93,9.29,9.95,10.89,11.39,11.97],[52,52,55,60,59,57,59],14.03,[62,60,40,91,55,60,93])
    turn(44,[15.47,16.03,17.11,17.45,18.16],[55,57,55,52,57],19.26,[80,88,53,46,88])
    sing(44,"I knew the way.","i knew the way",[19.52,20.03,20.98,21.72],[57,61,59,57],23.49,[69,95,56,87])
    sing(44,"You knew I knew.","you knew i knew",[23.74,24.34,25.67,26.08],[55,60,59,62],28.44,[73,94,69,102])
    chorus(52,2)
    turn(52,[31.48,32.04,33.15,33.49,34.25],[55,59,57,55,59],35.44,[74,87,46,46,87])
    turn(52,[35.59,36.12,37.17,37.54,38.15],[57,60,59,57,55],39.75,[80,92,52,51,92])
    sing(52,"It takes all night.","it takes all night",[40.63,41.06,41.93,42.65],[54,57,59,57],46.24,[59,90,90,94])
    sing(64,"Two lefts","two lefts",[2.15,2.79],[50,55],4.04,[61,73])
    sing(64,"and a right.","and a right",[6.61,7.05,7.74],[54,52,52],9.49,[47,41,73])
    return music,rows
def notes():
    return score()[0]
if __name__=="__main__":
    n,r=score()
    print(len(n),len(r),n[0],n[-1])
