"""1) every straight outline segment and centreline stroke is a multiple of 45 deg
2) rotation / mirror similarity: all pairs x 8 rotations (45 deg steps) x mirror, best-aligned."""
import sys,re,math,itertools,importlib
import numpy as np
from PIL import Image,ImageDraw
mod=importlib.import_module(sys.argv[1] if len(sys.argv)>1 else 'glyphs')
G,outline=mod.G,mod.outline
def polys(d):
    out=[];cur=None;L=[]
    for c,a in re.findall(r'([MLQCZ])([^MLQCZ]*)',d):
        n=[float(v) for v in re.findall(r'-?[\d.]+',a)];p=list(zip(n[::2],n[1::2]))
        if c=='M':P=[p[0]];cur=p[0]
        elif c=='Z':out.append(P)
        else:
            if c=='L':L.append((cur,p[0]))
            s=[cur,*p]
            for i in range(1,13 if c!='L' else 2):P.append(mod.ev(s,i/12) if c!='L' else p[0])
            cur=p[-1]
    return out,L
off=lambda a,b:(lambda t:min(t%45,45-t%45))(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))
bad=[];tot=ctot=0;PG={}
for g in G:
    d=outline(g)[0];PG[g],L=polys(d)
    for a,b in L:
        if math.dist(a,b)<3:continue            # slivers left between fillets
        tot+=1
        if off(a,b)>.1:bad.append((g,'outline',[round(v,1) for v in(*a,*b)],round(off(a,b),2)))
    for n,p,_ in G[g]:
        cur=None
        for c,a in re.findall(r'([MLCZ])([^MLCZ]*)',p):
            v=[float(x) for x in a.split()]
            if c=='M':st=cur=v
            elif c=='C':cur=v[4:]
            else:
                v=st if c=='Z' else v
                if math.dist(cur,v)>.05:
                    ctot+=1
                    if off(cur,v)>.1:bad.append((g,n,[round(x,1) for x in(*cur,*v)],round(off(cur,v),2)))
                cur=v
print(f'ANGLES: {len(G)} glyphs, {ctot} centreline segments, {tot} outline segments, off-45: {len(bad)}')
for b in bad:print('  ',b)
# strokes = parts (one continuous pen path each); loops = round enclosed outlines drawn:
# a closed path containing curves, or one curved path that turns >=180 deg and crosses itself. Companion arcs are open, so 0.
def cross(P):
    n=len(P);o=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    return any(o(P[i],P[i+1],P[j])*o(P[i],P[i+1],P[j+1])<0 and o(P[j],P[j+1],P[i])*o(P[j],P[j+1],P[i+1])<0 for i in range(n-1) for j in range(i+2,n-1))
def loops(p):
    k=0
    for sub in re.findall(r'M[^M]*',p):
        if 'C' not in sub:continue
        P=[];cur=None
        for c,a in re.findall(r'([MLC])([^MLCZ]*)',sub):
            v=[float(x) for x in a.split()];q_=list(zip(v[::2],v[1::2]))
            P+=[mod.ev([cur,*q_],i/12) for i in range(1,13)] if c=='C' else q_
            cur=q_[-1]
        k+='Z' in sub or cross(P)
    return k
def closed_by_others(g):
    "open round strokes turning >=180 deg whose two ends both land on other strokes (e.g. a dome sitting on a bar)"
    hit=[]
    def poly(p):
        P=[];cur=None
        for c,a in re.findall(r'([MLC])([^MLCZ]*)',p):
            v=[float(x) for x in a.split()];z=list(zip(v[::2],v[1::2]))
            P+=[mod.ev([cur,*z],i/12) for i in range(13)] if c=='C' else z;cur=z[-1]
        return P
    def near(e,P):
        for (x,y),(u,w) in zip(P,P[1:]+P[-1:]):
            L=(u-x)**2+(w-y)**2;t=max(0,min(1,((e[0]-x)*(u-x)+(e[1]-y)*(w-y))/L)) if L else 0
            if math.dist(e,(x+t*(u-x),y+t*(w-y)))<3:return True
    for i,(n,p,_) in enumerate(G[g]):
        if 'C' not in p or 'Z' in p or p.count('M')>1:continue
        P=poly(p);turn=0;H=[math.atan2(b[1]-a[1],b[0]-a[0]) for a,b in zip(P,P[1:]) if math.dist(a,b)>.01]
        for a,b in zip(H,H[1:]):turn+=(b-a+math.pi)%(2*math.pi)-math.pi
        O=[poly(o[1]) for j,o in enumerate(G[g]) if j!=i]
        if abs(math.degrees(turn))>165 and all(any(near(e,o) for o in O) for e in(P[0],P[-1])):hit.append(n)
    return hit
