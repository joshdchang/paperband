"""Shortcut console. Interlocked performances and local submixes, 48 kHz stereo."""
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import ndimage
from tools.tide.model import db,put,fx,bell,shelf,comp,trim,level,limit,band,room
from soundings.dsp import spread
from .score import DIR,SR,N,at
from .phrasing import lines

def blank():return np.zeros((N,2),'f')
def load(name):return np.load(DIR/(name+'.npy'),mmap_mode='r')
def region(first,last):return slice(round(at(first*4)*SR),round(at(last*4)*SR))
def meter(x):
    return [round(float(level(x[region(*b)])),1) for b in [(0,4),(4,12),(16,17),(17,24),(26,34),(36,44),(44,52),(53,60),(64,68)]]
def ride(z,knots,time=at):
    pos=np.array([time(q)*SR for q,g in knots])
    assert np.all(np.diff(pos)>0),knots
    step=96
    grid=np.arange(0,len(z)+step,step)
    gains=db(np.interp(grid,pos,[g for q,g in knots]))
    z*=np.interp(np.arange(len(z),dtype='f'),grid,gains).astype('f')[:,None]
    return z
def norm(z,target,between=(53,59)):
    loud=level(z[region(*between)])
    assert loud>-90 and np.isfinite(z).all()
    return z*db(target-loud)
def rms(z,d=.039):
    v=ndimage.uniform_filter1d(z.astype('d')**2,round(d*SR))
    return 10*np.log10(np.maximum(v,1e-11)).astype('f')
def centered(z):
    return (z[:,0]+z[:,1])*.5

