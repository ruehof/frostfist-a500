import sys,time; sys.path.insert(0,'tools'); import uae
uae.start(); 
try:
    print('poll',uae.proc.poll()); print(repr(uae.ipc('DBG r'))[:900]); time.sleep(6); print(repr(uae.ipc('DBG r'))[:900])
    print(repr(uae.evt('SPC_SCREENSHOT',1))); time.sleep(1); m=uae.mem(0x7900,64); print(len(m),m[:32].hex())
finally: uae.stop()
