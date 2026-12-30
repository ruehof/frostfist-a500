import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(35); inv=sorted((v,k) for k,v in S.items() if v>=0xc00000 and '.' not in k and not k.startswith('_'))
def near(a): 
    c=[x for x in inv if x[0]<=a]; return f'{c[-1][1]}+{a-c[-1][0]:x}' if c else '?'
time.sleep(.5); uae.tap('KEY_F'); time.sleep(.8); r=uae.regs(); print(r)
import re
sp=int(re.search(r'ISP\s+(\w+)',r)[1],16); st=uae.mem(sp,96); L=[struct.unpack_from('>I',st,i)[0] for i in range(0,92,2)]
print([near(x) for x in L if 0xc00000<=x<0xc06000]); pc=int(re.search(r'\n([0-9a-f]{8}) ',r)[1],16); print(near(pc))
for n in ('Mode','Phase','HudMode','VbiCnt','LoopVbi'): print(n,uae.mem(S[n],2).hex())
