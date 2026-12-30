"""Rendert die Kaempfer (Klaus / Krampus) als vorgerenderte 3D-SDF-Figuren.
Skelett + Zwei-Knochen-IK -> Raymarching -> Reduktion auf Amiga-Farben.
Ergebnis je Bild: Index-Array  0=leer, 1..7=Playfield-1-Farben, 8..10=Sprite-Farben 1..3
"""
import numpy as np, sys, os
from multiprocessing import Pool

W, H, OX, OY = 176, 124, 88, 8       # Leinwand, Ursprung (Fusspunkt) von links/unten
SS = 3

# gemeinsame Playfield-Farben 1..7, dann Sprite-Farben
PF = [(0,0,0),(1,1,2),(6,3,2),(12,7,4),(15,11,8),(7,8,11),(15,15,15),(15,10,1)]
SPR = {'klaus':[(6,0,1),(11,1,1),(15,4,3)], 'krampus':[(3,2,4),(5,3,6),(8,6,9)]}

def V(*a): return np.array(a, dtype=float)
def norm(v): return v/ (np.linalg.norm(v)+1e-9)

def ik(a, t, l1, l2, pole):
    d = t-a; D = np.linalg.norm(d); D2 = min(max(D, abs(l1-l2)+.5), l1+l2-.05)
    u = d/(D+1e-9); t = a+u*D2
    x = (l1*l1-l2*l2+D2*D2)/(2*D2); h = np.sqrt(max(l1*l1-x*x, 0))
    p = pole-u*np.dot(pole, u)
    return a+u*x+norm(p)*h, t

