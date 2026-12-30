"""Packt alles: Speicherplan, Chip-Image, Fast-Ueberhang, Copperliste, Assembler-Includes."""
import numpy as np, struct, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import fighters as F, misc as M, sound as S, stage as ST
TOP=52; LINES=216; HUDL=32; FEET=190; PFW=56; PFROW=PFW*3; PFH=160; BGW=72
PFA=0x1000; HUD=PFA+PFROW*PFH; PFB=HUD+PFROW*HUDL; COP1=PFB+PFROW*PFH; COPSZ=12800; COP2=COP1+COPSZ; CACHE=COP2+COPSZ; CSLOT=5760; CHIP=CACHE+CSLOT*6
CHIPEND=0x80000-1024
eq={}; inc=[]; chip=bytearray(); w16=lambda l: b''.join(struct.pack('>H',int(v)&0xffff) for v in l)
def put(b,name=None):
    if len(chip)&1: chip.append(0)
    a=CHIP+len(chip); chip.extend(b)
    if name: eq[name]=a
    return a
def bits(a):   # bool HxW(16er) -> bytes
    return np.packbits(a.astype(np.uint8),axis=1).tobytes()
def pad16(a): 
    w=(a.shape[1]+15)//16*16; return np.pad(a,((0,0),(0,w-a.shape[1])))
rgb=lambda c:(int(c[0])<<8)|(int(c[1])<<4)|int(c[2])

# --- Buehne
z=np.load('build/stage.npz'); idx=z['idx']; pals=z['pals']
bg=bytearray(2)
for y in range(LINES):
    for p in range(3): bg+=np.packbits((idx[y]>>p)&1).tobytes()
