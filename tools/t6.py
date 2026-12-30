import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(35); uae.tap('KEY_W'); time.sleep(.1); uae.tap('KEY_F'); time.sleep(3)
uae.warp(True); time.sleep(12); uae.warp(False)
l,m,d,s,c=struct.unpack('>hhHII',uae.mem(S['PerfLast'],14)); print('max %d verpasst %d mittel %.0f Bilder %d'%(m,d,s/c,c))
t=struct.unpack('>16i',uae.mem(S['ProfTab'],64)); N=['Logik','Bilder holen','Copper fertig','Zeichnen','Copperliste','Kaempfer','Effekte','Vorarbeit']
for i in (0,1,2,7,5,6,3,4): print('%-14s mittel %4.0f max %4d'%(N[i],t[i*2]/c,t[i*2+1]))
