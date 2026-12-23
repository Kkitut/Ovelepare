"""weights: re-inset each letter skeleton so cap/x-height/baseline stay put while the stroke changes. -> outlines.json"""
import sys,os,re,math,json
import glyphs as g4
import pathops as po
from symbols import sym
from digits import digits
WT={100:4,200:6.5,300:9.5,400:13,500:16,600:19,700:22,800:25,900:28}
Q=g4.Q
# inner strokes that go lighter above Bold (share of the extra weight they take)
INNER={'J':{'chord':.0,'Cross':.3,'Ring':.6},'I':{'Diag':.3},'E':{'Inner':.4},'F':{'Inner':.3,'Bar':.3},'W':{'arc':.3},'V':{'Inner':.3},'K':{'Inner':.2},'Q':{'Inner':.3},
       'R':{'Inner':.3},'L':{'Inner':.4},'D':{'Inner':.4},'U':{'arc':.5},'A':{'Inner':.6},'H':{'Step':.5},'j':{'':.5},'k':{'':.6},'f':{'':.7},'m':{'':.8}}
def cmds(d):return[(c,[float(v) for v in a.split()]) for c,a in re.findall(r'([MLCZ])([^MLCZ]*)',d)]
def subs(d):
    o=[]
    for c,v in cmds(d):
        z=list(zip(v[::2],v[1::2]))
        if c=='M':o.append([['M',z]])
        else:o[-1].append([c,z])
    return o
def samp(d):
    P=[]
    for s in subs(d):
        cur=st=None
        for c,z in s:
            if c=='M':cur=st=z[0];continue
            if c=='Z':z=[st]
            P+=[g4.ev([cur,*z],i/80) for i in range(81)];cur=z[-1]
    return P
def letter(k,w):
    G=g4.G[k];h=w/2;low=k.islower() and k!='f';s=(128-w)/106 if low else (160-w)/138;y0,t0=(43,32) if low else(11,0)
    if w==22:return[(n,d,c,22) for n,d,c in G]
    if k=='G':return[(n,d,c,w) for n,d,c in g4.gee(w,5*w/22)]   # trimmed to the stroke, so rebuilt per weight
    X=lambda x:h+(x-11)*s;Y=lambda y:t0+h+(y-y0)*s;m=lambda p:(X(p[0]),Y(p[1]));S_=[samp(d) for _,d,_ in G];out=[]
    for i,(n,d,c) in enumerate(G):
        dst='';oth=[p for j,S in enumerate(S_) if j!=i for p in S]
        for sb in subs(d):
            closed=sb[-1][0]=='Z';pts=[p for _,z in sb for p in z];z2=[m(p) for p in pts]
            if not closed:
                for e,b in((0,1),(-1,-2)):
                    p,r=pts[e],pts[b];L=math.dist(p,r)
                    if L<1e-6:continue
                    u=((p[0]-r[0])/L,(p[1]-r[1])/L);curve=(sb[1] if e==0 else sb[-1])[0]=='C'
                    if isinstance(c,tuple) and not(c[0]-.1<=p[0]<=c[2]+.1 and c[1]-.1<=p[1]<=c[3]+.1):
                        if not curve:z2[e]=(z2[e][0]+60*u[0],z2[e][1]+60*u[1])
                    elif curve and k!='M':pass
                    elif not(k=='b' and n=='Stem' and p[1]>100) and any(math.dist(p,o)<6 for o in oth):   # attached: land exactly on the other centreline
                        if w<22:
                            O=[o for o in oth if math.dist(p,o)<14];f=lambda t:min(math.dist((p[0]+t*u[0],p[1]+t*u[1]),o) for o in O)
                            t=min((i/4 for i in range(-32,33)),key=lambda t:(round(f(t),1),abs(t)));z2[e]=m((p[0]+t*u[0],p[1]+t*u[1]))
                    else:v=m((p[0]-11*u[0],p[1]-11*u[1]));z2[e]=(v[0]+h*u[0],v[1]+h*u[1])   # free end keeps its outer edge
            if w<22 and k=='b' and n.startswith('Bar'):   # return stroke still closes onto the stem's foot
                dx=X(68)+160+.55*h-z2[1][0]-z2[1][1];z2=[z2[0]]+[(a+dx,b_) for a,b_ in z2[1:]]
            if w<22 and k=='v' and n.startswith('Open'):  # diamond keeps resting on its bar
                z2=[(a,b_+4*s-4*w/22) for a,b_ in z2];e_=.5*(22-w);z2[0]=(z2[0][0]+e_,z2[0][1]-e_);z2[-1]=(z2[-1][0]-e_,z2[-1][1]-e_)
            it=iter(z2)
            for q_,z in sb:dst+=q_+' '.join('%.5f %.5f'%next(it) for _ in z)+' '
        if isinstance(c,tuple):
            pl=[c[0]==-50,k=='Z' and c[1]==86,k=='Q' and c[2]==90,False]
            c=(X(c[0]+11)-h if not pl[0] else -90,Y(c[1]) if pl[1] else Y(c[1]+11)-h,X(c[2]) if pl[2] else X(c[2]-11)+h,Y(c[3]-11)+h)
        elif isinstance(c,str):
            o=''
            for q_,v in cmds(c):o+=q_+' '.join('%.5f %.5f'%m(p) for p in zip(v[::2],v[1::2]))+' '
            c=o
            if k=='T':   # crescent tips: light weights need the arcs to run on until they really meet
                e=160+2*g4.q*(22.9 if w>22 else 22.9+(22-w)*.47)*1;e=X(e/2)+Y(e/2);c=f'M-300 {e+300:.3f} L{e+300:.3f} -300 L-300 -300 Z'
        if k=='Z' and n.startswith('Companion'):    # right edge lands exactly on the dome's corner
            dx=.5858*(h-11*s);dst=''.join(q_+' '.join('%.5f %.5f'%(a+dx,b) for a,b in zip(v[::2],v[1::2]))+' ' for q_,v in cmds(dst))
        t=w
        if w>22:
            for key,f in INNER.get(k,{}).items():
                if key in n:t=22+(w-22)*f;break
        out.append((n,dst,c,t))
    return out
