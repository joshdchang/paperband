"""The rhythm players, string section and singers read this one chart."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np

SR=48000
DIR=Path(__file__).resolve().parents[2]/"build"/"shortcut"

@dataclass(frozen=True)
class Note:
    word:str
    phones:str
    q:float
    end:float
    pitch:float
    v:float
    phrase:int

@dataclass(frozen=True)
class Bar:
    name:str
    section:str
    energy:float
    pitches:tuple
    bass:int

X=None
shapes={
'G':(31,43,47,50,55,59,67),
'G/B':(35,X,47,50,55,59,67),
'G6':(31,43,47,50,55,59,64),
'D':(38,X,X,50,57,62,66),
'D/F#':(30,42,X,50,57,62,66),
'Dsus4':(38,X,X,50,57,62,67),
'Em':(28,40,47,52,55,59,64),
'Em7':(28,40,47,52,55,62,67),
'Em9':(28,40,47,52,55,62,66),
'C':(36,X,48,52,55,60,64),
'Cadd9':(36,X,48,52,55,62,67),
'Cmaj7':(36,X,48,52,55,59,64),
'Am7':(33,X,45,52,55,60,64),
'B7':(35,X,47,51,57,59,66),
'Cm':(36,X,48,55,60,63,67),
'A7':(33,X,45,52,55,61,64),
}
bars=[]
tempi=[]
def section(name,changes,energies,bpm):
    assert len(changes.split())==len(energies)==len(bpm)
    for chord,e,t in zip(changes.split(),energies,bpm):
        b,*p=shapes[chord]
        bars.append(Bar(chord,name,e/100,tuple(p),b))
        tempi.append(t)

section('intro','Em9 Cmaj7 G6 Dsus4',[16,22,29,39],[94,94,95,95])
section('verse1','G D/F# Em7 Cadd9 G/B D/F# Em7 Cmaj7',[45,38,47,38,51,46,53,51],[96,96,96,95.6,96,96,96,95.5])
section('lift1','Am7 Cmaj7 G/B D',[52,60,69,30],[96,96.4,96.5,93.2])
section('chorus1','Cadd9 G D/F# Em7 Cadd9 G/B Am7 Cm',[32,86,75,71,79,73,72,54],[96,97,97,96.8,97,97,96,94.8])
section('turn','G D/F#',[56,50],[96,96])
section('verse2','Em7 Cadd9 G D/F# Em7 Cmaj7 G/B D',[61,55,62,56,67,61,70,63],[96.6,96.4,96,96,96.7,96,96,96])
section('lift2','Am7 D',[74,43],[96.6,94.8])
section('chorus2','Cadd9 G D/F# Em7 Cadd9 G/B Am7 B7',[90,87,82,77,82,83,80,64],[97.4,97.4,97.1,96.9,97.3,97,97,95.8])
section('bridge','Em Em9 Cmaj7 G/B Am7 A7 C Dsus4',[34,39,48,52,64,76,86,27],[94,94,95,96,96.6,97,97.3,90.2])
section('last','Cmaj7 G D/F# Em7 Cadd9 G/B Am7 Cm G/B Cadd9 Dsus4 D',[26,100,93,84,96,88,85,63,84,88,91,71],[95,97.5,97.5,97.5,97.5,97.3,97,95.3,97,97,96.7,94])
section('outro','G D/F# Cmaj7 G6',[51,39,30,17],[94,93,91,86])
assert len(bars)==68

# Tempo changes are performed once, at the barline, by every track together.
acc=np.r_[.285,.285+np.cumsum(240/np.array(tempi))]
def at(q):
    if np.isscalar(q):
        i=max(0,min(67,int(q//4)))
        return float(acc[i]+(q-i*4)*60/tempi[i])
    q=np.asarray(q)
    i=np.clip(np.floor(q/4).astype(int),0,67)
    return acc[i]+(q-4*i)*60/np.asarray(tempi)[i]
N=round(SR*(at(272)+3.55))
