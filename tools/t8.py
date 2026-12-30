import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(35); g=lambda n:struct.unpack('>h',uae.mem(S[n],2))[0]
uae.tap('KEY_F'); time.sleep(3.0)
uae.evt('KEY_S',1); time.sleep(.08); uae.evt('KEY_D',1); time.sleep(.05); uae.evt('KEY_F',1); time.sleep(.05); uae.evt('KEY_S',0); time.sleep(.45); uae.shot('s0'); uae.evt('KEY_F',0); uae.evt('KEY_D',0); time.sleep(.5); uae.shot('s1')
uae.evt('KEY_W',1); time.sleep(.3); uae.shot('s2'); uae.evt('KEY_W',0); uae.tap('KEY_F'); uae.shot('s3'); time.sleep(.7)
uae.tap('KEY_A',.05); uae.evt('KEY_A',1); time.sleep(.04); uae.evt('KEY_F',1); time.sleep(.3); uae.shot('s4'); uae.evt('KEY_F',0); uae.evt('KEY_A',0)
n=5; last=1; t0=time.time(); log=[]
while time.time()-t0<30:
    p=g('Phase'); r=g('Round'); m=g('Mode')
    if (m,r,p)!=last:
        last=(m,r,p); log.append((round(time.time()-t0,1),)+last)
        if n<16: time.sleep(.35); uae.shot('s%d'%n); n+=1
    time.sleep(.15)
print(log,n, 'HP',[struct.unpack('>h',uae.mem(S[k]+30,2))[0] for k in ('Fighter1','Fighter2')])