def build(ch, p):
    """liefert Liste von Primitiven: (gruppe, material, a, b, ra, rb)"""
    K = ch == 'klaus'
    P = []
    def cap(g, m, a, b, ra, rb=None): P.append((g, m, np.array(a,float), np.array(b,float), ra, ra if rb is None else rb))
    pel = V(p['pel'][0], p['pel'][1], 0)
    lean = np.radians(p.get('lean', 6) + (0 if K else 7*p.get('hunch',1)))
    ty = np.radians(p.get('ty', 42)); py = np.radians(p.get('py', 30))
    def rot(v):
        c, s = np.cos(lean), np.sin(lean)
        return V(v[0]*c+v[1]*s, -v[0]*s+v[1]*c, v[2])
    up = rot(V(0,1,0)); f = rot(V(np.cos(ty),0,np.sin(ty))); r = rot(V(-np.sin(ty),0,np.cos(ty)))
    pr = V(-np.sin(py),0,np.cos(py)); 
    if abs(np.degrees(lean))>50: pr = rot(pr)
    pf = V(np.cos(py),0,np.sin(py))
    sw = 11.5 if K else 12.5
    chest = pel+up*19; belly = pel+up*9
    sR = chest+r*sw+up*4; sL = chest-r*sw+up*4
    hR = pel+pr*6.0; hL = pel-pr*6.0
    dn = -up
    def arm(s, h, pole, side):
        h = V(*h) if len(h)==3 else V(h[0], h[1], side*6)
        e, w = ik(s, h, 14.5, 14.5, pole); return e, w
    eR, wR = arm(sR, p['hR'], V(*p.get('eR', (-.6,-1,.5))), 1)
    eL, wL = arm(sL, p['hL'], V(*p.get('eL', (-.2,-1,-.4))), -1)
    def leg(hp, ft, pole, side):
        ft = V(*ft) if len(ft)==3 else V(ft[0], ft[1], side*6)
        return ik(hp, ft+V(0,4,0), 20.5, 21, pole)
    kR, aR = leg(hR, p['fR'], V(*p.get('kR', (1,.3,.35))), 1)
    kL, aL = leg(hL, p['fL'], V(*p.get('kL', (1,.3,-.1))), -1)
    tR = np.radians(p.get('tR', 0)); tL = np.radians(p.get('tL', 0))
    hy = np.radians(p.get('hy', 22)); hl = lean*.35+np.radians(p.get('ht', 0))
    if abs(np.degrees(lean))>50: hl = lean+np.radians(p.get('ht',0))
    def hrot(v):
        v = V(v[0]*np.cos(hy)-v[2]*np.sin(hy), v[1], v[0]*np.sin(hy)+v[2]*np.cos(hy))
        c, s = np.cos(hl), np.sin(hl); return V(v[0]*c+v[1]*s, -v[0]*s+v[1]*c, v[2])
    hc = chest+up*(16 if K else 14)+f*(2 if K else 5)
    hd = lambda x,y,z: hc+hrot(V(x,y,z))
    if K:
        # Rumpf: rote Jacke mit weissem Pelz, Guertel
        cap('t','C', chest+r*5+up*1, chest-r*5+up*1, 9.2); cap('t','C', chest, belly, 10, 9.4); cap('t','C', belly, pel, 9.4, 8.6)
        cap('t','C', sR-r*1.5, sR, 5.2); cap('t','C', sL+r*1.5, sL, 5.2)
        for k in (-1,1): cap('fur','W', pel-up*2+r*6*k+f*2, pel-up*2.5+f*6.5, 3.0)
        cap('fur','W', pel-up*2.5+r*6-f*3, pel-up*2.5-r*6-f*3, 3.6)
        cap('fur','W', chest+up*7+f*6, belly+up*0+f*9.0, 2.2, 1.8)
        for k in (-1,1): cap('belt','K', pel+up*4+r*6*k, pel+up*4+f*2.6, 8.3)
        cap('buck','G', pel+up*4+f*10.2-r*1.0, pel+up*4+f*10.2+r*1.0, 2.3)
        # Hals, Kopf
        cap('h','S', chest+up*7, hc, 4.6); cap('h','S', hd(0,1,0), hd(1.2,-1.5,0), 6.6, 6.0)
        cap('h','S', hd(6.3,.8,0), hd(7.6,-.4,0), 1.7)
        cap('beard','W', hd(2.5,-4.2,0), hd(4.5,-9.5,0), 5.8, 2.6); cap('beard','W', hd(5.6,-2.2,-2.6), hd(5.6,-2.2,2.6), 1.7)
        cap('beard','W', hd(-.5,-1,5.0), hd(2.5,-4.5,3.8), 2.2)
        for k in (-1,1): cap('eye','K', hd(5.4,2.2,2.5*k), hd(5.9,2.1,2.3*k), 1.15)
        for k in (-1,1): cap('brow','W', hd(5.2,4.0,3.6*k), hd(6.5,3.6,1.4*k), 1.0)
        cap('hat','C', hd(-.6,6.5,0), hd(-3.5,11,0), 6.4, 4.0)
        sx, sy = p.get('hat', (-10,5)); tip = hd(-3.5,11,0)+V(sx*.55, sy*.55+1, 2); tip2 = hd(-3.5,11,0)+V(sx, sy-2, 3)
        cap('hat','C', hd(-3.5,11,0), tip, 4.0, 2.8); cap('hat','C', tip, tip2, 2.8, 2.0); cap('pom','W', tip2, tip2, 3.1)
        cap('band','W', hd(4.2,5.6,-3.5), hd(4.2,5.6,3.5), 2.4); cap('band','W', hd(-4.2,5.0,-3.5), hd(-4.2,5.0,3.5), 2.4)
        cap('band','W', hd(-4,5.2,4.6), hd(4,5.7,4.6), 2.4)
        # Arme: nackt und muskuloes, weisse Bandagen
        for s,e,w,n in ((sR,eR,wR,'aR'),(sL,eL,wL,'aL')):
            d = norm(e-s); q = norm(w-e)
            cap(n,'S', s, e, 4.9, 3.7); cap(n,'S', s+d*5+up*1, s+d*8+up*1, 4.7); cap(n,'S', e, e+q*6, 3.9, 4.1); cap(n,'S', e+q*5, w, 4.0, 2.9)
            cap(n+'f','W', s-d*.5, s+d*1.5, 5.5)
            cap(n+'w','W', w-q*3.5, w, 3.5); cap(n+'h','S', w+q*2.2, w+q*4.2, 4.0, 3.8)
        for hp,k,a,t,n in ((hR,kR,aR,tR,'lR'),(hL,kL,aL,tL,'lL')):
            cap(n,'C', hp, k, 8.0, 5.6); cap(n,'C', k, k+(a-k)*.45, 5.6, 5.4)
            cap(n+'f','W', k+(a-k)*.45, k+(a-k)*.52, 5.6)
            toe = V(np.cos(t)*.93, np.sin(t), .35)
            cap(n+'b','K', k+(a-k)*.58, a, 4.8, 4.2); cap(n+'b','K', a-V(0,.6,0), a+toe*7.5-V(0,.9,0), 4.0, 3.2)
    else:
        # Krampus: Fell (Sprite), rote Haut, Hoerner, Hufe, Schwanz, Ketten
        cap('t','C', chest+r*6+up*2, chest-r*6+up*2, 8.8); cap('t','C', chest-f*2, belly, 9.4, 7.2); cap('t','C', belly, pel, 7.2, 8.0)
        for k in (-1,1): cap('pec','S', chest+f*5.2+r*3.6*k+up*1, chest+f*5.0+r*4.6*k, 4.9)
        for i,q in enumerate((6,2)): cap('pec','S', belly+f*3.4+up*q-r*1.6, belly+f*3.4+up*q+r*1.6, 4.7)
        cap('t','C', sR-r*2+up*1, sR, 6.6); cap('t','C', sL+r*2+up*1, sL, 6.6)
        cap('belt','G', pel+up*3+r*5.5, pel+up*2+f*2.5, 7.0); cap('belt','G', pel+up*3-r*5.5, pel+up*2+f*2.5, 7.0)
        cap('loin','R', pel+f*6.5, pel+f*8-V(0,11,0), 3.6, 2.4)
        cap('mane','C', chest+up*7-f*3, hc-f*2, 6.4, 6.4)
        cap('h','S', hd(0,1,0), hd(1.5,-1.5,0), 6.2, 5.4); cap('h','S', hd(4.5,-1,0), hd(8,-2.6,0), 3.6, 2.6)
        cap('h','S', hd(3.4,-4.6,0), hd(6.4,-6.0,0), 3.0, 2.0)
        cap('goat','C', hd(3.5,-7,0), hd(4.5,-13,0), 2.8, .9)
        cap('tong','R', hd(7.4,-5.0,.8), hd(9.8,-9.5,1.2), 1.5, 1.2)
        for k in (-1,1): cap('teeth','W', hd(8.2,-4.0,1.4*k), hd(8.0,-5.2,1.4*k), .9)
        for k in (-1,1): cap('eye','G', hd(4.8,2.0,2.8*k), hd(6.0,1.5,2.4*k), 1.5)
        for k in (-1,1): cap('brow','K', hd(4.0,4.4,4.2*k), hd(7.0,3.0,1.4*k), 1.1)
        for k in (-1,1):
            pts = [hd(0,6,3.6*k), hd(-1.5,11,5.8*k), hd(-5,15.5,7*k), hd(-10,17.5,7.2*k), hd(-14.5,16.5,6.4*k)]
            rs = [3.3,3.0,2.5,1.8,.7]
            for i in range(4): cap('horn%d'%k,'H', pts[i], pts[i+1], rs[i], rs[i+1])
            cap('ear','S', hd(-1,2,5.5*k), hd(-6,4.5,9*k), 2.0, .7)
        for s,e,w,n in ((sR,eR,wR,'aR'),(sL,eL,wL,'aL')):
            q = norm(w-e)
            cap(n,'C', s, e, 5.6, 4.4); cap(n+'s','S', e, e+q*6, 3.9, 4.3); cap(n+'s','S', e+q*5, w, 4.2, 3.2)
            cap(n+'w','M', w-q*3.2, w-q*.6, 4.2); cap(n+'s','S', w+q*2.2, w+q*4.6, 4.3, 4.0)
            side = norm(np.cross(q, V(0,0,1))+V(0,1e-3,0))
            for j in (-1,0,1): cap(n+'c','W', w+q*7+side*j*2.4, w+q*11+side*j*3.0, 1.2, .5)
        for hp,k,a,t,n in ((hR,kR,aR,tR,'lR'),(hL,kL,aL,tL,'lL')):
            hock = k+(a-k)*.62-V(3.2,0,0)
            cap(n,'C', hp, k, 8.2, 5.4); cap(n,'C', k, hock, 5.4, 3.9); cap(n,'C', hock, a, 3.9, 4.6)
            toe = V(np.cos(t)*.95, np.sin(t), .3)
            cap(n+'b','K', a-V(0,.4,0), a+toe*5.0-V(0,.7,0), 4.3, 3.5)
        tx, tyy = p.get('tail', (-22, 8)); b0 = pel-pf*6-V(0,1,0)
        q1 = b0+V(-8,-6,-3); q2 = b0+V(tx*.75,-4+tyy*.2,-4); q3 = b0+V(tx,tyy,-4); q4 = q3+V(3,5,0)
        for a,b,ra,rb in ((b0,q1,2.6,2.2),(q1,q2,2.2,1.7),(q2,q3,1.7,1.3)): cap('tail','R', a,b,ra,rb)
        cap('tail2','C', q3, q4, 2.8, 1.0)
    return P