CB={g:closed_by_others(g) for g in G}
NS={g:len(G[g]) for g in G};NL={g:sum(loops(p) for _,p,_ in G[g])+len(CB[g]) for g in G}
print('STROKES: max',max(NS.values()),'| over 5:',[g for g in G if NS[g]>5] or 'none','|',' '.join(f'{g}{NS[g]}' for g in sorted(G)))
print('LOOPS: max',max(NL.values()),'| over 1:',[g for g in G if NL[g]>1] or 'none','|',' '.join(f'{g}{NL[g]}' for g in sorted(G)))
print('  closed by another stroke:',{g:v for g,v in CB.items() if v})
# connected parts, two independent ways: (1) outer contours of the final outline; (2) union-find over the clipped stroke centrelines
def ink_parts(d):
    P=[p for p in polys(d)[0]];A=[sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2 for p in P]
    s=max(A,key=abs);return sum(a*s>0 and abs(a)>1 for a in A)
def inside(pt,P):
    r=False
    for (x,y),(u,w) in zip(P,P[1:]+P[:1]):
        if (y>pt[1])!=(w>pt[1]) and pt[0]<(u-x)*(pt[1]-y)/(w-y)+x:r=not r
    return r
def samples(p,clip):
    "centreline points every ~1.5 units, only where the stroke is actually visible"
    out=[]
    for sub in re.findall(r'M[^M]*',p):
        cur=st=None
        for c,a in re.findall(r'([MLCZ])([^MLCZ]*)',sub):
            v=[float(x) for x in a.split()];z=list(zip(v[::2],v[1::2]))
            if c=='M':cur=st=z[0];continue
            seg=[cur,*(z or [st])];n=max(2,int(sum(map(math.dist,seg,seg[1:]))/1.5));out+=[mod.ev(seg,i/n) for i in range(n+1)];cur=seg[-1]
    if isinstance(clip,str):C=polys(clip)[0][0];out=[q for q in out if inside(q,C)]
    elif clip:out=[q for q in out if clip[0]<=q[0]<=clip[2] and clip[1]<=q[1]<=clip[3]]
    return np.array(out)
def line_parts(g):
    X=[samples(p,c) for _,p,c in G[g]];root=list(range(len(X)))
    def f(i):
        while root[i]!=i:i=root[i]
        return i
    for i,j in itertools.combinations(range(len(X)),2):      # a butt end touches when it is within half a stem (11)
        if np.sqrt(((X[i][:,None]-X[j][None])**2).sum(-1)).min()<=mod.H+.8:root[f(i)]=f(j)
    return len({f(i) for i in root})
IP={g:ink_parts(outline(g)[0]) for g in G};LP={g:line_parts(g) for g in G}
print('PARTS: max ink',max(IP.values()),'max centreline',max(LP.values()),'| over 2:',[g for g in G if max(IP[g],LP[g])>2] or 'none','| methods disagree:',[(g,IP[g],LP[g]) for g in G if IP[g]!=LP[g]] or 'none','| two-part glyphs:',' '.join(g for g in sorted(G) if IP[g]==2))
import space
SP={}
for g in G:
    d,b,_,_=outline(g);ps,L=polys(d);A=np.array([p for q in ps for p in q]);u,w=A@[.7071,.7071],A@[.7071,-.7071]
    SP[g]=((b[2]-b[0])/(b[3]-b[1]),min(np.ptp(u),np.ptp(w))/max(np.ptp(u),np.ptp(w)),(space.counters(ps) or [999])[0],(space.gaps(ps,L) or [999])[0])
