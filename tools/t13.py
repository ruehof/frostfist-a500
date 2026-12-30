# Endabnahme: Start ueber start.bat, Originalgeschwindigkeit der Diskette
import sys,time,struct,subprocess,os; sys.path.insert(0,'tools'); import uae
assert subprocess.run('tasklist /fi "imagename eq winuae64.exe" /nh',capture_output=True,text=True,errors='replace',encoding='cp850').stdout.count('winuae64')==0
try:
    subprocess.Popen(['cmd','/c',os.path.abspath('start.bat')]); t=time.time(); time.sleep(3); S=uae.syms()
    while time.time()-t<100 and uae.mem(S['MusicOn'],2)!=b'\0\1': time.sleep(1)
    print('spielbereit nach %.0f s'%(time.time()-t)); time.sleep(1); uae.shot('g0'); uae.tap('KEY_F'); time.sleep(4)
    uae.evt('KEY_D',1); time.sleep(.6); uae.evt('KEY_D',0); uae.shot('g1'); print('Mode',uae.mem(S['Mode'],2),'verpasst',uae.mem(S['PerfDrops'],2))
finally: uae.ipc('EVT SPC_QUIT 1')
time.sleep(2); print(subprocess.run('tasklist /fi "imagename eq winuae64.exe" /nh',capture_output=True,text=True,errors='replace',encoding='cp850').stdout.strip())