SM = {'t':3.0,'h':1.6,'aR':1.8,'aL':1.8,'aRs':1.5,'aLs':1.5,'lR':2.0,'lL':2.0,'beard':1.5,'hat':1.5,'fur':1.2,'pec':.8,'tail':1.}
MATS = 'SCWKGHRM'

def field(P, groups, pts):
    best = np.full(len(pts), 1e9); mat = np.zeros(len(pts), int); gi = np.zeros(len(pts), int)
    for g,(name, idx) in enumerate(groups):
        d = None
        for i in idx:
            _,m,a,b,ra,rb = P[i]; ba = b-a; L = ba@ba
            pa = pts-a
            h = np.clip((pa@ba)/L, 0, 1) if L > 1e-6 else np.zeros(len(pts))
            q = pa-h[:,None]*ba
            di = np.sqrt(np.einsum('ij,ij->i', q, q))-(ra+(rb-ra)*h)
            k = SM.get(name, 0)
            if d is None: d = di
            elif k: e = np.maximum(k-np.abs(d-di), 0)/k; d = np.minimum(d, di)-e*e*k*.25
            else: d = np.minimum(d, di)
        m = MATS.index(P[idx[0]][1]); sel = d < best
        best = np.where(sel, d, best); mat[sel] = m; gi[sel] = g
    return best, mat, gi

