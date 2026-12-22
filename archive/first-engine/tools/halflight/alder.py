"""An answering bird in the key of the top voice. No field recordings."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from .low import s,L1,L2,H1,H2
from .colors import scatter,pick,bend,body,bows
from .desk import note,norm,SR,ease,shift
from soundings.dsp import band,db,room,put,trim,spread,auto
from tools.tide.model import fx,bell,shelf,comp
def leaf(syllable,d,rng):
    knots,voice=syllable
    t=np.arange(round(SR*d))/SR
    pitch=PchipInterpolator(*zip(*knots))(t/d)
    pitch+=rng.uniform(.072,.285)*np.sin(2*np.pi*(32.6*t+.161*np.cos(18*t)))
    f=440*np.exp2((pitch-69)/12)
    phase=2*np.pi*np.cumsum(f)/SR
    u=t/d
    gap=ease(u,0,.22)*ease(u,1,.7)
    a=PchipInterpolator(*zip(*voice))(u)
    return (a*gap*(np.sin(phase)+.086*np.sin(2*phase-.64)+.031*np.sin(3.01*phase)+.044*np.sin(phase*1.017+.4))).astype('f')
def flights():
    rng=np.random.default_rng(167)
    x=s.empty()
    def wing(b,p,sec,amp,pan,k):
        moves=[
            [(0,-7),(.16,-.8),(.28,.17),(.69,-.23),(.87,-1.7),(1,-4.2)],
            [(0,2.5),(.11,.25),(.33,1.23),(.6,-.48),(.81,1.4),(1,3.2)],
            [(0,-5),(.14,.15),(.34,-.66),(.61,.07),(.84,-1.28),(1,-5.8)],
            [(0,1.4),(.33,.26),(.45,-1.81),(.71,-3.6),(1,-7.1)]]
        n=[(z,a+p) for z,a in moves[k]]
        m=[(0,.2),(.19,.79),(.57,1),(.91,.63),(1,.42)]
        y=leaf((n,m),sec,rng)
        note(x,y,s.at(b),amp,pan)
    # Foreshadow D F G, then B-flat to F, in two much faster arcs.
    for b,g,pan in [(-1.117,-44.6,.66),(4.11,-40.3,.52),(12.48,-41.2,-.31),(28.87,-41,.58),(45,-43,-.56),
                    (61.26,-38,.51),(76.75,-40,-.68),(100,-42.3,.58),(108.14,-39.8,-.57),(124.56,-37.98,.51)]:
        if b not in (4.11,-1.117):
            wing(b,98,.106,g-1.1,pan,1)
            wing(b+.163,101,.117,g+.1,pan,2)
            wing(b+.321,103,.128,g-.5,pan,0)
        if b in (4.11,12.48,61.26,108.14,124.56):
            wing(b+.664,94,.128,g-1.09,pan,2)
            wing(b+.837,89,.107,g-2.3,pan,3)
            if b>5:wing(b+1.04,87,.068,g-6.6,pan,3)
    x=scatter(x,[(.061,-10.5,-.63),(.115,-14,.53),(.396,-21,-.56)],1.73,1.14,1.01)
    s.write('Wings',x)
def dew():
    rng=np.random.default_rng(400)
    x=s.empty()
    def hit(b,p,d,g,pan,hush=0):
        length=s.span(b,d)
        y=body(p,length,rng,.74+max(0,64-p)*.027,.69 if p>=67 else .92)
        z=pick(p,length,rng,.3+hush)
        note(x,y,s.at(b)+rng.normal(0,.005),g+1.2,pan)
        if p<=62:
            w=body(p+12,length,rng,.64,.64)
            note(x,w,s.at(b)+.027,g-10.6,-.62*pan)
        note(x,z,s.at(b)+.017,g-19.72,pan*.37)
    for j,(b,g) in enumerate([(0,0),(16,-1.36),(80,-2.61),(112,-1.47)]):
        # Soft thumb at the pitch the singer is about to find, then
        # the string continues after the voice has left the note.
        for k,(u,p,d,a,pan) in enumerate([
            (-1.16,53,2,-27,-.19),(-.58,58,2.64,-27.1,.12),(-.01,48,3.21,-28.3,.17),(.043,60,2.91,-27,-.19),
            (1.42,62,2.76,-25.4,.28),(1.51,67,2.16,-36,-.39),(2.29,74,1.4,-34.4,.42),
            (3.13,58,2.74,-28.4,.55),(4.05,53,2.86,-29.6,.34),(5.69,55,1.72,-26.6,-.17),(6.49,58,2,-31,-.31),
            (7.03,60,1.37,-30.3,.14),(8.22,58,3,-25.31,.1),(9.39,65,1.86,-32.43,.32),
            (10.38,67,1.74,-32.12,-.32),(11.95,60,3.19,-27.29,-.34),(12.04,66 if j==0 else 65,2.47,-31.46,.14)]):
            if j==1 and k in (1,2,4,6,8):continue
            hit(b+u,p,d,g+a,pan)
    for b,p,d,g,pan in [
        (28.86,63,1.8,-36,.61),(29.54,65,1.56,-32,.37),(30,62,2.51,-34,.21),(37.78,58,2,-33,.4),
        (45.32,65,2,-31,.38),(46.1,62,2,-31,-.22),(54.03,55,1.7,-31,.22),(62.06,62,1.9,-30,.42),
        (63.05,60,1.86,-33,.3),(68,58,2.92,-30,.31),(74.87,60,3.16,-30,-.18),
        (96,60,3,-31,.41),(98,62,2.33,-28,.31),(99.28,58,2.35,-31,-.49),
        (103,55,2.31,-31.17,.38),(104.74,60,1.83,-29,-.27),(106.12,53,2.6,-27.41,.23),
        (108,54,3.15,-26.9,.06),(108.15,63,2.96,-31,-.33),(124,58,3.92,-25.11,.23),(124.07,65,3.52,-29,-.64),
        (125.77,62,4.33,-31,.48)]:hit(b,p,d,g,pan,.33)
    y=scatter(shift(x),[(.356,-13.75,.68),(.718,-17.3,-.69),(1.046,-17.83,.32)],3.63,1.27,1.01)
    s.write('Seeds',y)
def aura():
    # Let vowels turn into resonances. A snapshot of one partial is
    # passed from mouth to strings. The source never runs backwards.
    a=s.part('Low');x=s.empty()
    rng=np.random.default_rng(104)
    def wind(b,source_t,root,p,d,v,pan):
        grain=a[round(s.at(source_t)*SR):round(s.at(source_t)*SR)+round(.271*SR)].mean(1)
        assert grain.std()>1e-4
        f=440*2**((root-69)/12)
        t=np.arange(len(grain))/SR
        h=np.hanning(len(grain))*grain
        z=np.arange(round(s.span(b,d)*SR))/SR
        f0=440*2**((p-69)/12)
        pc=2*np.pi*np.cumsum(f0*(1+.0018*np.sin(3.75*z+rng.random()*4)+.0025*np.sin(2.73*z+4.1)))/SR
        y=np.zeros(len(z))
        for k in range(1,10):
            r=np.sum(h*np.exp(2j*np.pi*f*k*t))
            if k*f0<7000:
                y+=abs(r)**.84*np.sin(k*pc+np.angle(r)+k*.54*np.sin(3*z))+abs(r)**.78*.4*np.sin(k*pc*1.0037-1.6)
        y=trim(y,min(.43*d,.53),min(.42*d,.97))
        note(x,y,s.at(b),v,pan)
    for b,u,k,p,d,v,pan in [
            (-1.43,2,62,65,4.82,-34,.47),(-1.19,3.57,58,46,4.8,-33,-.37),(-1.07,8.65,58,58,2.5,-35.4,.16),
            (.46,9,58,67,3.61,-35.6,-.44),(1.87,2,62,74,3.55,-39.92,.41),(2.77,3.71,58,65,4.76,-34.8,-.6),
            (3.4,8.54,58,50,4.56,-34.12,.24),(5.84,8.68,58,58,5.3,-34.7,.57),
            (6.93,2.04,62,74,4.56,-41.1,.31),(8,8.76,58,55,4.42,-37,-.26),
            (9.2,3.36,58,63,5.65,-32.5,.52),(11.15,3.45,58,54,3.87,-32.11,-.61),(11.64,9,58,70,3.28,-35.78,-.44),
            (13.57,2,62,65,5.16,-33,-.45),(16.73,9.09,58,67,3.91,-33.2,.57),
            (21.27,2.14,62,62,5.43,-34.32,.49),(26.1,8.86,58,63,4.8,-32.17,-.57),
            (60.61,2.02,62,62,3.81,-33.12,.47),(75.03,9.03,58,63,3.62,-33.8,-.56),(75.03,2,62,66,3.8,-35.3,.56),
            (103.85,8.61,58,67,4.3,-36.4,.51),(107.56,2,62,66,3.46,-34.72,.43),(108.11,8.96,58,63,4,-35,-.56),
            (123.52,2,62,62,5.82,-35,.43),(123.01,9.01,58,65,5.29,-36.93,-.44)]:
        wind(b,u,k,p,d,v,pan)
    x+=1.28*room(band(x,172,4610),3.47,1.21,5360)
    s.write('Resonances',x)
if __name__=='__main__':
    import sys
    for step in sys.argv[1:] or ('wing','dew','aura'):
        {'wing':flights,'dew':dew,'aura':aura}[step]()
