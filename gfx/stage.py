"""Buehne: 576x216, 3 Planes, je Rasterzeile 7 frei gewaehlte Farben (Copper) + Farbe 0."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W,H = 576,216
HOR = 150            # Beginn Eisflaeche
FEET = 190
BG0 = np.array([0,0,1])*17.
rng = np.random.default_rng(24)

def factor(y): return 0.5+(y-HOR)/(FEET-HOR)*0.5

def noise1(n, step, seed):
    r = np.random.default_rng(seed); k = r.random(n//step+3); x = np.arange(n)/step; i = x.astype(int); f = x-i; f = f*f*(3-2*f)
    return k[i]*(1-f)+k[i+1]*f

def lerp(a,b,t): return np.array(a)*(1-t)+np.array(b)*t

def paint():
    img = np.zeros((H,W,3)); Y,X = np.mgrid[0:H,0:W].astype(float)
    # Himmel
    stops = [(0,(8,8,44)),(40,(12,20,72)),(70,(30,48,118)),(104,(104,112,168))]
    for y in range(HOR):
        for (a,ca),(b,cb) in zip(stops,stops[1:]):
            if a<=y<=b: img[y]=lerp(ca,cb,(y-a)/(b-a))
        if y>104: img[y]=(104,112,168)
    # Polarlicht (nur Zeilen < 64)
    for s,(cy,amp,col,ht) in enumerate([(40,9,(40,235,130),34),(50,7,(60,190,220),26),(30,8,(170,70,220),24)]):
        base = cy+amp*np.sin(X[0]/47+s*2)+amp*.5*np.sin(X[0]/19+s)
        ray = .35+.65*noise1(W,9,s+3)*noise1(W,40,s+9)*1.6
        up = base[None]-Y; I = np.where(up>0, np.exp(-up/ht*2.2)*np.minimum(up/3,1), 0)*ray[None]*np.clip((66-Y)/16,0,1)
        img += I[:,:,None]*np.array(col)*.95
    # Sterne
    for _ in range(170):
        x,y = rng.integers(0,W),int(rng.integers(0,60)); img[y,x]=np.maximum(img[y,x],rng.choice([140,190,255]))
    # Mond
    mx,my,r = 250,38,17; d = np.hypot(X-mx,Y-my)
    img += (np.exp(-np.maximum(d-r,0)/9)*70*(Y<66))[:,:,None]*np.array([.9,.95,1.])
    m = np.clip(r+.5-d,0,1)[:,:,None]; sh = 1-.12*(np.hypot(X-mx+6,Y-my-5)<5)-.10*(np.hypot(X-mx-6,Y-my+4)<4)-.08*(np.hypot(X-mx+2,Y-my+8)<3)
    img = img*(1-m)+m*np.stack([250*sh,246*sh,225*sh],2)
    # Berge
    def ridge(base,amp,seed):
        return base-amp*(noise1(W,64,seed)*.62+noise1(W,23,seed+1)*.27+noise1(W,7,seed+2)*.11)
    for base,amp,seed,lit,shd in ((108,62,11,(150,166,220),(52,60,122)),(113,52,37,(226,236,255),(38,46,100))):
        h = ridge(base,amp,seed); h = 110-(110-h)*min(1,42/(110-h.min())); slope = np.gradient(np.convolve(h,np.ones(5)/5,'same'))
        n2 = noise1(W*2,5,seed+7)
        for x in range(4,W-4):
            y0 = int(np.clip(h[x],66,111))
            for y in range(y0,112):
                k = n2[(x+y*2)%(2*W)]; L = slope[x]*1.6 + (k-.5)*.8 > 0
                c = np.array(shd if L else lit,float); snow = np.clip((y-y0)/26-k*.5,0,1); c = c*(1-snow*.35)
                f = np.clip((y-88)/14,0,1)**1.3; img[y,x] = lerp(c,(104,112,168),f)
    img[103:HOR] = (104,112,168)
    img[:, :6] = img[:, 6:7]; img[:, -6:] = img[:, -7:-6]
    # Dorf in 4-facher Aufloesung
    S = 4; v = Image.new('RGBA',(W*S,H*S),(0,0,0,0)); D = ImageDraw.Draw(v)
    def poly(p,c): D.polygon([(x*S,y*S) for x,y in p],fill=c)
    def rect(x,y,w,h,c): D.rectangle([x*S,y*S,(x+w)*S-1,(y+h)*S-1],fill=c)
    def ell(x,y,r,c,r2=None): r2=r2 or r; D.ellipse([(x-r)*S,(y-r2)*S,(x+r)*S,(y+r2)*S],fill=c)
    ys = 149
    for x in range(0,W,3):   # Schneehuegel und Tannen dahinter
        t = 128-6*np.sin(x/50)-3*np.sin(x/17); rect(x,t,3,30,(120,136,190))
    for i in range(46):
        x = i*13+rng.integers(-4,5); h = rng.integers(14,26); b = 134
        for k in range(3): poly([(x-6+k*1.2,b-k*h/4),(x+6-k*1.2,b-k*h/4),(x,b-h*.45-k*h/4)],(24,44,72) if i%3 else (34,58,88))
    def house(x,w,h,wall,roofh,win=2,beam=(74,40,28),chim=True):
        y = ys-h; rect(x,y,w,h,wall); rect(x+w*.78,y,w*.22,h,tuple(int(c*.72) for c in wall))
        for bx in (0,w/2-1,w-2): rect(x+bx,y,2,h,beam)
        for by in (0,h/2-1,h-2): rect(x,y+by,w,2,beam)
        D.line([(x*S,(y+h/2)*S),((x+w/2)*S,y*S)],fill=beam,width=6); D.line([((x+w)*S,(y+h/2)*S),((x+w/2)*S,y*S)],fill=beam,width=6)
        poly([(x-4,y+1),(x+w+4,y+1),(x+w/2,y-roofh)],(232,240,255)); poly([(x+w/2,y-roofh),(x+w+4,y+1),(x+w/2+2,y+1)],(150,170,220))
        poly([(x+2,y+1),(x+w-2,y+1),(x+w/2,y-roofh+6)],wall); rect(x+w/2-2,y-roofh/2+1,4,4,(255,214,90))
        if chim: rect(x+w*.72,y-roofh*.86,4,roofh*.6,(110,56,44)); rect(x+w*.72-1,y-roofh*.86-1.5,6,2,(240,246,255))
        n = win
        for i in range(n):
            wx = x+(i+.5)*w/n-3
            for wy in ((y+h*.14,) if h<24 else (y+h*.12,y+h*.62)):
                rect(wx-.7,wy-.7,7.4,8.4,beam); rect(wx,wy,6,7,(255,206,84)); rect(wx+2.6,wy,.8,7,beam); rect(wx,wy+3,6,.8,beam); rect(wx-1,wy+7.4,8,1.4,(240,246,255))
    house(6,34,27,(196,150,104),15); house(48,28,24,(168,80,60),14); house(84,38,28,(210,180,140),16,3)
    # Kirche
    rect(136,113,14,36,(176,170,176)); rect(146,113,4,36,(120,116,136)); poly([(134,114),(152,114),(143,105)],(226,236,255)); poly([(143,105),(152,114),(144,114)],(150,170,220))
    ell(143,121,3,(255,226,130)); rect(150,128,30,21,(188,180,184)); poly([(148,129),(184,129),(178,117),(151,117)],(230,238,255))
    for i in range(3): rect(155+i*8,134,3.4,9,(255,196,70)); ell(156.7+i*8,134,1.7,(255,196,70))
    house(190,30,25,(110,130,150),14); 
    # Weihnachtsbaum
    tx = 262; rect(tx-2.5,142,5,8,(84,48,30))
    for k,(w,y0,y1) in enumerate(((20,143,124),(16,133,115),(11,123,108))):
        poly([(tx-w,y0),(tx+w,y0),(tx,y1)],(20,98,54)); poly([(tx-w,y0),(tx-w*.2,y0),(tx,y1)],(38,140,74))
        poly([(tx-w,y0),(tx-w+7,y0-1),(tx-w*.62,y0-6)],(230,240,255))
    for i in range(22):
        t = rng.random(); y = 112+t*29; w = 2+t*14; x = tx+rng.uniform(-w,w); ell(x,y,.95,[(255,60,50),(255,220,70),(90,170,255),(255,255,255)][i%4])
    ell(tx,107,2.4,(255,236,120))
    house(296,40,27,(214,170,110),16,3); house(344,30,24,(150,72,66),13)
    # Marktbuden
    for bx,c in ((384,(210,36,40)),(420,(30,120,70)),(456,(210,36,40))):
        rect(bx,130,30,19,(104,62,40)); rect(bx+2,132,26,9,(255,190,80)); 
        for i in range(4): ell(bx+6+i*6,140,2,[(200,60,50),(240,240,230),(90,160,90),(220,150,60)][i])
        for i in range(6): poly([(bx-2+i*5.8,130),(bx+3.8+i*5.8,130),(bx+4+i*4.4+3.6,122),(bx+4+i*4.4,122)],c if i%2 else (240,240,246))
        rect(bx+3,120.6,25,2,(240,246,255))
    house(494,36,28,(200,140,96),15); house(538,32,25,(170,164,150),14)
    # Lichterketten
    for x0 in range(0,W,48):
        for i in range(13):
            x = x0+i*4; y = 117+7*(1-((i-6)/6.)**2); ell(x,y,1.0,[(255,80,60),(255,230,90),(110,200,255)][i%3])
    rect(0,146.5,W,5,(226,236,255))
    va = np.asarray(v.resize((W,H),Image.LANCZOS)).astype(float); a = va[:,:,3:]/255; img = img*(1-a)+va[:,:,:3]*a
    # Lichtschein der Fenster
    glow = Image.fromarray(np.clip((va[:,:,:3]*a-(150,110,40))*(va[:,:,0:1]>240)*(va[:,:,2:3]<140),0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    img[104:HOR] += np.asarray(glow).astype(float)[104:HOR]*.8
    # Eisflaeche, perspektivisch
    lights = np.clip(img[118:148].mean(0),0,255)
    for y in range(HOR,H):
        f = factor(y); x = np.arange(W); wx = (x-160)/f; depth = 40/f
        t = (y-HOR)/(H-HOR); base = lerp((120,150,206),(34,62,128),min(1,t*1.25))
        n = .5*np.sin(wx/23+depth*.9)+.35*np.sin(wx/9.1-depth*1.7)+.3*np.sin(wx/41+2)
        row = base[None]*(1+.13*n)[:,None]
        # Lichtspiegelungen des Dorfs, nach vorn schwaecher
        src = np.clip(((x-160)/f*.5+160),0,W-1).astype(int); row += (lights[src]-128)*(.62*(1-t)**2)*np.array([1.15,.9,.55])
        # Eisfugen: Fluchtlinien und Querfugen
        g = np.abs(((wx+24)%64)-32); row[g>31.0-.5/f] = lerp(row[g>31.0-.5/f],(180,212,248),.40)
        img[y] = row
    for d in (76,68,60.5,53.5,47,41,35.6,31): 
        y = int(round(HOR+(40/d-.5)/.5*(FEET-HOR)))
        if HOR+3<y<H: img[y] = img[y]*.72+np.array((170,205,245))*.28; img[min(y+1,H-1)] *= .86
    for _ in range(26):      # Schneeflecken, Risse
        X0 = rng.uniform(-160,430); y0 = rng.uniform(HOR+4,H-2); 
        for y in range(max(HOR,int(y0-2)),min(H,int(y0+3))):
            f = factor(y); w = rng.uniform(8,26)*f*np.sqrt(max(0,1-((y-y0)/3)**2)); a0,a1 = int(160+X0*f-w),int(160+X0*f+w); a0=max(a0,0)
            if a1>a0: img[y,a0:a1] = img[y,a0:a1]*.5+np.array((215,230,255))*.5
    img[HOR:HOR+2] = (214,228,250)
    return np.clip(img,0,255)

BAY = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def quant(img, k=7):
    idx = np.zeros((H,W),np.uint8); pal = np.zeros((H,k,3),int); prev = None
    for y in range(H):
        px = img[y]; sat = px.max(1)-px.min(1); w = 1+(px.max(1)>200)*1.0+sat/90 + ((px.max(1)>180)&(y<64))*3
        if 104<=y<149: w = w*(1+3.0*(abs(np.arange(W)-262)<21)*(px[:,1]>px[:,0]))
        best = None
        for trial in range(3):
            if trial==0 and prev is not None: c = prev.copy()
            else:
                r = np.random.default_rng(y*7+trial); c = [px[r.integers(W)]]
                for _ in range(k-1):
                    d = np.min([((px-q)**2).sum(1) for q in c],0)*w; c.append(px[r.choice(W,p=d/d.sum())] if d.sum()>0 else px[0])
                c = np.array(c)
            for _ in range(14):
                d = ((px[:,None]-c[None])**2).sum(2); a = d.argmin(1)
                for j in range(k):
                    s = a==j
                    if s.any(): c[j] = (px[s]*w[s,None]).sum(0)/w[s].sum()
            e = (d.min(1)*w).sum()*(0.8 if trial==0 else 1)
            if best is None or e<best[0]: best = (e,c.copy())
        c = np.clip(np.round(best[1]/17),0,15)
        if prev is not None:   # Reihenfolge an Vorzeile angleichen
            order=[]; left=list(range(k)); cc=c*17
            for j in range(k):
                q=min(left,key=lambda i:((cc[i]-prev[j])**2).sum()); order.append(q); left.remove(q)
            c = c[order]
        else: c = c[np.argsort(c.sum(1))]
        prev = c*17.; pal[y] = c
        allc = np.vstack([BG0,c*17.]); 
        sp = 13 if y<HOR and y<104 else 9
        pxd = px+(BAY[y%4][np.arange(W)%4]*sp*2)[:,None]*.8
        idx[y] = ((pxd[:,None]-allc[None])**2).sum(2).argmin(1)
    return idx,pal

def variants(pal):
    p = pal/15.; y = np.arange(H)[:,None]; out=[pal]
    L = p.mean(2,keepdims=True)
    # Abendrot
    sky = np.clip(1-y/120,0,1)[:,:,None]; q = p*np.array([1.25,.80,.78]); q += np.exp(-((y-88)/34.)**2)[:,:,None]*np.array([.42,.14,-.10])*(L+.25)*(y[:,:,None]<150); q[HOR:] += np.array([.10,.0,-.02])
    out.append(np.clip(np.round(q*15),0,15).astype(int))
    # eisige Morgendaemmerung
    q = p*np.array([.85,1.0,1.05])+np.array([.10,.14,.16])*np.exp(-((y-104)/60.)**2)[:,:,None]; q = q*.9+np.array([.03,.05,.06])
    out.append(np.clip(np.round(q*15),0,15).astype(int))
    return out

def preview(idx,pal,path,sc=2):
    a = np.concatenate([np.tile(BG0.astype(int),(H,1,1)),pal*17],1).astype(np.uint8)
    im = Image.fromarray(a[np.arange(H)[:,None],idx]); im.resize((W*sc,H*sc),0).save(path); return im

if __name__=='__main__':
    img = paint(); idx,pal = quant(img); vs = variants(pal)
    np.savez_compressed('build/stage.npz',idx=idx,pals=np.array(vs)); print('Farben gesamt:', [len(np.unique(v.reshape(-1,3),axis=0)) for v in vs])
    for i,v in enumerate(vs): preview(idx,v,f'build/stage{i}.png')