def render(ch, pose):
    P = build(ch, pose); names = []
    for q in P:
        if q[0] not in names: names.append(q[0])
    groups = [(n, [i for i,q in enumerate(P) if q[0]==n]) for n in names]
    w, h = W*SS, H*SS
    X, Y = np.meshgrid((np.arange(w)+.5)/SS-OX, H-OY-(np.arange(h)+.5)/SS)
    X = X.ravel(); Y = Y.ravel()
    near = np.zeros(len(X), bool)
    for _,_,a,b,ra,rb in P:
        R = max(ra,rb)+1.5; ba = (b-a)[:2]; L = ba@ba; dx = X-a[0]; dy = Y-a[1]
        t = np.clip((dx*ba[0]+dy*ba[1])/L,0,1) if L>1e-6 else 0
        near |= (dx-t*ba[0])**2+(dy-t*ba[1])**2 < R*R
    idx = np.nonzero(near)[0]; pts = np.stack([X[idx], Y[idx], np.full(len(idx), 45.)], 1)
    act = np.arange(len(idx)); hit = np.zeros(len(idx), bool); mat = np.zeros(len(idx), int); gid = np.zeros(len(idx), int)
    for it in range(45):
        d,m,g = field(P, groups, pts[act]); hh = d < .06
        a = act[hh]; hit[a] = True; mat[a] = m[hh]; gid[a] = g[hh]
        pts[act[~hh],2] -= np.maximum(d[~hh]*.92,.05); act = act[~hh]; act = act[pts[act,2] > -50]
        if not len(act): break
    hi = np.nonzero(hit)[0]; hp = pts[hi]; e = .35
    N = np.stack([field(P,groups,hp+o)[0]-field(P,groups,hp-o)[0] for o in np.eye(3)*e],1); N /= np.linalg.norm(N,axis=1)[:,None]+1e-9
    # Fell-/Stoffstruktur ueber gestoerte Normale
    mm = mat[hi]; amp = np.where(mm==1, .30 if ch=='krampus' else .16, np.where(mm==2,.18,.0))
    nz = np.sin(hp[:,0]*1.1+hp[:,1]*.7)*np.sin(hp[:,1]*1.6-hp[:,0]*.5+hp[:,2]*.6)
    N[:,1] += amp*nz; N[:,0] += amp*.5*nz; N /= np.linalg.norm(N,axis=1)[:,None]
    Ld = norm(V(.45,.75,.62)); Lr = norm(V(-.9,.25,-.05))
    dif = np.clip(N@Ld,0,1); rim = np.clip(N@Lr,0,1)**2*.35
    ao = np.clip(field(P,groups,hp+N*3.5)[0]/3.5, .15, 1)
    lum = (.16+.84*dif)*(.45+.55*ao)+rim
    full = lambda v,fill: (lambda A: (A.__setitem__(idx[hi], v), A.reshape(h,w))[1])(np.full(w*h, fill, float))
    Lm = full(lum,0); M = full(mm,-1); G = full(gid[hi],-1); Z = full(hp[:,2],-99)
    blk = lambda A: A.reshape(H,SS,W,SS).transpose(0,2,1,3).reshape(H,W,SS*SS)
    Lm,M,G,Z = map(blk,(Lm,M,G,Z)); cov = (M>=0).sum(2)
    out = np.zeros((H,W),int); solid = cov >= 5
    cnt = np.stack([(M==k).sum(2)*(1.35 if k in (3,4) else 1) for k in range(8)],2); dom = cnt.argmax(2)
    w8 = (M==dom[:,:,None]); L = (Lm*w8).sum(2)/np.maximum(w8.sum(2),1)
    z = np.where(M>=0,Z,0).sum(2)/np.maximum(cov,1); z[~solid] = -99
    gd = np.array([[np.bincount((G[y,x][G[y,x]>=0]).astype(int)).argmax() if solid[y,x] else -1 for x in range(W)] for y in range(H)])
    bay = (np.array([[0,2],[3,1]])[np.arange(H)[:,None]%2, np.arange(W)[None]%2]-1.5)*.035
    T = L+bay
    def ramp(cols, th): 
        r = np.full((H,W), cols[0]); 
        for c,t in zip(cols[1:],th): r[T>t] = c
        return r
    ramps = {0:ramp((2,3,4),(.36,.70)), 1:ramp((1,8,9,10) if ch=='klaus' else (1,8,9,10),(.10,.38,.70)), 2:ramp((5,6),(.45,)),
             3:ramp((1,5),(.80,)), 4:ramp((2,7,6),(.30,.92)), 5:ramp((2,3,4),(.34,.72)), 6:ramp((2,3),(.72,)), 7:ramp((1,5,6),(.28,.80))}
    if ch=='krampus': ramps[0] = ramp((2,3,4),(.42,.84))
    for k,rm in ramps.items(): s = solid&(dom==k); out[s] = rm[s]
    # Innenkontur bei Tiefenspruengen zwischen Koerperteilen, Aussenkontur
    big = np.zeros((H,W),bool)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)):
        zz = np.roll(z,(dy,dx),(0,1)); gg = np.roll(gd,(dy,dx),(0,1)); ss = np.roll(solid,(dy,dx),(0,1))
        big |= solid&ss&(gg!=gd)&(zz-z>4.2)
    out[big] = 1
    edge = np.zeros((H,W),bool)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): edge |= ~np.roll(solid,(dy,dx),(0,1))
    dark = solid&edge&(L<.42); out[dark] = 1
    o2 = np.zeros((H,W),bool)
    for dy,dx in ((0,1),(-1,0),(0,-1),(1,0)): o2 |= np.roll(solid,(dy,dx),(0,1))
    out[o2&~solid] = 1
    return out

