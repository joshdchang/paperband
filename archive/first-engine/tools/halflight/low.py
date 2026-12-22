"""The Low Part. The first tune turns out to be the harmony."""
import sys
import numpy as np
from soundings.dsp import band,db,room,put,trim,auto,spread
from .desk import BUILD,OUT,Reel,SR,blank,note,norm,read,shift
from .singers import line,place

s=Reel('low',128,[(-4,85),(0,87),(4,84),(8,81),(11.6,78),(14,72),(16,85),(20,86),(28,83),
        (32,90),(52,90.75),(62,88.5),(64,87),(72,88),(76,81),(78.25,72.5),(80,88),(88,89),(94,88),
        (100,85),(108,82),(110,79),(112,86),(120,85),(126,67),(132,58)],1.038,4.1)
title='In the Alders'
L1=[(-1.11,53,57),(-.57,58,76),(.06,60,87),(.94,58,48),(1.48,62,102),(3.09,58,85),(5.04,)]
L2=[(5.74,55,86),(6.44,58,48),(7.03,60,62),(8.23,58,101),(11.56,)]
H1=[(-1.29,62,58),(-.67,65,78),(.03,67,91),(.91,65,54),(1.49,70,103),(3.01,65,95),(5.23,)]
H2=[(5.66,62,76),(6.37,65,57),(7.01,67,64),(8.16,65,96),(10.54,63,80),(12.05,60,65),(13.8,)]
VERSE=[
(32,'White moth, un- curl your tongue.', [(-.42,53,72),(.35,58,97),(1.91,53,51),(2.56,60,88),(3.47,58,49),(4.1,57,82),(5.89,)]),
(40,'Taste the salt on my wrist.', [(-1.14,53,78),(-.39,55,42),(.09,58,91),(1.43,65,78),(2.27,63,57),(2.97,62,78),(5.31,)]),
(48,'I turn a stone o- ver.', [(-.61,53,42),(-.07,58,81),(.88,57,41),(1.43,62,98),(3.07,60,77),(3.89,57,54),(5.52,)]),
(56,'The moon’s on that side too.', [(-1.03,55,34),(-.51,58,93),(.99,60,44),(1.51,58,62),(2.3,62,96),(3.87,58,73),(6.18,)]),
(64,'Who is breath- ing in',[(-.28,58,69),(.88,62,47),(1.59,65,99),(3.24,63,61),(4.14,62,91),(6.92,)]),
(72,'when I breathe out?', [(-.31,58,49),(.36,60,49),(1.04,63,93),(2.92,60,84),(5.41,)])]
HOOK=[(80,'I sing ~ the low part',L1),(80,'un- der my breath.',L2),
      (96,'Some- thing in the al- ders', [(-.76,58,83),(.09,60,58),(.92,58,44),(1.38,60,45),(1.97,62,107),(3.21,58,66),(5.69,)]),
      (104,'sings the rest. ~', [(-1.03,55,86),(.08,58,44),(.81,60,94),(2.21,53,75),(5.39,)])]
def vocals():
    low=s.empty()
    for j,where in enumerate([0,16]):
        line(low,s,where,L1,-18.65+j*.16,5+j*9,'I sing ~ the low part',-.065,.59,'low')
        line(low,s,where,L2,-19.31+j*.41,6+j*9,'un- der my breath',-.056,.48,'low')
    s.write('Low',place(low,.86,1.14,2.78))
    high=s.empty()
    for j,where in enumerate([16,80,112]):
        vol=[-18.99,-19.8,-21.3][j]
        line(high,s,where,H1,vol,69+j*2,'I sing ~ the low part',.174,.81,'high',.012)
        line(high,s,where,H2,vol-.61,70+j*2,pan=.103,color=.75,stack='high',late=.026)
    s.write('High',place(high,1,1.21,3.18))
def front():
    v=s.empty()
    for j,(b,words,k) in enumerate(VERSE+HOOK):
        g=[-19.67,-19.51,-19.11,-18.52,-17.98,-19.06,-16.8,-16.9,-17.86,-19.13][j]
        line(v,s,b,k,g,125+j,words,-.068,.6 if j<4 else .75,'one' if j in [0,1,5,9] else 'front')
    s.write('Lead',place(v,.63,.98,2.27))
def choir():
    sides=s.empty()
    # Below the first tune, hold one low note through a changing interval.
    A=[(.23,51,54),(2.05,51,85),(3.34,50,79),(5.57,)]
    B=[(6.55,50,46),(7.3,53,80),(8.45,55,91),(12.04,54,98),(14.51,)]
    C=[(1.66,55,64),(2.98,53,93),(5.68,50,57),(7.14,53,68),(8.32,51,91),(11.94,51,78),(13.73,)]
    for j,b in enumerate([0,16,80,112]):
        g=[-28.21,-24.52,-23.54,-26.38][j]
        line(sides,s,b,A,g,87+j*9,pan=-.21,color=.59,stack='air')
        line(sides,s,b,B,g-.7,88+j*9,pan=.23,color=.61,stack='low')
        if j:
            line(sides,s,b,C,g-2.4,89+j*9,pan=-.09,color=.54,stack='air')
        if j==0:
            line(sides,s,0,[(9.07,60,42),(10.64,58,66),(12.21,60,77),(14.25,)],-28.71,57,pan=.44,color=.5,stack='air')
    line(sides,s,40,[(2.78,58,52),(3.97,57,77),(5.52,55,51),(6.07,)],-31.17,47,pan=.51,color=.51,stack='one')
    line(sides,s,56,[(.74,58,53),(2.64,57,71),(3.36,55,78),(5.92,)],-28.1,48,pan=.39,color=.47,stack='low')
    line(sides,s,64,[(1.63,58,62),(3.13,62,64),(4.52,58,88),(6.64,)],-27.88,49,pan=-.51,color=.72,stack='air')
    line(sides,s,112,[(-.57,58,55),(.03,60,71),(1.56,62,99),(3.06,58,92),(5.46,)],-21.3,51,pan=-.3,color=.61,stack='low')
    line(sides,s,112,[(5.76,55,61),(6.97,60,89),(8.42,58,75),(12.1,58,81),(15.9,)],-21.4,52,pan=-.31,color=.53,stack='low')
    s.write('Alongside',place(sides,.94,1.21,2.67))
if __name__=='__main__':
    if 'pair' in sys.argv:vocals()
    if 'choir' in sys.argv:choir()
    if 'front' in sys.argv:front()
