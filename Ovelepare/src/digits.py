"""Ovelepare numerals, cap height 160. One bowl radius R drives 0 2 3 5 6 9 (true circles); straights are 0/45/90."""
import math
from glyphs import arc,ring,line
q=math.sqrt(.5);s2=2**.5
def digits(w):
    h=w/2;b=160-h;tip=h*(1+s2)                      # tip: how far a 45 degree corner reaches past its centreline
    R=(160-(2-s2)*h)/(2+s2)                         # makes the 2's diagonal land exactly under its left edge
    c=h+R;W=2*c;cy=b-R;D={};BOX=(-99,0,400,160)
    D['0']=[('Loop',f'M{W-h} {c} L{W-h} {cy} '+arc(c,cy,R,R,0,180,False)+f' L{h} {c} '+arc(c,c,R,R,180,360,False)+' Z',None,w)]
    f=lambda xs,S,L:('Flag',line((S+60,-60),(S-L,L)),(-99,0,xs+h,160),w)      # 45 degree stroke on x+y=S, down to y=L
    xs=40+h*.6;S=xs-h+h*s2
    D['1']=[('Stem',line((xs,0),(xs,160)),None,w),f(xs,S,44+.3*h)]
    D['2']=[('Swan',arc(c,c,R,R,180,405)+f' L{c+R*q-(b-c-R*q)} {b} L{W} {b}',None,w)]
    X=W-tip;y=b-2*R
    D['3']=[('Zig + bowl',line((h*.6,h),(X,h),(X-(y-h),y),(c,y))+arc(c,cy,R,R,270,515,False),None,w)]
    D['5']=[('Flag + bowl',line((W-h*.8,h),(h*1.4,h),(h*1.4,y),(c,y))+arc(c,cy,R,R,270,515,False),None,w)]
    yb=112-.35*h;xs=tip+yb-h*s2+h
    D['4']=[('Slash + bar',line((tip+yb+60,-60),(tip,yb),(xs+h+18,yb)),f'M-99 0 L{xs+h} 0 L{xs+h} {yb-h-1} L{xs+h+18} {yb-h-1} L{xs+h+18} 160 L-99 160 Z',w),('Stem',line((xs,0),(xs,160)),None,w)]
    D['6']=[('Ring',ring((c,cy),R),None,w),('Tail',line((c-R*q,cy-R*q),(c-R*q+200,cy-R*q-200)),BOX,w)]
    D['9']=[('Ring',ring((c,c),R),None,w),('Tail',line((c+R*q,c+R*q),(c+R*q-200,c+R*q+200)),BOX,w)]
    k=X-(16+h*.7)   # leg well left of centre, or it reads as a T
    D['7']=[('Lid + leg',line((0,h),(X,h),(X-k,h+k),(X-k,160)),None,w)]
    r=(80-h);r1=r*.455;r2=r-r1;m=h+r2
    D['8']=[('Upper ring',ring((m,h+r1),r1),None,w),('Lower ring',ring((m,b-r2),r2),None,w)]
    return D
DIGITS=list('0123456789')