# ---------------------------------------------------------------- Posen
# hR/fR = nahe (hintere) Hand/Fuss, hL/fL = ferne (vordere)
G0 = dict(pel=(-2,43), lean=7, hR=(13,57,12), hL=(24,64,-4), fR=(-17,0,8), fL=(14,0,-6))
def P_(**k): d = dict(G0); d.update(k); return d
POSES = [
 ('idle0', P_()),
 ('idle1', P_(pel=(-2,42), hR=(13,55,12), hL=(24,62,-4), hat=(-11,4), tail=(-23,10))),
 ('idle2', P_(pel=(-1.5,41), lean=9, hR=(14,53,12), hL=(24.5,60,-4), hat=(-11,2), tail=(-23,13))),
 ('walk0', P_(pel=(0,43), fR=(-18,1,8), fL=(17,0,-6), tR=-20)),
 ('walk1', P_(pel=(0,44), fR=(-9,5,8), fL=(10,0,-6), hR=(14,58,12), hL=(23,63,-4), tR=-25, hat=(-11,4))),
 ('walk2', P_(pel=(0,45), fR=(3,5,8), fL=(1,0,-6), hR=(15,59,12), hL=(22,62,-4), hat=(-12,3), tail=(-20,12))),
 ('walk3', P_(pel=(0,43), fR=(15,1,8), fL=(-13,0,-6), hR=(16,58,12), hL=(21,62,-4), tR=15)),
 ('walk4', P_(pel=(0,44), fR=(8,0,8), fL=(-8,5,-6), hR=(15,58,12), hL=(22,63,-4), tL=-25, hat=(-11,4))),
 ('walk5', P_(pel=(0,45), fR=(-4,0,8), fL=(4,5,-6), hR=(14,58,12), hL=(23,63,-4), hat=(-12,3), tail=(-20,12))),
 ('crouch', P_(pel=(-5,23), lean=20, hR=(10,38,12), hL=(20,45,-4), fR=(-15,0,8), fL=(11,0,-6), hat=(-10,7), tail=(-22,2))),
 ('rise', P_(pel=(0,46), lean=4, hR=(12,72,12), hL=(20,80,-4), fR=(-10,6,8), fL=(5,12,-6), tR=-40, tL=-35, hat=(-7,-4), tail=(-12,-10))),
 ('tuck', P_(pel=(0,40), lean=22, hR=(12,46,13), hL=(18,48,-6), fR=(-4,14,8), fL=(9,17,-6), tR=-25, tL=-15, kR=(1,.8,.3), kL=(1,.8,-.1), hat=(-9,8), tail=(-16,14))),
 ('punch0', P_(pel=(-3,42), lean=2, ty=62, hR=(-6,58,17), hL=(23,62,-6), eR=(-1,-.4,.4))),
 ('punch1', P_(pel=(5,41), lean=14, ty=-28, hR=(47,65,2), hL=(8,54,-12), eR=(0,-1,.6), eL=(-1,-.7,-.3), fR=(-17,0,8), fL=(18,0,-6), hy=8, tR=-15, hat=(-14,3))),
 ('kick0', P_(pel=(-1,45), lean=-10, ty=35, hR=(6,58,14), hL=(18,64,-6), fR=(10,28,10), fL=(0,0,-6), kR=(1,1,.3), tR=-50)),
 ('kick1', P_(pel=(2,46), lean=-32, ty=62, py=60, hR=(-18,50,14), hL=(2,60,-8), fR=(45,64,8), fL=(-2,0,-5), kR=(0,1,.3), tR=62, hat=(-13,-4), tail=(-18,-6))),
 ('upper0', P_(pel=(-2,27), lean=26, ty=55, hR=(2,22,16), hL=(20,46,-6), eR=(-1,-.2,.4), fR=(-15,0,8), fL=(13,0,-6))),
 ('upper1', P_(pel=(4,48), lean=-6, ty=-20, hR=(20,99,6), hL=(6,48,-12), eR=(.8,-1,.5), eL=(-1,-.5,-.3), fR=(-9,2,8), fL=(13,8,-6), tR=-45, hat=(-8,-12), ht=-16, tail=(-14,-10))),
 ('cpunch', P_(pel=(0,23), lean=24, ty=-22, hR=(45,41,2), hL=(8,34,-12), eR=(0,-1,.6), eL=(-1,-.7,-.3), fR=(-15,0,8), fL=(14,0,-6), hy=8)),
 ('sweep0', P_(pel=(-7,22), lean=16, ty=52, hR=(-4,30,16), hL=(16,40,-6), fR=(4,3,14), fL=(-6,0,-6))),
 ('sweep1', P_(pel=(-9,20), lean=-18, ty=58, py=62, hR=(-32,6,14), hL=(8,36,-8), fR=(32,1,10), fL=(-12,0,-6), kR=(0,1,.3), tR=40, hat=(-13,2))),
 ('jkick', P_(pel=(-2,42), lean=16, ty=30, hR=(4,56,14), hL=(16,64,-6), fR=(34,16,8), fL=(-3,20,-6), kR=(0,1,.3), kL=(1,.6,-.1), tR=-22, tL=-60, hat=(-12,8), tail=(-20,16))),
 ('throw0', P_(pel=(-6,38), lean=2, ty=75, hR=(-20,48,16), hL=(-14,56,12), eR=(-1,-.4,.4), eL=(0,-1,0), fR=(-19,0,8), fL=(13,0,-6))),
 ('throw1', P_(pel=(5,36), lean=20, ty=10, hR=(39,60,5), hL=(38,53,-4), eR=(0,-1,.6), eL=(0,-1,-.6), fR=(-20,0,8), fL=(19,0,-6), hy=8, tR=-15, hat=(-15,4), tail=(-26,4))),
 ('spin0', P_(pel=(0,46), lean=0, ty=90, py=80, hR=(-20,60,8), hL=(20,60,8), fR=(40,50,6), fL=(-1,6,-3), kR=(0,1,.3), tR=20, hy=60, hat=(-14,0), tail=(-24,6), hunch=0)),
 ('spin1', P_(pel=(0,46), lean=0, ty=0, py=0, hR=(4,58,20), hL=(-4,58,-20), fR=(10,46,34), fL=(0,6,-3), kR=(0,1,1), hy=0, hat=(-13,3), tail=(-6,4), hunch=0)),
 ('spin2', P_(pel=(0,46), lean=0, ty=-90, py=-80, hR=(20,60,-8), hL=(-20,60,-8), fR=(-40,50,-6), fL=(1,6,3), kR=(0,1,-.3), tR=20, hy=-110, hat=(12,0), tail=(20,6), hunch=0)),
 ('spin3', P_(pel=(0,46), lean=0, ty=150, py=150, hR=(-14,60,-16), hL=(12,60,18), fR=(-20,48,-26), fL=(0,6,3), kR=(0,1,-1), hy=150, hat=(12,2), tail=(10,4), hunch=0)),
 ('hit0', P_(pel=(-6,42), lean=-16, ty=58, hR=(-12,46,16), hL=(12,54,-4), ht=-22, fR=(-18,0,8), fL=(12,0,-6), hat=(-6,10), tail=(-14,14))),
 ('hit1', P_(pel=(-6,40), lean=34, ty=40, hR=(12,34,12), hL=(16,38,-4), ht=22, fR=(-19,0,8), fL=(10,0,-6), hat=(4,8), tail=(-24,16))),
 ('block', P_(pel=(-5,41), lean=-3, ty=30, hR=(15,69,8), hL=(17,76,-2), eR=(.2,-1,.4), eL=(.3,-1,-.2), fR=(-19,0,8), fL=(11,0,-6), ht=8)),
 ('cblock', P_(pel=(-7,23), lean=12, ty=30, hR=(12,47,8), hL=(14,55,-2), eR=(.2,-1,.4), eL=(.3,-1,-.2), fR=(-16,0,8), fL=(9,0,-6), ht=8, tail=(-22,2))),
 ('fall0', P_(pel=(-4,42), lean=-48, ty=55, hR=(-14,76,14), hL=(2,78,-8), fR=(18,22,8), fL=(24,32,-6), tR=40, tL=50, ht=-18, hat=(-4,12), tail=(-6,-14), hunch=0)),
 ('fall1', P_(pel=(0,30), lean=-88, ty=62, hR=(-14,52,14), hL=(-30,50,-6), fR=(32,30,8), fL=(34,44,-6), tR=80, tL=85, hat=(4,12), tail=(4,-14), hunch=0)),
 ('lie', P_(pel=(2,10), lean=-90, ty=72, hR=(-14,5,24), hL=(-38,5,-8), fR=(42,1,10), fL=(36,2,-8), kR=(0,1,.2), kL=(0,1,-.1), tR=75, tL=70, hat=(-10,-6), tail=(-2,-2), hunch=0)),
 ('getup', P_(pel=(-6,20), lean=42, ty=40, hR=(16,5,12), hL=(20,24,-6), fR=(-20,0,8), fL=(9,0,-6), ht=-8, hat=(-6,8), tail=(-22,4))),
 ('win0', P_(pel=(0,45), lean=0, ty=62, hR=(-13,47,14), hL=(16,47,2), fR=(-9,0,8), fL=(9,0,-6), hy=50, eR=(-1,.1,0), eL=(1,.1,0))),
 ('win1', P_(pel=(0,45), lean=-4, ty=62, hR=(-15,97,10), hL=(16,47,2), eR=(-1,-.2,.3), eL=(1,.1,0), fR=(-9,0,8), fL=(9,0,-6), hy=50, ht=-8)),
]
NAMES = [n for n,_ in POSES]

