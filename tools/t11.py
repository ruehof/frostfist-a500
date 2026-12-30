# Text unter springenden Kaempfern, Rueckkehr ins Menue, Ton-Register
import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(35); g=lambda n,o=0:struct.unpack('>h',uae.mem(S[n]+o,2))[0]
def w(n,v,o=0): uae.ipc('DBG W %x %04x.W'%(S[n]+o,v&0xffff))
def wait(f,t=8):
    t0=time.time()
    while time.time()-t0<t and not f(): time.sleep(.03)
uae.tap('KEY_F'); wait(lambda:g('Phase')==1); uae.shot('f0'); time.sleep(.2)
uae.evt('KEY_W',1); time.sleep(.25); w('TimeSec',1); w('Fighter2',20,28); 
for i in range(1,4): uae.shot('f%d'%i); time.sleep(.3)
uae.evt('KEY_W',0); wait(lambda:g('Mode')==1 and g('Phase')==1,12); time.sleep(.1); uae.shot('f4')
w('Fighter2',0,28); wait(lambda:g('Phase')==2); time.sleep(.4); uae.shot('f5'); wait(lambda:g('Mode')==0,12); time.sleep(.8); uae.shot('f6'); time.sleep(.5); uae.shot('f7')
print('Mode',g('Mode'))
print(uae.ipc('DBG e')[:200])
