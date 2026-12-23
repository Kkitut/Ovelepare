"""aspect ratio + whitespace metrics (used by check4.py)"""
import math,numpy as np
def inside(pt,PS):
    r=False
    for P in PS:
        for (x,y),(u,w) in zip(P,P[1:]+P[:1]):
            if (y>pt[1])!=(w>pt[1]) and pt[0]<(u-x)*(pt[1]-y)/(w-y)+x:r=not r
    return r
def dense(P,s=2):
    o=[]
    for a,b in zip(P,P[1:]+P[:1]):
        n=max(1,int(math.dist(a,b)/s));o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    return np.array(o)
def counters(PS):
    "widest circle (diameter) that fits in each enclosed counter"
    A=[sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2 for p in PS];s=max(A,key=abs);out=[]
    for p,a in zip(PS,A):
        if a*s>0:continue
        D=dense(p);x0,y0=D.min(0);x1,y1=D.max(0);best=0
        for x in np.arange(x0,x1,1.5):
            for y in np.arange(y0,y1,1.5):
                d=np.hypot(D[:,0]-x,D[:,1]-y).min()
                if d>best and inside((x,y),[p]):best=d
        out.append(round(2*float(best),1))
    return sorted(out)
def gaps(PS,L):
    "white distance between facing parallel straight edges"
    out=[]
    L=[(a,b) for a,b in L if math.dist(a,b)>6]
    for i,(a,b) in enumerate(L):
        n=math.dist(a,b);u=((b[0]-a[0])/n,(b[1]-a[1])/n)
        for c,d in L[i+1:]:
            m=math.dist(c,d);v=((d[0]-c[0])/m,(d[1]-c[1])/m)
            if u[0]*v[0]+u[1]*v[1]>-.999:continue
            pr=lambda p:(p[0]-a[0])*u[0]+(p[1]-a[1])*u[1]
            lo,hi=max(0,min(pr(c),pr(d))),min(n,max(pr(c),pr(d)))
            if hi-lo<8:continue
            h=(c[0]-a[0])*-u[1]+(c[1]-a[1])*u[0];t=(lo+hi)/2
            if all(not inside((a[0]+u[0]*t-u[1]*h*k,a[1]+u[1]*t+u[0]*h*k),PS) for k in(.1,.5,.9)):out.append(round(abs(h),1))
    return sorted(out)
def end_stubs(parts,limit=33,half=11):
    "bent straight-line strokes whose last leg is shorter than limit (= under one stem width showing past the bend)"
    import re
    out=[]
    for n,p,c in parts:
        if 'C' in p or 'Z' in p:continue
        P=[tuple(map(float,a.split())) for a in re.findall(r'[ML]([^ML]*)',p)]
        if len(P)<3:continue
        for a,b in((P[0],P[1]),(P[-1],P[-2])):
            if isinstance(c,tuple):
                pts=[(a[0]+(b[0]-a[0])*i/400,a[1]+(b[1]-a[1])*i/400) for i in range(401)]
                v=[q for q in pts if c[0]<=q[0]<=c[2] and c[1]<=q[1]<=c[3]]
                L=math.dist(v[0],v[-1]) if v else 0
            else:L=math.dist(a,b)
            if L<limit:out.append((n,round(L,1)))
    return out
def noncircular(parts,tol=.0015):
    "cubic segments that are not true circular arcs (normals at both ends must meet at one centre with equal radii, mid point too)"
    import re
    bad=[]
    for n,p,_ in parts:
        cur=None
        for c,a in re.findall(r'([MLC])([^MLCZ]*)',p):
            v=[float(x) for x in a.split()];z=list(zip(v[::2],v[1::2]))
            if c=='C':
                P0,P1,P2,P3=cur,*z;t0=(P1[0]-P0[0],P1[1]-P0[1]);t1=(P3[0]-P2[0],P3[1]-P2[1])
                det=t0[0]*t1[1]-t0[1]*t1[0];d0=t0[0]*P0[0]+t0[1]*P0[1];d1=t1[0]*P3[0]+t1[1]*P3[1]
                if abs(det)<1e-9:bad.append(n);cur=z[-1];continue
                C=((d0*t1[1]-d1*t0[1])/det,(t0[0]*d1-t1[0]*d0)/det)
                M=tuple((P0[i]+3*P1[i]+3*P2[i]+P3[i])/8 for i in(0,1));r=[math.dist(C,q) for q in(P0,M,P3)]
                if max(r)/min(r)-1>tol:bad.append((n,round(max(r)/min(r),3)))
            cur=z[-1]
    return sorted(set(map(str,bad)))
def near_gaps(parts,limit=20,half=11):
    "free stroke ends that stop short of another stroke: white gap ahead of the end, if 0 < gap < limit"
    import re
    def pts(p,c):
        out=[];ends=[]
        for sub in re.findall(r'M[^M]*',p):
            cur=None;S=[]
            for k,a in re.findall(r'([MLCZ])([^MLCZ]*)',sub):
                v=[float(x) for x in a.split()];z=list(zip(v[::2],v[1::2]))
                if k=='M':st=cur=z[0];S.append(cur);continue
                if k=='Z':z=[st]
                q=[cur,*z]
                for i in range(1,61):
                    t=i/60;s=q
                    while len(s)>1:s=[tuple(a_+(b_-a_)*t for a_,b_ in zip(x,y)) for x,y in zip(s,s[1:])]
                    S.append(s[0])
                cur=z[-1]
            if isinstance(c,tuple):S=[q for q in S if c[0]-.1<=q[0]<=c[2]+.1 and c[1]-.1<=q[1]<=c[3]+.1]
            out+=S
            if 'Z' not in sub and S:ends+=[S[0],S[-1]]
        return np.array(out),ends
    X=[pts(p,c) for _,p,c in parts];bad=[]
    for i,(Pi,E) in enumerate(X):
        if any(np.sqrt(((Pi[:,None]-X[j][0][None])**2).sum(-1)).min()<=half+.8 for j in range(len(X)) if j!=i):continue   # attached somewhere: overhang, not a hesitant gap
        for e in E:
            D=[np.hypot(X[j][0][:,0]-e[0],X[j][0][:,1]-e[1]).min() for j in range(len(X)) if j!=i]
            if D and min(D)>half+1.5 and min(D)-half<limit:bad.append((parts[i][0],round(float(min(D))-half,1)))
    return bad