UP=[g for g in G if g.isupper()];RAT=[g for g in UP if not .75<=SP[g][0]<=1.25];FUL=[g for g in UP if SP[g][1]<.6]
print('RATIO w/h A-Z (.75-1.25): outside:',RAT or 'none','|',' '.join(f'{g}{SP[g][0]:.2f}' for g in sorted(UP)))
print('FULLNESS A-Z, 45-deg extents short/long (>=.60, catches diagonal slivers): below:',FUL or 'none','|',' '.join(f'{g}{SP[g][1]:.2f}' for g in sorted(UP)))
TIG=[(g,)+SP[g][2:] for g in G if SP[g][2]<12 or SP[g][3]<13.9]
print('SPACING: enclosed counters >=12 wide, parallel gaps >=14 (stem 22): too tight:',TIG or 'none','| tightest counters',*(f'{g}{SP[g][2]}' for g in sorted(G,key=lambda g:SP[g][2])[:6]),'| tightest gaps',*(f'{g}{SP[g][3]}' for g in sorted(G,key=lambda g:SP[g][3])[:6]))
STB={g:space.end_stubs(G[g]) for g in G};STB={g:v for g,v in STB.items() if v}
print('END STUBS: last leg of a bent stroke under 33 (less than a stem width past the bend):',STB or 'none')
BAR={}
for g in 'VSv':                                  # underlined letters: body and base bar must share both edges
    i=[k for k,(n,_,_) in enumerate(G[g]) if 'bar' in n.lower()][-1];keep=G[g];x=[]
    for part in([p for k,p in enumerate(keep) if k!=i],[keep[i]]):
        G[g]=part;b=outline(g)[1];P_=[q for r_ in polys(outline(g)[0])[0] for q in r_];x.append((min(q[0] for q in P_),max(q[0] for q in P_)))
    G[g]=keep;BAR[g]=(round(x[1][0]-x[0][0],2),round(x[1][1]-x[0][1],2))
BB=[g for g,v in BAR.items() if max(map(abs,v))>.5]
print('BASE BARS (bar minus body, left/right edge, limit 0.5):',BAR,'| misaligned:',BB or 'none')
RD={g:max(space.counters(polys(outline(g)[0])[0])) for g in 'MNO'};RB=[g for g in RD if RD[g]<54]
print('RING OPENINGS M N O (>=54):',RD,'| too small:',RB or 'none')
OV={g:space.noncircular(G[g]) for g in G};OV={g:v for g,v in OV.items() if v}
print('CIRCULARITY: every curve a true circular arc, rx=ry (tolerance 0.15%):',OV or 'all circular')
NG={g:space.near_gaps(G[g],19.5) for g in G};NG={g:v for g,v in NG.items() if v}
print('NEAR-GAPS: loose stroke stopping under 19.5 from another:',NG or 'none')
def box_(parts,g):
    keep=G[g];G[g]=parts;P_=[q for r_ in polys(outline(g)[0])[0] for q in r_];G[g]=keep
    return min(q[0] for q in P_),min(q[1] for q in P_),max(q[0] for q in P_),max(q[1] for q in P_)
kb,kf,ib,if_=box_(G['k'][:1],'k'),box_(G['k'],'k'),box_([p for p in G['i'] if 'tail' not in p[0].lower()],'i'),box_(G['i'],'i')
KO=(round(kb[1]-kf[1],1),round(kf[2]-kb[2],1));KA=round((kf[2]-kf[0])/(kf[3]-kf[1]),2)
KB=max(KO)>40 or not .75<=KA<=1.35
print('k OVERHANG past its top bar (up, right; limit 40):',KO,'| w/h (.75-1.35):',KA,'| FAIL' if KB else '| ok')
sb=box_([p for p in G['S'] if 'bar' not in p[0].lower()],'S');sl=box_([p for p in G['S'] if 'bar' in p[0].lower()],'S')
SG=round(sl[1]-sb[3],1);SB=not 14<=SG<=22.5
print('S BAR GAP (14-22.5, C bars are 22 apart):',SG,'| FAIL' if SB else '| ok')
su,sl_=box_(G['s'][:1],'s'),box_(G['s'][1:],'s')
import re as _re
_p=[[tuple(map(float,m)) for m in _re.findall(r'(-?[\d.]+) (-?[\d.]+)',d)] for _,d,_ in G['s']]
sg=(round(_p[1][0][1]-_p[0][0][1]-22,1),round(abs((_p[1][1][0]+_p[1][1][1])-(_p[0][1][0]+_p[0][1][1]))/2**.5-22,1))   # bar gap, diagonal gap
sd=(round(sl_[0]-su[0],2),round(sl_[1]-su[1],2));SS=max(map(abs,sd))>.5 or abs(sg[0]-sg[1])>.5 or not 14<=min(sg)<=max(sg)<=24
print('s STROKES: left / top edge offset (limit 0.5):',sd,'| gap along bars / diagonals (equal, 14-24):',sg,'| FAIL' if SS else '| ok')
mod.W=7;GD=5                                          # similarity uses thin centrelines too: stroke weight hides structure
KG={g:G[g] for g in G if g[0]=='G'}                # G is trimmed to its stroke width, so its skeleton is built at the thin width too
for g in KG:G[g]=[(n,p,k) for n,p,k in mod.gee(7,int(g[2:] or GD))]
TH={g:polys(outline(g,.01)[0])[0] for g in G};mod.W=22;G.update(KG)
N=128
def ras(P,rot,mir):
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    T=[[((-x if mir else x)*c-y*s,(-x if mir else x)*s+y*c) for x,y in p] for p in P]
    A=[x for p in T for x in p];x0,x1=min(a[0] for a in A),max(a[0] for a in A);y0,y1=min(a[1] for a in A),max(a[1] for a in A)
    k=88/max(x1-x0,y1-y0);im=np.zeros((N,N),bool)
    for p in T:                                  # even-odd; contours are simplified
        m=Image.new('1',(N,N));ImageDraw.Draw(m).polygon([((x-(x0+x1)/2)*k+N/2,(y-(y0+y1)/2)*k+N/2) for x,y in p],fill=1);im^=np.array(m)
    return im
