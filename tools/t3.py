import sys,time; sys.path.insert(0,'tools'); import uae
S=uae.boot(35)
r=uae.ipc('DBG e'); print([l for l in r.split('\n') if any(k in l for k in ('DIW','DDF','BPLCON'))])
print(uae.mem(0xe500,64).hex())