def body(d,c,t):
    p=g4.topath(d)
    if t:p.stroke(t*Q,po.LineCap.BUTT_CAP,po.LineJoin.MITER_JOIN,20)
    p.simplify(fix_winding=True)
    return po.op(p,g4.topath(c) if isinstance(c,str) else g4.rect(c),po.PathOp.INTERSECTION) if c else p
def outline(k,parts,w):
    g4.NOW[0]=k;b=po.Path()
    for n,d,c,t in parts:b=po.op(b,body(d,c,t),po.PathOp.UNION)
    b.simplify(fix_winding=True)
    C=[c for c in g4.contours(b) if abs(g4.area(c))>max(.05,w*w/500)];s=1 if g4.area(max(C,key=lambda c:abs(g4.area(c))))>0 else -1
    return[g4.round_convex(g4.merge(c),5*min(1,w/22)**.9,s) for c in C]
def svg(C):
    d=''
    for c in C:
        d+='M%.3f %.3f'%tuple(c[0][0])
        for q_ in c:d+=' '+{2:'L',3:'Q',4:'C'}[len(q_)]+' '.join('%.3f %.3f'%tuple(p) for p in q_[1:])
        d+=' Z '
    return d.strip()
def allg(w):
    D={k:letter(k,w) for k in g4.G};D.update(digits(w));D.update(sym(w));return D
if __name__=='__main__':
    out={};base=None
    for wt,w in WT.items():
        out[wt]={k:outline(k,p,w) for k,p in allg(w).items()}
    ref={k:len(v) for k,v in out[700].items()}
    for wt in WT:
        bad={k:(len(v),ref[k]) for k,v in out[wt].items() if len(v)!=ref[k]};print(wt,'contours differ from Bold:',bad or 'none')
    for wt in WT:                                   # vertical alignment must not move with the weight
        e=[]
        for k in g4.G:
            f=lambda o:(min(p[1] for c in o for q_ in c for p in q_),max(p[1] for c in o for q_ in c for p in q_))
            a,b=f(out[wt][k]),f(out[700][k])
            if max(abs(a[0]-b[0]),abs(a[1]-b[1]))>2.2:e.append((k,[round(v,1) for v in(*a,*b)]))
        print(wt,'height drift >2.2:',e or 'none')
    d7=[k for k in g4.G if svg(out[700][k])!=g4.outline(k)[0]];print('700 letters identical to the board:',not d7,d7)
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'outlines.json'),'w'))
