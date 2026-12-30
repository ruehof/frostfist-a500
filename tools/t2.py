import sys,time; sys.path.insert(0,'tools'); import uae
S=uae.boot(35)
try:
    print(uae.regs()[:700]); time.sleep(2); uae.shot('titel'); 
    p=uae.mem(S['PerfLast'],14); import struct; print(struct.unpack('>hhHII',p))
finally: uae.stop()
