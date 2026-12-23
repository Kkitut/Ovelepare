"""Ovelepare punctuation. sym(w) -> {char:[(name,path,clip,width)]}; width 0 = filled shape. Same units as the letters
(cap 0..160, x-height top 32, baseline 160, y down). Everything is a true circle/arc or a 0/45/90 line; dots are squares, curly quotes are plain slashes."""
import math
from glyphs import arc,ring,line
from more_symbols import MORE,more_symbols
q=math.sqrt(.5)
def sym(w):
    h=w/2;r=.5*w+2.6;D={};A=90                     # r: half the side of the square dot, A: math axis
    hv=lambda k:w if w<=22 else 22+(w-22)*k         # lighter strokes in dense symbols above Bold
    dot=lambda x,y:('Dot',line((x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r))+' Z',None,0)
    H_=lambda x0,x1,y,n='Bar',t=w:(n,line((x0,y),(x1,y)),None,t)
    V_=lambda x,y0,y1,n='Stem',t=w:(n,line((x,y0),(x,y1)),None,t)
    gap=15+.12*(22-w)
    def comma(x,y):                                 # square dot running into a flat-cut 45 degree tail
        b=y+r;tw=1.3*r;L=1.35*r
        return[('Dot + tail',line((x-r,y-r),(x+r,y-r),(x+r,b),(x+r-L,b+L),(x+r-L-tw,b+L),(x+r-tw,b),(x-r,b))+' Z',None,0)]
    base=160-r
    D['.']=[dot(r,base)];D[',']=comma(r,base)
    D[':']=[dot(r,base),dot(r,32+r)];D[';']=comma(r,base)+[dot(r,32+r)]
    s=2*r+17+.2*(22-w);D['…']=[dot(r+i*s,base) for i in(0,1,2)]
    e=160-2*r-gap;D['!']=[V_(r,0,e),dot(r,base)]
    R=min(39+.1*(22-w),(e-w-4)/(1+2**.5));cx,cy=h+R,h+R;t=R*q
    D['?']=[('Hook',arc(cx,cy,R,R,180,405)+f' L{cx} {cy+2*t}'+f' L{cx} {e}',None,w),dot(cx,base)]
    tk=52;g=w+16+.35*(22-w)
    D["'"]=[V_(h,0,tk,'Tick')];D['"']=[V_(h,0,tk,'Tick'),V_(h+g,0,tk,'Tick')]
    t=w*(1-.22*min(1,max(0,w-4)/18));k=46;g2=(t+13+.35*(22-w))/q      # curly quotes: slashes only, mirrored pair
    def quote(m,n):return[('Slash',line((-60*m+i*g2,-60),((k+60)*m+i*g2,k+60)),(-999,0,999,k),t) for i in range(n)]
    D['‘'],D['“'],D['’'],D['”']=quote(1,1),quote(1,2),quote(-1,1),quote(-1,2)
    D['-']=[H_(0,60,A)];D['–']=[H_(0,100,A)];D['—']=[H_(0,170,A)];D['_']=[H_(0,120,172+h)]
    y0,y1=-12,172;R=112;yc=80;a=math.degrees(math.asin(90/R))
    D['(']=[('Arc',arc(h+R,yc,R,R,180-a,180+a),None,w)]
    x=R*(1-math.cos(math.asin(92/R)))+w*1.2
    D[')']=[('Arc',arc(x-h-R,yc,R,R,-a,a),None,w)]
    b=30+h;D['[']=[('Bracket',line((b+h,y0+h),(h,y0+h),(h,y1-h),(b+h,y1-h)),None,w)]
    D[']']=[('Bracket',line((0,y0+h),(b,y0+h),(b,y1-h),(0,y1-h)),None,w)]
    o=h/q/1
    D['/']=[('Slash',line((-40,200),(200,-40)),(-99,0,400,160),w)]
    D['\\']=[('Slash',line((-40,-40),(200,200)),(-99,0,400,160),w)]
    L=50;D['+']=[H_(0,2*L,A),V_(L,A-L,A+L)]
    k=13+.42*w;D['=']=[H_(0,96,A-k),H_(0,96,A+k)]
    t=w*(1-.42*min(1,max(0,w-4)/18));L=40;c=40;d=L
    D['*']=[V_(40,0,2*c,'Arm',t)]+[('Arm',line((40-d*q*1,c-z*d*q),(40+d*q,c+z*d*q)),None,t) for z in(1,-1)]
    t=hv(.5);D['#']=[V_(48,4,156,'Stem',t),V_(102,4,156,'Stem',t),H_(0,150,53,'Bar',t),H_(0,150,107,'Bar',t)]
    c=(80+h*0,84);t=hv(.25);RO=88-h;ri=27+.25*(22-min(w,22));m=(RO-ri)/2;X=88
    D['@']=[('Ring',ring((X,84),ri),None,t),
            ('Stem + outer ring',f'M{X+ri} {84-ri-t/2} L{X+ri} 84'+arc(X+ri+m,84,m,m,180,0,False)+arc(X,84,RO,RO,0,-310,False),None,t)]
    t=hv(.2);rr=25;a=rr+t/2
    D['%']=[('Upper ring',ring((a,a),rr),None,t),('Slash',line((-40,200),(200,-40)),(-99,0,400,160),t),('Lower ring',ring((160-a,160-a),rr),None,t)]
    S=48;x=h*2*q
    D['<']=[('Chevron',line((x+S,A-S),(x,A),(x+S,A+S)),None,w)]
    D['>']=[('Chevron',line((0,A-S),(S,A),(0,A+S)),None,w)]
    # ampersand: one ribbon, circle on top, circular bowl, everything between them tangent at 45 degrees
    t=hv(.5);h=t/2;ru=25-.1*(w-22);rb=36-.25*(w-22);cu=h+ru;by=160-h-rb;cx=60
    X_=cu+ru*2**.5;uy=by-rb*q;ux=cx-(uy-X_);bx=ux+rb*q
    e=(bx+rb*q,by+rb*q);u=e[1]-84
    D['&']=[('Ribbon',line((cx+(200-X_),200),(cx-ru*q,cu+ru*q))+arc(cx,cu,ru,ru,135,405,False)+f' L{ux} {uy}'+arc(bx,by,rb,rb,225,45,False)+f' L{e[0]+u} {e[1]-u}',(-99,0,400,160),t)]
    D.update(more_symbols(w,D))
    return D
ORDER=list('.,!?:;\'"-–—()[]/\\&+=*#@%_<>')+list('‘’“”…')      # basic set
SYMBOLS=ORDER+MORE
