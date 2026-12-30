import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(35)
def perf():
    l,m,d,s,c=struct.unpack('>hhHII',uae.mem(S['PerfLast'],14)); print('letzte %d max %d verpasst %d mittel %.0f Bilder %d'%(l,m,d,s/max(c,1),c))
time.sleep(.5); perf(); w=sys.argv[1] if len(sys.argv)>1 else 'zu'
if w=='zu': uae.tap('KEY_W'); time.sleep(.1)
uae.tap('KEY_F'); time.sleep(2.6)
for i in range(9): time.sleep(1.1); uae.shot('f%d'%i); 
perf(); time.sleep(8); perf()
