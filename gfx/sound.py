"""Synthetisiert alle Samples (8 Bit signed) und das Lied (Motiv: Schtschedryk, M. Leontowytsch, 1916 - gemeinfrei)."""
import numpy as np
PAL=3546895; rng=np.random.default_rng(12)
def q(x,peak=.95): x=x/np.abs(x).max()*peak; return np.clip(np.round(x*127),-127,127).astype(np.int8)
def lp(x,a):
    y=np.zeros_like(x); s=0.
    for i,v in enumerate(x): s+=a*(v-s); y[i]=s
    return y
R=16726.  # Rate bei Periode 212
def t(n,r=R): return np.arange(n)/r
def env(n,tau,r=R): return np.exp(-t(n,r)/tau)
def ramp(n): e=np.ones(n); e[-min(200,n//4):]=np.linspace(1,0,min(200,n//4)); return e
S={}
BASE=16726./32          # Ton bei 32 Samples/Periode ( = C5 522.7Hz )
n=7000; f=BASE; m=np.sin(2*np.pi*f*3.5*t(n))*env(n,.09)*2.6; S['bell']=(q((np.sin(2*np.pi*f*t(n)+m)+.45*np.sin(2*np.pi*f*2.01*t(n))*env(n,.12)+.2*np.sin(2*np.pi*f*5.4*t(n))*env(n,.03))*env(n,.16)*ramp(n)),0)
def loopwave(cyc,plen,fn): x=np.arange(cyc*plen)/plen; return fn(x)
saw=lambda x:sum(np.sin(2*np.pi*k*x)/k*np.exp(-k/5.) for k in range(1,14))
b=loopwave(4,64,lambda x:saw(x)+.5*np.sin(2*np.pi*x)); S['bass']=(q(b),len(b))   # 1 Oktave tiefer
n=32*64; x=np.arange(n)/32; st=sum(saw(x*(1+d/64.)) for d in (0,1,-1)); S['strg']=(q(st,.85),n)
n=2600; ph=np.cumsum(48+170*np.exp(-t(n)/.022))/R; S['kick']=(q(np.tanh(2.2*np.sin(2*np.pi*ph))*env(n,.07)*ramp(n)),0)
n=3000; S['snare']=(q((rng.normal(0,.5,n)*env(n,.05)+np.sin(2*np.pi*190*t(n))*env(n,.03)*.9)*ramp(n)),0)
n=900; z=rng.normal(0,1,n); S['hat']=(q((z-lp(z,.5))*env(n,.014)*ramp(n)),0)
n=3600; j=sum(np.sin(2*np.pi*fr*t(n)+p) for p,fr in enumerate((4210,5170,6033,7120))); S['jing']=(q(j*(env(n,.03)+np.where(np.arange(n)>1700,np.exp(-(t(n)-1700/R)/.03),0)*(np.arange(n)>1700))*ramp(n)),0)
# Effekte
n=2600; z=lp(rng.normal(0,1,n),.35); S['swish']=(q(z*np.sin(np.pi*np.arange(n)/n)**2),0)
n=3200; z=rng.normal(0,1,n); S['punch']=(q(np.tanh(1.6*(z*env(n,.018)+1.6*np.sin(2*np.pi*np.cumsum(70+160*env(n,.02))/R)*env(n,.05)))*ramp(n)),0)
n=4600; z=lp(rng.normal(0,1,n),.6); S['heavy']=(q(np.tanh(2.6*(z*env(n,.03)*1.6+1.8*np.sin(2*np.pi*np.cumsum(45+150*env(n,.03))/R)*env(n,.09)))*ramp(n)),0)
n=2000; S['block']=(q((np.sin(2*np.pi*330*t(n))+np.sin(2*np.pi*812*t(n))+rng.normal(0,.5,n))*env(n,.022)*ramp(n)),0)
n=5200; z=rng.normal(0,1,n); fr=300+900*t(n)/t(n)[-1]; S['ball']=(q((lp(z,.3)*2+np.sin(2*np.pi*np.cumsum(fr)/R)*.8)*np.sin(np.pi*np.linspace(0,1,n)**.5)),0)
n=9000; S['gong']=(q(sum(np.sin(2*np.pi*f*t(n))*env(n,tau)*a for f,tau,a in ((98,.35,1),(147,.3,.7),(212,.22,.7),(331,.15,.6),(523,.1,.5),(811,.06,.4)))*ramp(n)+rng.normal(0,.4,n)*env(n,.02)),0)
def voice(sylls,f0,rate,growl=0,form=((430,60,1),(790,80,.6),(2400,140,.12))):
    out=[]
    for d,g,bend in sylls:
        n=int(d*rate); tt=np.arange(n)/rate; f=f0*(1+bend*(1-tt/tt[-1]))*(1+.02*np.sin(2*np.pi*5*tt)); ph=np.cumsum(f)/rate
        src=(1-2*(ph%1))+growl*rng.normal(0,.6,n)*(.5+.5*np.sin(2*np.pi*31*tt)); hN=int(.05*rate); br=rng.normal(0,.7,n)*np.exp(-tt/.035); src=src*np.clip((tt-.03)/.03,0,1)+br; y=np.zeros(n)
        for fc,bw,a in form:
            r=np.exp(-np.pi*bw/rate); c1=2*r*np.cos(2*np.pi*fc/rate); c2=-r*r; o=np.zeros(n); y1=y2=0.
            for i in range(n): v=src[i]+c1*y1+c2*y2; y2=y1; y1=v; o[i]=v
            y+=a*o/np.abs(o).max()
        out+= [y*g*np.minimum(1,(tt[-1]-tt)/.05), np.zeros(int(.05*rate))]
    return np.concatenate(out)
S['hoho']=(q(np.tanh(1.5*voice(((.24,.8,.10),(.24,.9,.06),(.42,1,.12)),118,8363)/1.2)),0)        # Periode 424
S['krla']=(q(np.tanh(2.2*voice(((.18,1,.2),(.16,.9,.15),(.16,.9,.1),(.5,1,.3)),74,8363,1.1,((620,90,1),(1080,120,.7),(2300,200,.2)))/1.2)),0)
S['hurt']=(q(np.tanh(1.6*voice(((.26,1,.5),),150,8363,.5,((650,90,1),(1050,110,.6),(2500,200,.15))))),0)
NAMES=list(S)
# ---------------------------------------------------------------- Lied: 1 Takt = 12 Zeilen (Sechzehntel, 3/4)
N0={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nt(s):
    a=1 if '#' in s else (-1 if 'b' in s else 0); return N0[s[0]]+a+12*int(s[-1])
def period(note,inst):    # note: C5 = 60 bei 32er-Wellen
    base={'bass':48}.get(inst,60); f=2**((note-base)/12.)*BASE*(32 if inst!='bass' else 32)
    return int(round(PAL/f))
def track(bars): return [e for b in bars for e in b]
E=None
def bar(evs): r=[E]*12; [r.__setitem__(i,v) for i,v in evs.items()]; return r
def ost(tr=0,vol=44,inst='bell'): return bar({0:(inst,nt('Bb5')+tr,vol),4:(inst,nt('A5')+tr,vol-8),6:(inst,nt('Bb5')+tr,vol-4),8:(inst,nt('G5')+tr,vol)})
def bassb(n,v=50): 
    n=nt(n); return bar({0:('bass',n,v),3:('bass',n,v-14),4:('bass',n+12,v-8),6:('bass',n,v),8:('bass',n+12,v-8),10:('bass',n,v-10)})
def hold(n,v=50): return bar({0:('bass',nt(n),v)})
def dr(k): 
    a={'a':{0:('kick',60,60),2:('hat',60,24),4:('hat',60,34),6:('kick',60,46),8:('snare',60,54),10:('hat',60,28)},
       'b':{0:('kick',60,60),2:('hat',60,24),3:('kick',60,40),4:('snare',60,50),6:('kick',60,54),7:('hat',60,24),8:('snare',60,56),10:('snare',60,30),11:('snare',60,40)},
       'j':{0:('jing',60,36),8:('jing',60,26)}, 'f':{0:('kick',60,60),2:('snare',60,30),4:('snare',60,36),6:('snare',60,42),8:('snare',60,50),9:('snare',60,40),10:('snare',60,56),11:('snare',60,60)},'-':{}}[k]; return bar(a)
def ld(*p,v=40): return bar({r:('strg',nt(n) if n!='-' else -1,v) for r,n in p})
PH=['G2','F2','Eb2','D2']
def melA(): return [ld((0,'G4')),ld((0,'A4')),ld((0,'Bb4')),ld((0,'A4'),(8,'F#4'))]
def melB(): return [ld((0,'D5'),(4,'D5'),(6,'C5'),(8,'Bb4')),ld((0,'C5'),(4,'C5'),(6,'Bb4'),(8,'A4')),ld((0,'Bb4'),(4,'Bb4'),(6,'A4'),(8,'G4')),ld((0,'A4'),(4,'G4'),(6,'F#4'),(8,'D4'))]
def melC(): return [ld((0,'G5'),(4,'G5'),(6,'F5'),(8,'Eb5'),v=44),ld((0,'F5'),(4,'F5'),(6,'Eb5'),(8,'D5'),v=44),ld((0,'Eb5'),(4,'D5'),(8,'C5'),v=44),ld((0,'D5'),(2,'E5'),(4,'F#5'),(6,'G5'),(8,'A5'),(10,'F#5'),v=44)]
def run(): return [bar({i*2:('bell',nt(n),42) for i,n in enumerate(s.split())}) for s in ('D5 E5 F#5 G5 A5 Bb5','A5 G5 F#5 G5 D5 Bb4','D5 E5 F#5 G5 A5 Bb5','C6 Bb5 A5 G5 F#5 D5')]
e1=[bar({})]*4
SEC=[ # (Schlagzeug, Bass, Glocken, Streicher) je 4 Takte
 (['j']*4, e1, [ost()]*4, e1), (['j']*4, [hold(n) for n in PH], [ost()]*4, e1),
 (['a','a','a','b'], [bassb(n) for n in PH], [ost()]*4, melA()), (['a','a','a','f'], [bassb(n) for n in PH], [ost()]*4, melA()),
 (['a','b','a','b'], [bassb(n) for n in PH], [ost()]*4, melB()), (['a','b','a','f'], [bassb(n) for n in PH], [ost(0,46)]*4, melB()),
 (['b','b','b','b'], [bassb(n) for n in ('Eb2','D2','C2','D2')], [ost(0,48)]*4, melC()), (['b','b','b','f'], [bassb(n) for n in ('Eb2','D2','C2','D2')], [ost(0,48)]*4, melC()),
 (['a','a','a','a'], [bassb(n) for n in ('D2','D2','D2','D2')], run(), melA()), (['b','b','b','f'], [bassb(n) for n in ('D2','D2','D2','D2')], run(), melB()),
]
def song():
    rows=[]
    for d,b,g,s in SEC:
        ch=[track([dr(k) for k in d]),track(b),track(g),track(s)]
        for i in range(48): rows.append([c[i] for c in ch])
    return rows, 48*2      # Zeilen, Schleifenbeginn (nach dem Intro)
