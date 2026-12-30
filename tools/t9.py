import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(35); uae.tap('KEY_S'); uae.tap('KEY_S'); uae.tap('KEY_F'); time.sleep(3.2)
dn=lambda k:uae.evt('KEY_'+k,1); up=lambda k:uae.evt('KEY_'+k,0); sl=time.sleep
st=lambda:[struct.unpack('>9h',uae.mem(S[k]+20+2,18)) for k in ('Fighter1','Fighter2')]
def rel():
    for k in 'WASDFG': up(k)
print(st())
dn('D'); sl(1.0); rel(); sl(.1)
def do(name,steps,wait):
    for k,t in steps: dn(k); sl(t)
    sl(wait); uae.shot(name); rel(); sl(.9)
do('m0',[('F',.02)],.03); do('m1',[('D',.0),('F',.02)],.06); do('m2',[('S',.03),('F',.02)],.06); do('m3',[('W',.0),('F',.02)],.08)
do('m4',[('S',.05),('D',.0),('F',.02)],.50); do('m5',[('A',.0),('F',.02)],.12); do('m6',[('W',.3),('F',.02)],.05)
# P2 wehrt ab: haelt zurueck (Cursor rechts)
uae.evt('KEY_CURSOR_RIGHT',1) ; do('m7',[('D',.3),('F',.02)],.06); print(st())