def dil(m,r=4):
    F=np.zeros_like(m)
    for dx in range(-r,r+1):
        for dy in range(-r,r+1):
            if dx*dx+dy*dy<=r*r:F|=np.roll(m,(dy,dx),(0,1))
    return F
TF=[(r,m) for m in(0,1) for r in range(0,360,45)]
R={(g,)+t:ras(PG[g],*t) for g in G for t in TF}
RT={(g,)+t:ras(TH[g],*t) for g in G for t in TF}
base={g:RT[g,0,0] for g in G};fD={k:np.fft.rfft2(dil(v,5)) for k,v in RT.items()};fT={k:np.fft.rfft2(v) for k,v in RT.items()};fR={k:np.fft.rfft2(v) for k,v in R.items()}
win=[i%N for i in range(-14,15)]
def best(a,b,t):
    "tolerant F-score: share of each centreline within 5/88 of the other, best over shifts"
    k=(b,)+t;cc=lambda X,Y:np.fft.irfft2(np.conj(X)*Y,(N,N))[np.ix_(win,win)]
    p=cc(fT[a,0,0],fD[k])/base[a].sum();q=cc(fD[a,0,0],fT[k])/RT[k].sum()
    f=2*p*q/np.maximum(p+q,1e-9);iou=cc(fR[a,0,0],fR[k]);iou=iou/(R[a,0,0].sum()+R[k].sum()-iou)
    return f.max(),iou.max()
res=[];ups=[]
for a,b in itertools.combinations(G,2):
    S=[(*best(x,y,t),t) for x,y in((a,b),(b,a)) for t in TF];f=max(S);i=max(s[1] for s in S)
    res.append((f[0],i,a,b,f[2]))
res.sort(reverse=True)
LIM=(.85,.62)
print(f'PAIRS {len(res)} x {len(TF)} transforms, both orders; limits: tolerant match<{LIM[0]}, IoU<{LIM[1]}')
hits=[r for r in res if r[2]+r[3]!='EF' and r[0]>=LIM[0] or r[2]+r[3]!='EF' and r[1]>=LIM[1]]
print('COLLISIONS (E/F exempt by design):',[(a+b,round(float(f),2),round(float(i),2),t) for f,i,a,b,t in hits] or 'none')
print('top match:',*(f'{a}{b} {f:.3f}/{i:.3f}@{t[0]}{"m" if t[1] else ""}' for f,i,a,b,t in res[:24]))
print('top IoU  :',*(f'{a}{b} {i:.3f}' for f,i,a,b,t in sorted(res,key=lambda r:-r[1])[:14]))

_gd,_gb,_gn,_=outline('G');GX=_gn!=2 or max(abs(_gb[0]),abs(_gb[1]),abs(_gb[2]-160),abs(_gb[3]-160))>.1
print('G: one joined outline with one enclosed space, inside the 160 circle:',_gn,'contours, box',[round(v,2) for v in _gb],'| FAIL' if GX else '| ok')
# built fonts: every format, with every letter, digit and symbol and no accented letters
import os
from check_fonts import check_fonts
from digits import DIGITS
from symbols import SYMBOLS
FB=[];check_fonts('Ovelepare',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts'),[c for c in [*G,*DIGITS,*SYMBOLS] if len(c)==1],FB.append)
print(f'FONTS: 9 otf, 9 ttf, 9 woff2, variable ttf + woff2, css; each {len(G)} letters + {len(DIGITS)} digits + {len(SYMBOLS)} symbols:',*FB or ['ok'],sep='\n  ' if FB else ' ')
ok=not FB and not GX and not SS and not OV and not NG and not KB and not SB and not STB and not BB and not RB and not RAT and not FUL and not TIG and not bad and max(NS.values())<=5 and max(NL.values())<=1 and max(IP.values())<=2 and max(LP.values())<=2 and not hits
print('RESULT:','ALL RULES PASS' if ok else 'FAIL');sys.exit(not ok)
