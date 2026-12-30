# Ablauf: Werte im Speicher verstellen, um Matchende, Zeitablauf, Vorfuehrung und ESC schnell zu erreichen
import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(35); g=lambda n,o=0:struct.unpack('>h',uae.mem(S[n]+o,2))[0]
def w(n,v,o=0): uae.ipc('DBG W %x %04x.W'%(S[n]+o,v&0xffff))
def wait(f,t=8):
    t0=time.time()
    while time.time()-t0<t:
        if f(): return round(time.time()-t0,1)
        time.sleep(.1)
    return 'TIMEOUT'
hp=[k for k in open('src/main.s',encoding='utf8') if 'f_hp' in k]; print(hp[:3])
sl=time.sleep; HP=28; W=None
sl(.5); w('IdleT',1480); print('Vorfuehrung startet',wait(lambda:g('Mode')==1),'Attract',g('Attract')); sl(3.5); uae.shot('e0')
uae.tap('KEY_ESC'); print('ESC->Titel',wait(lambda:g('Mode')==0))
uae.tap('KEY_ESC'); uae.tap('KEY_F'); print('Start',wait(lambda:g('Mode')==1))
for r in range(3):
    print('Runde',r,'Kampf nach',wait(lambda:g('Phase')==1))
    sl(.3)
    if r==0: w('Fighter1',20,HP); w('TimeSec',1); print('Zeit um',wait(lambda:g('Phase')==2)); [(sl(.12),uae.shot("z%d"%i)) for i in range(4)]
    else:
        a,b=(('Fighter1','Fighter2'),('Fighter2','Fighter1'))[r-1]; w(b,0,HP); print('KO',wait(lambda:g('Phase')==2)); sl(.6); uae.shot('e%d'%(2*r))
    print('Sieg',wait(lambda:g('Phase')==3)); sl(.5); uae.shot('e%d'%(2*r+1) if r else 'e8')
    print('weiter',wait(lambda:g('Phase')!=3 or g('Mode')==0),'Mode',g('Mode'),'Round',g('Round'))
    if g('Mode')==0: break
sl(.5); uae.shot('e6'); print(g('Mode'))