def job(a): ch,i = a; return ch,i,render(ch, POSES[i][1])
def pal(ch): return [tuple(v*17 for v in c) for c in PF+SPR[ch]]
def sheet(res, ch, path, scale=2):
    from PIL import Image, ImageDraw
    n = len(POSES); C = 7; R = -(-n//C); im = Image.new('RGB',(C*120, R*116),(40,60,100)); pl = np.array(pal(ch),np.uint8)
    dr = ImageDraw.Draw(im)
    for i in range(n):
        a = res[(ch,i)][:, OX-56:OX+64]; rgb = pl[a]; t = Image.fromarray(rgb); mk = Image.fromarray(((a>0)*255).astype(np.uint8))
        im.paste(t.crop((0,8,120,124)), ((i%C)*120,(i//C)*116), mk.crop((0,8,120,124))); dr.text(((i%C)*120+2,(i//C)*116+2),POSES[i][0],fill=(255,255,0))
    im.resize((im.width*scale, im.height*scale), 0).save(path)

if __name__=='__main__':
    only = sys.argv[1:]; jobs = [(c,i) for c in ('klaus','krampus') for i in range(len(POSES)) if not only or NAMES[i] in only]
    os.makedirs('build',exist_ok=True)
    with Pool(max(2, os.cpu_count()//2)) as p: res = {(c,i):o for c,i,o in p.imap_unordered(job, jobs)}
    if not only: np.savez_compressed('build/fighters.npz', **{f'{c}_{i}':o.astype(np.uint8) for (c,i),o in res.items()})
    for c in ('klaus','krampus'):
        r = {(c,i):res.get((c,i), np.zeros((H,W),int)) for i in range(len(POSES))}; sheet(r, c, f'build/sheet_{c}.png')