bg+=bytes(64); eq['BGPIC']=put(bg)+2
# --- Samples
put(bytes(4),'NULLSMP'); st=[]
for n in S.NAMES:
    d,loop=S.S[n]; d=d.tobytes(); d+=bytes(len(d)&1); a=put(d); st.append((n,a,len(d)//2,loop//2))
# --- Portraets + Schlitten (gemeinsame 15 Farben)
pr=[M.portrait_rgb('klaus'),M.portrait_rgb('krampus')]; sl=[M.sleigh_rgb(f) for f in (0,1)]
allp=np.concatenate([p.reshape(-1,3) for p in pr]+[np.repeat(c[m],3,0) for c,m in sl]); p15=M.quant15(allp)
pi=[M.mapc(p,p15) for p in pr]; si=[np.where(m,M.mapc(c,p15),0) for c,m in sl]
def spr(ix,x0,lo): # eine Spritespalte: Datenworte
    out=[]
    for r in ix[:,x0:x0+16]:
        for b in ((0,1) if lo else (2,3)): out.append(int(''.join(str((v>>b)&1) for v in r),2))
    return w16(out)
def ctl(x,y,h,att=0):
    hs=x+144; vs=y+TOP; ve=vs+h
    return w16([((vs&255)<<8)|(hs>>1), ((ve&255)<<8)|((vs>>8)<<2)|((ve>>8)<<1)|(hs&1)|(att<<7)])
porA=[]
for k,x in ((0,2),(1,274)):
    for c in (0,1):
        for lo in (1,0): porA.append(put(ctl(x+c*16,2,28,1)+spr(pi[k],c*16,lo)+bytes(4)))
put(bytes(8),'NULLSPR')
for f in (0,1):
    a=[put(spr(si[f],c*16,lo)+bytes(4)) for c in range(4) for lo in (1,0)]; eq[f'SLEIGH{f}']=a[0]
eq['SLEIGHSZ']=22*4+4
# --- BOB-Effekte, Texte
def bob(a,name,mask=True):
    a=pad16(a); d=(bits(a>0) if mask else b'')+b''.join(bits((a>>p)&1) for p in range(3)); put(d,name); eq[name+'_W']=a.shape[1]//16; eq[name+'_H']=a.shape[0]
for i in (0,1): bob(M.ball(0,i),f'BALLA{i}'); bob(M.ball(1,i),f'BALLB{i}'); bob(M.ball(0,i)[:,::-1],f'BALLAL{i}'); bob(M.ball(1,i)[:,::-1],f'BALLBL{i}')
for i in range(3): bob(M.spark(0,i),f'SPARK{i}'); bob(M.spark(1,i),f'BSPARK{i}')
R=((.40,6),(.68,7),(9,3)); RI=((.42,6),(.62,5),(9,5))
for n,t in (('T_R1','RUNDE 1'),('T_R2','RUNDE 2'),('T_R3','FINALE!'),('T_FIGHT','KAMPF!'),('T_KO','K.O.!'),('T_TIME','ZEIT UM'),('T_KLAUS','KLAUS SIEGT'),('T_KRAMP','KRAMPUS SIEGT'),('T_DRAW','REMIS')):
    bob(M.bigtext(t,208,36,21 if len(t)>11 else 25 if len(t)>10 else 30,R),n,False)
bob(M.bigtext('FROSTFAUST',288,58,44,RI,1,True),'LOGO',False)
# --- Kaempfer
hdr={}; fast=bytearray(); alt=0; lost=0; tot=0; fm=np.load('build/fighters.npz'); recs=[]
cl={'klaus':{8:2,9:3,10:3},'krampus':{8:1,9:2,10:5}}
for ci,ch in enumerate(('klaus','krampus')):
    for fi,name in enumerate(F.NAMES):
        a=fm[f'{ch}_{fi}'].astype(int); a[F.H-F.OY+1:]=0; a[:4]=0
        if ci==1: a=a[:,::-1]                      # Krampus liegt nach links blickend im Chip-RAM
        ox=F.OX if ci==0 else F.W-F.OX
        c=a>=8; col=c.sum(0); s=np.convolve(col,np.ones(64,int),'valid'); x0=int(s.argmax()); best=s.max()
        xs=np.nonzero(col)[0]; 
        if xs.max()-xs.min()<64: x0=int(xs.min())
        out=c.copy(); out[:,x0:x0+64]=False; lost=max(lost,out.sum()); 
        for k,v in cl[ch].items(): a[out&(a==k)]=v
        c=a>=8; ys=np.nonzero(c.any(1))[0]; xs=np.nonzero(c.any(0))[0]; x0=int(xs.min()); ncol=(xs.max()-x0)//16+1; sp=np.where(c,a-7,0)[ys.min():ys.max()+1]; sp=np.pad(sp,((0,0),(0,80)))[:,x0:x0+ncol*16]
        yy=np.nonzero((a>0).any(1))[0]; xx=np.nonzero((a>0).any(0))[0]; b=a[yy.min():yy.max()+1, xx.min():xx.max()+1]; b=pad16(b); W16=b.shape[1]; pl=np.where(b>=8,0,b)
        d=bits(b>0)+b''.join(bits((pl>>p)&1) for p in range(3)); so=len(d)
        for k in range(ncol): d+=spr(sp,k*16,1)+bytes(4)
        maxd=max(globals().get('maxd',0),len(d)); assert len(d)<=CSLOT-32,(name,len(d))
        recs.append([ci,fi,W16//16,b.shape[0],int(xx.min())-ox,F.H-F.OY-int(yy.min()),int(ncol),sp.shape[0],x0-ox,F.H-F.OY-int(ys.min()),so,d]); tot+=len(d)
# Chip fuellen, Rest nach Fast
RARE=['getup','win0','win1','lie','fall1','throw0','upper0','jkick','sweep0']   # seltene Bilder zuerst auslagern
prio=sorted(range(len(recs)),key=lambda i:RARE[::-1].index(F.NAMES[recs[i][1]])+1 if F.NAMES[recs[i][1]] in RARE else 0)
n_over=0
for i in prio:
    r=recs[i]
    if CHIP+len(chip)+len(r[-1])<CHIPEND: r.append(put(r[-1]))
    else: r.append(0x80000000|len(fast)); fast+=r[-2]; n_over+=1
FASTFILE=len(fast); off=FASTFILE
for r in recs: r.append(0x80000000|off); off+=len(r[-3])
FASTTOTAL=off
H=[]
for ci in (0,1):
    for face in (0,1):        # 0 = blickt rechts
        prim = face==ci
        for r in [q for q in recs if q[0]==ci]:
            _,fi,w,h,xo,yt,nc,sh,sx,sy,so,d,pa,aa=r
            if not prim: xo=-(xo+w*16); sx=-(sx+nc*16)
            H.append(struct.pack('>HHhhHHhhIHH',w,h,xo,yt,nc,sh,sx,sy,pa if prim else aa,so,len(d)))
nf=len(F.NAMES)
# --- Copperliste
cop=[]; P={}; 
def mv(r,v,name=None):
    if name is not None: P.setdefault(name,[]).append(len(cop)*2+2)
    cop.extend((r,v))
def wait(v,h=7,m=0xfffe): cop.extend((((v&255)<<8)|h,m))
def ptr(r,a,name=None):
    if name: P.setdefault(name,[]).append(len(cop)*2+2)
    mv(r,a>>16); mv(r+2,a&0xffff)
HUDP=[0,(12,2,0),(5,1,2),(9,12,15),(6,7,10),(15,15,15),(15,11,2)]
pf1=[(0,0,0)]+[tuple(c) for c in F.PF[1:]]; hud=[(0,0,0),(0,0,1),(15,13,2),(8,0,1),(9,12,15),(6,7,10),(15,15,15),(15,11,2)]
refl=[tuple(int(round(c[i]*.30+(2.6,4.6,8.6)[i]*.72)) for i in range(3)) for c in pf1]
mv(0x8e,0x3491); mv(0x90,0x0cc7); mv(0x92,0x38); mv(0x94,0xd8); mv(0x100,0x6600,'BPLCON0'); mv(0x102,0); mv(0x104,0x20); mv(0x108,PFROW-42); mv(0x10a,BGW*3-42)
for i in range(3): ptr(0xe0+i*8,HUD+6+i*PFW); 
for i in range(3): ptr(0xe4+i*8,eq['BGPIC']+i*BGW,'BGPTR')
for i in range(8): ptr(0x120+i*4,porA[i],'PORPTR')
mv(0x180,1,'COL0')
for i in range(1,8): mv(0x180+i*2,rgb(hud[i]))
for i in range(15): mv(0x1a2+i*2,rgb(p15[i]))
pal=pals[0]; SLY=34; FSY=59
for y in range(LINES):
    if y+TOP==256: cop.extend((0xffdf,0xfffe))
    wait(y+TOP); mv(0x102,0,'CON1'); mv(0x10a,BGW*3-42,'MOD2')
    for i in range(7): mv(0x192+i*2,rgb(pal[y][i]),'PAL')
    if y<30:
        g=y%32; mv(0x184,rgb([(15,15,8),(15,14,4),(15,13,1),(15,11,0),(14,9,0),(13,7,0),(12,5,0),(10,3,0)][min(max(y-7,0),7)]),'HUDGRAD')
    if y==31:
        mv(0x108,0,'PF1JMP')
        for i in range(1,8): mv(0x180+i*2,rgb(pf1[i]))
    if y==32: mv(0x108,PFROW-42)
    if y in (32,33):
        for k in range((y-32)*4,(y-32)*4+4):
            ptr(0x120+k*4,eq['NULLSPR'],'SLPTR'); mv(0x140+k*8,0,'SLPOS'); mv(0x142+k*8,0,'SLCTL')
    if y in (56,57):
        for k in range((y-56)*4,(y-56)*4+4):
            ptr(0x120+k*4,eq['NULLSPR'],'FSPTR'); mv(0x140+k*8,0,'FSPOS'); mv(0x142+k*8,0,'FSCTL')
    if y==58:
        for k in range(4):
            for j in range(3): mv(0x1a2+k*8+j*2,0,'FSCOL')
    if 60<=y<120: mv(0x18a,rgb(pf1[5]),'RAST')
    if y==191:
        mv(0x108,-(2*PFROW)-42)
        for i in range(1,5): mv(0x180+i*2,rgb(refl[i]))
    if y==192:
        for i in range(5,8): mv(0x180+i*2,rgb(refl[i]))
NCLR=6
wait(LINES+TOP,7,0x7ffe); mv(0x40,0x100); mv(0x42,0)
for i in range(NCLR):
    cop.extend((1,0x7ffe)); P.setdefault('CLR',[]).append(len(cop)*2+2); ptr(0x54,eq['NULLSMP']); mv(0x66,0); mv(0x58,0x41)
cop.extend((1,0x7ffe)); mv(0x9c,0x8010); cop.extend((0xffff,0xfffe))
COPLEN=len(cop)*2; assert COPLEN<=COPSZ,COPLEN
open('build/cop.bin','wb').write(w16(cop))
# --- Aurora: 16 Phasen x 64 Zeilen x 7 Farben je Variante
def aur(p):
    out=[]
    for ph in range(16):
        for y in range(64):
            for c in p[y]:
                c=c.astype(float); g=(max(c[1],c[2])-c[0]*.6) if c.min()<11 else 0; g=max(g-3,0)/9
                k=1+g*.55*np.sin(y/7.+ph*np.pi/8)+g*.25*np.sin(y/3.1-ph*np.pi/4); out.append(rgb(np.clip(np.round(c*k),0,15)))
    return out
open('build/aurora.bin','wb').write(w16(sum((aur(p) for p in pals),[])))
open('build/pals.bin','wb').write(w16([rgb(c) for p in pals for y in p for c in y]))
open('build/frames.bin','wb').write(b''.join(H))
# --- Musik
rows,loop=S.song(); b=b''
for r in rows:
    for e in r:
        if e is None: b+=bytes(4)
        elif e[1]<0: b+=bytes([255,0,0,0])
        else:
            i=S.NAMES.index(e[0]); per=S.period(e[1],e[0]) if e[0] in('bell','bass','strg') else 212
            if e[0]=='bass': per*=1
            b+=struct.pack('>BBH',i+1,e[2],max(per,113))
open('build/song.bin','wb').write(b); eq['SONGLEN']=len(rows)*16; eq['SONGLOOP']=loop*16
# --- Schriften, Ziffern
f8=M.font8(); f16=M.font16()
open('build/font8.bin','wb').write(b''.join(bits(g) for g in f8)); open('build/font16.bin','wb').write(b''.join(bits(g) for g in f16))
open('build/digits.bin','wb').write(b''.join(bits((d>>p)&1) for d in M.digits() for p in range(3)))
# --- Ladebild (1 Plane 320x24)
from PIL import Image, ImageDraw
im=Image.new('L',(320,24),0); D=ImageDraw.Draw(im); t='FROSTFAUST wird geladen ...'; f=M.big(18); D.text((160-D.textlength(t,font=f)/2,0),t,font=f,fill=255)
open('build/loadtxt.bin','wb').write(bits(np.asarray(im)>120))
# --- Include
eq.update(TOP=TOP,LINES=LINES,PFA=PFA,PFB=PFB,HUD=HUD,COP1=COP1,COP2=COP2,CACHE=CACHE,CSLOT=CSLOT,CHIPIMG=CHIP,CHIPLEN=len(chip),FASTFILE=FASTFILE,FASTTOTAL=FASTTOTAL,COPLEN=COPLEN,NFR=nf,NCLR=NCLR,FSY=FSY,SLY=SLY,FEET=FEET,PFROW=PFROW,PFW=PFW,BGW=BGW)
o=[f'{k}\tequ\t{v}' for k,v in eq.items()]
for i,n in enumerate(F.NAMES): o.append(f'FR_{n.upper()}\tequ\t{i}')
for i,n in enumerate(S.NAMES): o.append(f'SM_{n.upper()}\tequ\t{i+1}')
for k in ('BPLCON0','COL0','BGPTR','PORPTR','PF1JMP','SLPTR','SLPOS','SLCTL','FSPTR','FSPOS','FSCTL','FSCOL','CLR'): o.append(f'CO_{k}\tequ\t{P[k][0]}')
o.append(f'CO_SPRSTEP\tequ\t{P["FSPOS"][1]-P["FSPOS"][0]}')
open('build/equ.i','w').write('\n'.join(o)+'\n')
t=[]; dcw=lambda l,n:t.append(n+':\n'+'\n'.join('\tdc.w\t'+','.join(map(str,l[i:i+16])) for i in range(0,len(l),16)))
dcw(P['PAL'],'pal_offs'); dcw(P['FSPTR'],'fsptr_offs'); dcw(P['SLPTR'],'slptr_offs'); dcw(P['CLR'],'clr_offs'); dcw(P['PORPTR'],'por_offs')
t.append('smp_tab:'); [t.append(f'\tdc.l\t{a}\n\tdc.w\t{l},{lp}\t; {n}') for n,a,l,lp in st]
sin=[int(round(127*np.sin(i*2*np.pi/256))) for i in range(256)]; dcw([v&0xffff for v in sin],'sintab')
fmap=[0]*256
for i,c in enumerate(M.CH): fmap[c.encode('latin1')[0]]=i
t.append('chmap:\n'+'\n'.join('\tdc.b\t'+','.join(map(str,fmap[i:i+16])) for i in range(0,256,16)))
# generierter, entrollter Code fuer Copper-Aenderungen
c1=P['CON1']; m2=P['MOD2']
# Rollbaender: a0=Copperliste d0=CON1-Wert
for n,(a,b_) in {'sky':(0,68),'mount':(68,104),'town':(104,150)}.items():
    t.append(f'set_{n}:'); t+= [f'\tmove.w\td0,{c1[y]}(a0)' for y in range(a,b_)]; t.append('\trts'); eq['x']=0
t.append(f'MOD_SKYEND\tequ\t{m2[67]}\nMOD_MOUNTEND\tequ\t{m2[103]}\nMOD_TOWNEND\tequ\t{m2[149]}')
# Boden: a0=Copper a1=con1-Tab a2=Wortversatz-Tab a3=Welle d0=16.16 Roll d1=Schritt d4=voriger Versatz d5=mod-Basis
t.append('set_floor:')
for y in range(150,216):
    if y==192: t.append('\trts\nset_ice:')
    t.append(f'\tmove.l\td0,d2\n\tswap\td2\n\tadd.w\td2,d2\n\tmove.w\t(a1,d2.w),d3')
    if y>=192: t.append('\tor.w\t(a3)+,d3')
    t.append(f'\tmove.w\td3,{c1[y]}(a0)\n\tmove.w\t(a2,d2.w),d3\n\tmove.w\td3,d2\n\tsub.w\td4,d3\n\tadd.w\td5,d3\n\tmove.w\td3,{m2[y-1]}(a0)\n\tmove.w\td2,d4\n\tadd.l\td1,d0')
t.append('\trts')
for par in (0,1):
    t.append(f'aurora{par}:')
    for y in range(par,64,2):
        for i in range(7): t.append(f'\tmove.w\t(a1)+,{P["PAL"][y*7+i]}(a0)')
        t.append('\tlea\t14(a1),a1')
    t.append('\trts')
dcw(P['CON1'],'con1_offs')
t.append('rast_offs:\n\tdc.w\t'+','.join(map(str,P['RAST'][:30]))+'\n\tdc.w\t'+','.join(map(str,P['RAST'][30:])))
open('build/tables.i','w').write('\n'.join(t)+'\n')
open('build/chip.bin','wb').write(chip); open('build/fast.bin','wb').write(fast)
print(f'Chip-Image {len(chip)} @{CHIP:#x} Ende {CHIP+len(chip):#x}; Kaempfer {tot}; Ueberhang {n_over} Bilder {FASTFILE}; Fast gesamt {FASTTOTAL}; Copper {COPLEN}; verlorene Stoffpixel max {lost}; HUD {HUD:#x}')
print('groesstes Bild',maxd,'hoechste Bilder:',sorted([(r[5],F.NAMES[r[1]]) for r in recs])[-4:], 'breiteste', max(r[2] for r in recs))
