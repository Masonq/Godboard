import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A='/home/claude/myths/art/'; HERO='/home/claude/myths/cut/'
K=2  # render scale
W,H=390*K,844*K
FONT='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
_fc={}
def font(size,w='ExtraBold'):
    k=(size,w)
    if k not in _fc:
        f=ImageFont.truetype(FONT,int(size*K)); f.set_variation_by_name(w); _fc[k]=f
    return _fc[k]
GOLD=(255,224,140); WHITE=(255,255,255); SUB=(200,208,240); DARK=(14,8,30); GREEN=(80,220,110); RED=(255,90,90)
def canvas(bg=None,dim=0):
    c=Image.new('RGBA',(W,H),(0,0,0,255))
    if bg:
        b=Image.open(bg).convert('RGBA'); b=cover(b,W,H); c.alpha_composite(b)
    if dim: c.alpha_composite(Image.new('RGBA',(W,H),(10,6,30,int(255*dim))))
    return c
def cover(im,w,h):
    s=max(w/im.width,h/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    x=(im.width-w)//2; y=(im.height-h)//2; return im.crop((x,y,x+w,y+h))
def P(v): return int(round(v*K))
def paste(c,path_or_im,x,y,w=None,h=None,fit=True,flip=False,alpha=1.0):
    im=Image.open(path_or_im).convert('RGBA') if isinstance(path_or_im,str) else path_or_im
    if w and h and fit:
        s=min(P(w)/im.width,P(h)/im.height); im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
        ox=P(x)+(P(w)-im.width)//2; oy=P(y)+(P(h)-im.height)//2
    elif w and h:
        im=im.resize((P(w),P(h)),Image.LANCZOS); ox,oy=P(x),P(y)
    else: ox,oy=P(x),P(y)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if alpha<1: a=im.split()[3].point(lambda v:int(v*alpha)); im.putalpha(a)
    c.alpha_composite(im,(ox,oy)); return im
def grad(c,y0,y1,col,a0,a1):
    h=P(y1)-P(y0); g=np.zeros((h,W,4),np.uint8); g[...,:3]=col
    g[...,3]=np.linspace(a0*255,a1*255,h)[:,None].astype(np.uint8)
    c.alpha_composite(Image.fromarray(g,'RGBA'),(0,P(y0)))
def rrect(c,x,y,w,h,r,fill,outline=None,ow=1.5,alpha=1):
    lay=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    f=tuple(fill)+(int(255*alpha),) if len(fill)==3 else fill
    d.rounded_rectangle([P(x),P(y),P(x+w),P(y+h)],P(r),fill=f,outline=(tuple(outline)+(255,)) if outline else None,width=P(ow) if outline else 0)
    c.alpha_composite(lay)
def text(c,s,x,y,size,w='ExtraBold',col=WHITE,box=None,align='l',stroke=2.2,scol=DARK,anchor=None):
    d=ImageDraw.Draw(c); f=font(size,w)
    if box is not None:
        tw=d.textlength(s,font=f)
        if align=='c': x=x+(box-tw/K)/2
        elif align=='r': x=x+box-tw/K
    d.text((P(x),P(y)),s,font=f,fill=col,stroke_width=P(stroke) if stroke else 0,stroke_fill=scol)
def twidth(s,size,w='ExtraBold'):
    d=ImageDraw.Draw(Image.new('RGB',(1,1))); return d.textlength(s,font=font(size,w))/K
def icon(n): return A+'icons/'+n+'.png'
def kit(n): return A+'kit/'+n+'.png'
def circle_img(c,path,x,y,d,zoom=2.3,oy=0.12,ring=GOLD,rw=2.5,bgcol=(40,50,95)):
    im=Image.open(path).convert('RGBA'); s=P(d)*zoom/im.width; im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    tile=Image.new('RGBA',(P(d),P(d)),bgcol+(255,)); tile.alpha_composite(im,((P(d)-im.width)//2,int(-im.height*oy)))
    m=Image.new('L',(P(d),P(d)),0); ImageDraw.Draw(m).ellipse([0,0,P(d)-1,P(d)-1],fill=255); tile.putalpha(m)
    c.alpha_composite(tile,(P(x),P(y)))
    if ring: lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).ellipse([P(x)-P(rw)//2,P(y)-P(rw)//2,P(x+d)+P(rw)//2,P(y+d)+P(rw)//2],outline=ring+(255,),width=P(rw)); c.alpha_composite(lay)
def pill(c,x,y,w,ic,val):
    paste(c,kit('k09'),x,y,w,38,fit=False); paste(c,icon(ic),x-6,y-4,38,38); text(c,val,x+32,y+9,14)
def save(c,name):
    out=name if name.startswith('/') or name.startswith('.') else '/home/claude/godboard/art/screens/'+name; c.convert('RGB').save(out,quality=92); return out
