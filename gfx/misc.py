"""Portraets, Schlitten, Schriften, Effekte. Alles als Index-Arrays."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import fighters as F
rng = np.random.default_rng(5)

# ---------- Portraets (attached Sprites, 15 Farben)
MCOL = {'klaus':{'S':(245,180,130),'C':(225,30,35),'W':(250,250,255),'K':(26,24,34),'G':(255,190,40),'H':(0,0,0),'R':(180,60,40),'M':(130,130,150)},
        'krampus':{'S':(214,112,74),'C':(112,72,140),'W':(255,250,235),'K':(20,16,26),'G':(255,225,40),'H':(214,180,130),'R':(230,50,50),'M':(150,155,180)}}
def portrait_rgb(ch, w=32, h=28, scale=1.45, ss=4):
    pose = dict(F.POSES[0][1]); pose.update(hy=48, ty=60, hat=(-11,3)); 
    if ch=='krampus': pose.update(ht=-6)
    P = F.build(ch, pose); names=[]
    for q in P:
        if q[0] not in names: names.append(q[0])
    G = [(n,[i for i,q in enumerate(P) if q[0]==n]) for n in names]
    hd = P[[i for i,q in enumerate(P) if q[0]=='h'][1]][2]; cx,cy = (hd[0]+.5,hd[1]+1.5) if ch=='klaus' else (hd[0]-0.5,hd[1]+2.5)
    X,Y = np.meshgrid(((np.arange(w*ss)+.5)/ss-w/2)/scale+cx, (h/2-(np.arange(h*ss)+.5)/ss)/scale+cy)
    p = np.stack([X.ravel(),Y.ravel(),np.full(X.size,40.)],1); hit=np.zeros(len(p),bool); m=np.zeros(len(p),int); act=np.arange(len(p))
    for _ in range(50):
        d,mm,_g = F.field(P,G,p[act]); hh=d<.04; hit[act[hh]]=1; m[act[hh]]=mm[hh]; p[act[~hh],2]-=np.maximum(d[~hh]*.9,.04); act=act[~hh]; act=act[p[act,2]>-40]
    hi=np.nonzero(hit)[0]; q=p[hi]
    N=np.stack([F.field(P,G,q+o)[0]-F.field(P,G,q-o)[0] for o in np.eye(3)*.25],1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    L=F.norm(F.V(.45,.7,.6)); lum=.28+.8*np.clip(N@L,0,1); lum*=(.5+.5*np.clip(F.field(P,G,q+N*2.5)[0]/2.5,0,1)); rim=np.clip(N@F.norm(F.V(-.9,.2,.1)),0,1)**2*.4
    yy=np.repeat(np.linspace(0,1,h*ss),w*ss); img=np.stack([20+30*yy,40+50*yy,90+80*yy],1)
    mc=np.array([MCOL[ch][k] for k in F.MATS],float); img[hi]=mc[m[hi]]*lum[:,None]+rim[:,None]*np.array([90,130,255])
    img=np.clip(img,0,255).reshape(h,ss,w,ss,3).mean((1,3)); 
    img[0]=img[-1]=(255,200,60); img[:,0]=img[:,-1]=(255,200,60); return img

def sleigh_rgb(fr):
    S=8; im=Image.new('RGB',(64*S,22*S),(255,0,255)); D=ImageDraw.Draw(im)
    def L(p,c,w): D.line([(x*S,y*S) for x,y in p],fill=c,width=int(w*S),joint='curve')
    def E(x,y,rx,ry,c): D.ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S],fill=c)
    # Schlitten links, Rentiere rechts
    L([(1,16),(3,19),(20,19),(23,16)],(255,200,70),1.1); L([(6,19),(6,15)],(255,200,70),.9); L([(16,19),(16,15)],(255,200,70),.9)
    D.polygon([(x*S,y*S) for x,y in ((1,6),(5,11),(14,11),(17,8),(20,8),(19,16),(4,16))],fill=(200,24,40)); L([(1,6),(5,11),(14,11),(17,8),(20,8)],(255,220,110),.9)
    E(5.5,6.5,4.4,4.6,(130,84,48)); E(4.2,5.2,2,2.2,(176,120,70)); L([(5,2.6),(7,1.2)],(240,240,250),1)
    E(12.5,7.5,2.6,3.6,(36,140,70)); E(12.8,3.4,2.0,2.0,(250,190,140)); D.polygon([(x*S,y*S) for x,y in ((10.6,2.8),(14.8,2.6),(11,-1.0))],fill=(36,140,70)); L([(14,7),(18,8)],(36,140,70),1.2)
    for i,x in enumerate((32,50)):
        y = 9.5+(i^fr)*1.0; c=(150,96,56); d=(104,62,38)
        L([(18,8.6),(x-4,y+.4),(x+6,y-1)],(255,220,110),.5)
        k=(1 if (fr+i)%2 else -1)
        L([(x-4.5,y+1),(x-6-k*1.6,y+5),(x-7-k*3,y+8)],d,1.1); L([(x+3.5,y+1),(x+5+k*1.8,y+5),(x+5+k*4,y+8)],d,1.1)
        L([(x-4,y+1),(x-4+k*2,y+5),(x-5+k*4,y+8)],c,1.2); L([(x+3,y+1),(x+3-k*2,y+5),(x+4-k*4,y+8)],c,1.2)
        E(x-.4,y,5.6,2.6,c); E(x-1,y-1,4,1.2,(190,130,80)); L([(x+3.6,y-.5),(x+6.2,y-4.6)],c,2.4); E(x+7.4,y-5,2.4,1.5,c); E(x+9.5,y-4.8,.95,.95,(255,40,40) if i else (40,24,20))
        L([(x+6,y-6),(x+4.6,y-8.8),(x+2.8,y-9.4)],(240,220,180),.7); L([(x+6.4,y-6),(x+7.4,y-9.2)],(240,220,180),.7); L([(x+4.8,y-8.4),(x+5.6,y-9.8)],(240,220,180),.6); E(x-6,y-1.4,1,.8,(240,240,250))
    a=np.asarray(im).astype(float); key=(a[:,:,0]==255)&(a[:,:,1]==0)&(a[:,:,2]==255); a=a.reshape(22,S,64,S,3); k=(~key).reshape(22,S,64,S)
    cnt=k.sum((1,3)); col=(a*k[...,None]).sum((1,3))/np.maximum(cnt,1)[:,:,None]; return col, cnt>S*S*.42

def quant15(px, k=15):
    r=np.random.default_rng(3); c=[px[0]]
    for _ in range(k-1):
        d=np.min([((px-q)**2).sum(1) for q in c],0); c.append(px[r.choice(len(px),p=d/d.sum())])
    c=np.array(c,float)
    for _ in range(40):
        a=((px[:,None]-c[None])**2).sum(2).argmin(1)
        for j in range(k):
            if (a==j).any(): c[j]=px[a==j].mean(0)
    return np.clip(np.round(c/17),0,15).astype(int)
def mapc(img,pal): return ((img[:,:,None]-pal[None,None]*17.)**2).sum(3).argmin(2)+1

# ---------- Schrift
SMALL = ImageFont.load_default_imagefont()
def big(sz): return ImageFont.load_default(size=sz)
CH = " !\"%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜß"
F57="""
A 01110 10001 10001 11111 10001 10001 10001|B 11110 10001 10001 11110 10001 10001 11110|C 01111 10000 10000 10000 10000 10000 01111
D 11110 10001 10001 10001 10001 10001 11110|E 11111 10000 10000 11110 10000 10000 11111|F 11111 10000 10000 11110 10000 10000 10000
G 01111 10000 10000 10011 10001 10001 01111|H 10001 10001 10001 11111 10001 10001 10001|I 01110 00100 00100 00100 00100 00100 01110
J 00111 00001 00001 00001 00001 10001 01110|K 10001 10010 10100 11000 10100 10010 10001|L 10000 10000 10000 10000 10000 10000 11111
M 10001 11011 10101 10101 10001 10001 10001|N 10001 11001 11001 10101 10011 10011 10001|O 01110 10001 10001 10001 10001 10001 01110
P 11110 10001 10001 11110 10000 10000 10000|Q 01110 10001 10001 10001 10101 10010 01101|R 11110 10001 10001 11110 10100 10010 10001
S 01111 10000 10000 01110 00001 00001 11110|T 11111 00100 00100 00100 00100 00100 00100|U 10001 10001 10001 10001 10001 10001 01110
V 10001 10001 10001 10001 10001 01010 00100|W 10001 10001 10001 10101 10101 11011 10001|X 10001 10001 01010 00100 01010 10001 10001
Y 10001 10001 01010 00100 00100 00100 00100|Z 11111 00001 00010 00100 01000 10000 11111
0 01110 10001 10011 10101 11001 10001 01110|1 00100 01100 00100 00100 00100 00100 01110|2 11110 00001 00001 01110 10000 10000 11111
3 11110 00001 00001 00110 00001 00001 11110|4 10010 10010 10010 11111 00010 00010 00010|5 11111 10000 11110 00001 00001 00001 11110
6 01110 10000 11110 10001 10001 10001 01110|7 11111 00001 00010 00100 00100 00100 00100|8 01110 10001 10001 01110 10001 10001 01110
9 01110 10001 10001 01111 00001 00001 01110|! 00100 00100 00100 00100 00100 00000 00100|. 00000 00000 00000 00000 00000 00000 00100
, 00000 00000 00000 00000 00000 00100 01000|- 00000 00000 00000 01110 00000 00000 00000|+ 00000 00100 00100 11111 00100 00100 00000
: 00000 00100 00000 00000 00000 00100 00000|* 00100 00100 11111 01110 01110 11011 10001|/ 00001 00001 00010 00100 01000 10000 10000
? 01110 10001 00001 00110 00100 00000 00100|= 00000 00000 11111 00000 11111 00000 00000"""
def font8():
    g={}
    for e in F57.replace('\n','|').split('|'):
        if e: k,*r=e.split(' '); g[k]=np.array([[int(v) for v in x]+[0,0,0] for x in r],bool)
    for u,k in ('ÄA','ÖO','ÜU'): g[u]=g[k]
    out=[]
    for c in CH:
        a=np.zeros((10,8),bool)
        if c in g: a[1:8]=g[c]|np.roll(g[c],1,1)       # fett: 6x7
        if c in 'ÄÖÜ': a[0,0:2]=a[0,4:6]=1; a[1]=0
        out.append(a)
    return out
def font16():
    out=[]; f=big(17)
    for c0 in CH:
        c={'Ä':'A','Ö':'O','Ü':'U','ß':'S'}.get(c0,c0)
        im=Image.new('L',(48,40),0); D=ImageDraw.Draw(im); w=D.textlength(c,font=f); D.text((24-w/2,8),c,font=f,fill=255,stroke_width=0.6)
        a=(np.asarray(im)>110)[11:27,16:32].copy()
        if c0 in 'ÄÖÜ': a[2:]=a[:-2].copy(); a[:3]=0; a[0:2,4:6]=1; a[0:2,10:12]=1
        out.append(a)
    return out
def bigtext(txt,w,h,size,ramp,sp=2,ice=False):
    S=4; f=big(size*S); im=Image.new('L',(w*S,h*S),0); D=ImageDraw.Draw(im)
    tw=sum(D.textlength(c,font=f)+sp*S for c in txt)-sp*S; x=(w*S-tw)/2; bb=D.textbbox((0,0),'H',font=f); y=(h*S-(bb[3]-bb[1]))/2-bb[1]
    for c in txt:
        l=D.textlength(c,font=f)
        if c=='!':      # von Hand: sonst laeuft der Punkt mit dem Strich zusammen
            t=y+bb[1]; H=bb[3]-bb[1]; m=x+l*.5; b=H*.13
            D.polygon([(m-b,t),(m+b,t),(m+b*.7,t+H*.6),(m-b*.7,t+H*.6)],fill=255); D.rectangle((m-b*.9,t+H*.82,m+b*.9,t+H*1.02),fill=255)
        else: D.text((x,y),c,font=f,fill=255,stroke_width=int(size*S*.045))
        x+=l+sp*S
    im=im.transform(im.size,Image.AFFINE,(1,.16,-h*S*.08,0,1,0)); a=np.asarray(im.resize((w,h),Image.LANCZOS))>120
    hh=(bb[3]-bb[1])/S; y0=(h-hh)/2; out=np.zeros((h,w),int)
    for yy in range(h):
        t=(yy-y0)/hh; 
        for th,c in ramp:
            if t<=th: break
        row=np.full(w,c)
        if ice: row=np.where(((np.arange(w)*3+yy*5)%23<3)&(t>.15),6,row); 
        out[yy]=np.where(a[yy],row,0)
    hl=a&~np.roll(a,1,0); out[hl]=6
    o=np.zeros_like(a)
    for dy in range(-1,3):
        for dx in range(-1,3): o|=np.roll(np.roll(a,dy,0),dx,1)
    out[o&~a]=1; 
    if ice: # Eiszapfen
        for xx in range(2,w-2,1):
            col=np.nonzero(a[:,xx])[0]
            if len(col) and rng.random()<.14:
                b=col.max(); L=rng.integers(2,6)
                for k in range(L):
                    if b+1+k<h: out[b+1+k,xx]=6 if k<L-1 else 5
    return out

# ---------- Effekte (Playfield-1-Farben)
def ball(kind,fr):
    h,w=24,32; Y,X=np.mgrid[0:h,0:w].astype(float); cx,cy=20,11.5; d=np.hypot(X-cx,Y-cy); out=np.zeros((h,w),int); ang=np.arctan2(Y-cy,X-cx)
    n=np.sin(X*.9+Y*1.7+fr*2.1)+np.sin(X*.5-Y*1.1+fr*3.7)
    tail=(X<cx)&(np.abs(Y-cy)<(9.5*(X/cx)**.7+n*1.2))
    if kind==0:
        out[tail&(n>.2)]=5; out[tail&(n>1.0)]=6; out[d<10+.5*n]=5; out[d<8.6]=6; out[(d<8.6)&((X-cx)*.5+(Y-cy)*.9>3.4)]=5
        for k in range(6):
            t=k*np.pi/3+fr*.5
            for r in range(9,13): x,y=int(cx+np.cos(t)*r),int(cy+np.sin(t)*r); out[min(max(y,0),h-1),min(max(x,0),w-1)]=6
    else:
        out[tail&(n>-.6)]=3; out[tail&(n>.4)]=7; out[d<10.5+n]=3; out[d<8.8+n*.7]=7; out[d<5+n*.6]=6
    return out
def spark(kind,fr):
    h=w=32; Y,X=np.mgrid[0:h,0:w]-15.5; d=np.hypot(X,Y); a=np.arctan2(Y,X); out=np.zeros((h,w),int)
    if kind==0:
        r=[8,13,15.5][fr]; q=np.abs(np.cos(a*4+fr*.4))**3*r+[3,4,2][fr]
        out[d<q]=7; out[d<q*.72]=6
        if fr==2: out[d<9]=0
        out[(d<q+1.3)&(d>=q)]=3
    else:
        r=[7,11,14][fr]; out[(np.abs(d-r)<1.6)]=5; out[(np.abs(d-r)<.8)]=6; out[(np.abs(X)+np.abs(Y)<6-fr*2)]=6
    return out
def digits():
    out=[]; f=big(19)
    for c in '0123456789':
        im=Image.new('L',(16,20),0); D=ImageDraw.Draw(im); w=D.textlength(c,font=f); D.text((8-w/2,-3),c,font=f,fill=255,stroke_width=.25); a=np.asarray(im)>120; a=a[:18]
        o=np.zeros_like(a)
        for dy in (0,1):
            for dx in (0,1): o|=np.roll(np.roll(a,dy,0),dx,1)
        r=np.where(a,7,np.where(o,1,0)); r[:7][a[:7]]=6; out.append(r)
    return out
