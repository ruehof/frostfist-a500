import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(35); uae.tap('KEY_W'); time.sleep(.1); uae.tap('KEY_F'); time.sleep(3.2); pd=0; n=0
t0=time.time()
while time.time()-t0<34:
    l,m,d,s,c=struct.unpack('>hhHII',uae.mem(S['PerfLast'],14)); ph=uae.mem(S['Phase'],2)[1]; f=[struct.unpack('>h',uae.mem(S[k]+34,2))[0] for k in ('Fighter1','Fighter2')]
    if int(time.time()-t0)%6==0 or d!=pd: print('Phase %d max %d verpasst %d mittel %.0f Bilder %d'%(ph,m,d,s/max(c,1),c))
    if d>pd and n<4: uae.shot('drop%d'%n); n+=1
    pd=d; time.sleep(.5)
t=struct.unpack('>16i',uae.mem(S['ProfTab'],64)); N=['Logik','Bilder holen','Copper fertig','Zeichnen','Copperliste','Kaempfer','Effekte','Vorarbeit']
for i in (0,1,2,7,5,6,3,4): print('%-14s mittel %4.0f max %4d'%(N[i],t[i*2]/c,t[i*2+1]))