def music():
    parts={}
    steel=spread(load('guitar-steel'),.84)
    steel=fx(steel,bell(163,-1.5,1.55),bell(388,-1.28),bell(2410,.61),shelf(6550,.28),comp(-19,1.62,35,131))
    steel=norm(steel,-19.56)
    parts['Spruce']=ride(steel,[(0,0),(15,1.5),(17,.7),(20,.38),(25,-.3),(31,.7),(39,-.54),(45,.5),(48,.4),(54,-.97),(59,.32),(62,-.11),(64,.67),(67,.6),(70,0),(88,-.31),(94,.64),(96,1.46),(100,1.1),(105,-.12),(111,-.92),(128,-.37),(139,.49),(145,-.37),(155,.12),(171,.03),(176,-.39),(179,1),(191,.17),(201,-.62),(208,.09),(215,.12),(228,-.38),(241,.54),(252,.12),(257,-.32),(266,.12)])
    second=fx(band(load('guitar-second'),155,16800),bell(644,-2.13),bell(2460,-.92),shelf(4900,.8))
    parts['Capo']=ride(norm(spread(second,1.21),-29.36),[(0,-.21),(42,.3),(51,2.6),(57,2.9),(65,-2.7),(68,-.18),(76,0),(83,-1.43),(90,-.89),(100,2.1),(111,.52),(135,.23),(144,1.41),(174,.03),(182,-2.41),(201,.61),(212,1.6),(229,.59),(235,1.84),(247,2),(253,1),(261,-1)])
    kit=load('pocket-drums')
    glue=fx(kit,bell(180,2.65),comp(-33,4.5,11,103))
    kit=fx(band(kit+.57*glue,31,16840),bell(58,-1.44,1.4),bell(99,1.3),bell(221,.64),bell(2360,-1.84),shelf(6120,-1.2))
    kit=norm(kit,-18.73)
    parts['Kit']=ride(kit,[(0,-.97),(56,-.76),(60,-1.83),(65,0),(68,.52),(69,-.44),(75,-1.07),(90,-.81),(99,-1.14),(105,-1.73),(126,-1.53),(135,-1.22),(139,-1.93),(144,.25),(146,-.12),(171,0),(176,-.37),(187,-.86),(197,-.67),(203,.26),(210,.33),(212,.86),(214,.03),(234,-.27),(239,.34),(257,-.25)])
    parts['Switch']=ride(norm(load('pocket-percussion'),-32.57),[(0,.18),(46,.75),(50,2.3),(55,2.11),(60,-.52),(68,.33),(90,.74),(104,.21),(136,-.28),(160,.23),(181,.43),(200,-.61),(211,.42),(242,.67),(255,-1.65)])
    bass=load('pocket-bass')
    bass=fx(bass,bell(90,1.24),bell(229,-1.06),bell(664,.88),comp(-21,2.1,24,128))
    bass=.8*bass+.20*np.tanh(bass*2.2)
    bass=norm(bass,-19.6)
    key=np.clip((rms(centered(band(kit,31,124)),.059)+31)/17,0,1)
    bass*=db(-1.23*ndimage.uniform_filter1d(key,round(.107*SR)))[:,None]
    parts['Bass']=ride(bass,[(0,-1.8),(25,-.76),(35,-1.84),(43,-1.17),(52,-.41),(62,-.06),(68,.34),(69,.22),(81,-.31),(94,-.34),(97,-.24),(108,-.76),(117,-.78),(137,-.11),(144,.21),(164,.04),(176,.03),(183,-1.26),(196,-.74),(202,.13),(212,.56),(214,.45),(232,.17),(248,.19),(254,.0),(258,-1.31)])
    sky=load('sky-weather')
    parts['Night air']=ride(fx(sky,bell(177,-1.25),shelf(4120,-1.7)),[(0,.41),(6,1.9),(11,1.76),(14,.71),(15.64,1.8),(17,.52),(24,.71),(37,-.68),(58,-.16),(62,1.84),(70,.4),(92,.7),(96,-.12),(109,1.67),(142,1.64),(152,.74),(174,-.03),(180,.17),(188,-.97),(206,.46),(211,1.63),(218,.75),(249,1.02),(259,.56),(272,1.74)])
    strings=fx(load('sky-strings'),bell(434,-.91),bell(3150,-.91),shelf(5320,-1.27))
    parts['Quartet']=ride(spread(strings,1.16),[(0,-2.1),(8,-2.3),(11,-2.9),(15,-3.7),(21,-7.1),(37,-6.6),(48,-6.55),(56,-6.95),(60,-5.43),(64,-8.66),(69,-6.66),(74,-7.43),(83,-8.7),(91,-7.22),(94,-5.38),(99,-7.18),(111,-9.67),(128,-7.7),(133,-6.8),(144,-6.7),(157,-8.5),(167,-7.4),(174,-6.84),(178,-7.29),(185,-7.5),(196,-6.67),(203,-6.01),(205,-7.38),(212,-5.88),(220,-6.97),(234,-7.24),(239,-5.64),(248,-5.39),(254,-6.43),(260,-4.96),(270,-4.37)])
    slide=fx(load('slide-slide'),bell(1320,-1.42),shelf(4400,-.98))
    parts['Bends']=ride(norm(slide,-25.46),[(0,1.62),(9,.96),(15,.3),(69,-.07),(77,-1.14),(95,.26),(96,.81),(100,.84),(105,-1.17),(129,-.34),(149,-.76),(160,.11),(170,-.91),(204,.0),(213,.58),(223,-.83),(236,-.46),(252,.69),(261,-.7),(270,-1.43)])
    # A small common live room. Bass stays at the center.
    wood=band(.84*steel+.56*kit+.23*parts['Capo'],186,8600)
    aux=blank()
    put(aux,room(wood,.84,.92,5660),.012,-15.7)
    put(aux,room(wood,2.38,1.37,4550),.039,-21.52)
    parts['Live room']=aux
    return parts

def save(parts):
    for key,x in parts.items():
        assert x.shape==(N,2) and np.isfinite(x).all()
        print(key,meter(x),flush=True)
        np.save(DIR/('mix-'+key+'.npy'),x)
if __name__=='__main__':
    save(music())
