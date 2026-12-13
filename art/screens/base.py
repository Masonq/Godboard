import sys,math; sys.path.insert(0,'/home/claude/godboard/art/screens')
from lib import *
G='/home/claude/godboard/art/'; U=G+'units/'; UI=G+'ui2/'
SHIFT=140
def ui(n): return Image.open(UI+n+'.png')
def nine(im,w,h,f=0.22):
    im=im.copy(); W0,H0=im.size; cx=int(min(W0,H0)*f); cy=cx; tw,th=P(w),P(h); s=th/H0*1.0
    cs=int(cx*min(1,tw/ (2*cx)*0.9, th/(2*cy)*0.9)); cs=max(8,min(cs,int(P(min(w,h))*0.3)))
    out=Image.new('RGBA',(tw,th),(0,0,0,0))
    def part(x0,y0,x1,y1,w_,h_): return im.crop((x0,y0,x1,y1)).resize((max(1,w_),max(1,h_)),Image.LANCZOS)
    xs=[0,cx,W0-cx,W0]; ys=[0,cy,H0-cy,H0]; ox=[0,cs,tw-cs,tw]; oy=[0,cs,th-cs,th]
    for i in range(3):
        for j in range(3):
            out.alpha_composite(part(xs[i],ys[j],xs[i+1],ys[j+1],ox[i+1]-ox[i],oy[j+1]-oy[j]),(ox[i],oy[j]))
    return out
def star(c,x,y,r):
    pts=[(P(x+math.cos(math.pi/2+i*math.pi/5)*(r if i%2==0 else r*0.45)),P(y-math.sin(math.pi/2+i*math.pi/5)*(r if i%2==0 else r*0.45))) for i in range(10)]
    lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).polygon(pts,fill=(255,206,60,255),outline=(70,40,0,255),width=P(0.8)); c.alpha_composite(lay)
def unit(c,n,x,y,size,back,flip=False,hp=1.0,own=True,st=1,bar=True):
    im=Image.open(U+('back/' if back else 'front/')+n+'.png'); s=P(size)/im.width
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).ellipse([P(x-size*0.2),P(y-size*0.045),P(x+size*0.2),P(y+size*0.045)],fill=(0,0,0,140)); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(1.5))))
    c.alpha_composite(im,(int(P(x)-im.width/2),int(P(y)-im.height*0.93)))
    if bar:
        top=y-size*0.93*0.62-6; bw2=size*0.42
        rrect(c,x-bw2/2,top,bw2,5,1.5,(10,12,18),alpha=0.9); rrect(c,x-bw2/2+1,top+1,(bw2-2)*hp,3,1,GREEN if own else RED)
        for k in range(st): star(c,x-(st-1)*5+k*10,top-6,5)
def battle(dim=0.0,clean=False):
    c=Image.new('RGBA',(W,H),(0,0,0,255))
    OFF=96; SC=390/1530
    src=Image.open(G+'layers/arena_v4.png').convert('RGBA'); bg=src.resize((W,int(src.height*W/src.width)),Image.LANCZOS)
    top=bg.crop((0,0,W,P(60))).resize((W,P(OFF)+P(60))).filter(ImageFilter.GaussianBlur(P(12))); c.alpha_composite(top,(0,0))
    bot=bg.crop((0,bg.height-P(40),W,bg.height)).resize((W,H-P(OFF)-bg.height+P(40))); c.alpha_composite(bot,(0,P(OFF)+bg.height-P(40)))
    a=np.array(bg); ramp=np.clip(np.arange(a.shape[0])/P(50),0,1); a[...,3]=(a[...,3]*ramp[:,None]).astype(np.uint8); c.alpha_composite(Image.fromarray(a),(0,P(OFF)))
    grad(c,0,OFF+60,(8,5,24),0.9,0.0)
    grad(c,690,844,(8,5,24),0,0.7)
    sx=lambda x:x*SC; sy=lambda y:y*SC+OFF
    RY=[1044,1116,1204,1292,1380,1412,1500,1612,1740,1876]
    def edges(y):
        pts=[(1080,186,1361),(1457,122,1451),(1845,23,1535)]
        if y<=pts[1][0]: a,b=pts[0],pts[1]
        else: a,b=pts[1],pts[2]
        t=(y-a[0])/(b[0]-a[0]); return a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t
    def cell(col,row,fy=0.5):
        y0,y1=(RY[row],RY[row+1]) if row<4 else (RY[row+1],RY[row+2])
        y=y0+(y1-y0)*fy; l,r=edges(y); x=l+(r-l)*(col+0.5)/6; return sx(x),sy(y)
    def cw(row):
        y0,y1=(RY[row],RY[row+1]) if row<4 else (RY[row+1],RY[row+2]); l,r=edges((y0+y1)/2); return (r-l)/6*SC
    if clean: return c,cell,cw
    PEDX=[207,367,527,687,840,993,1153,1313]; PEDY=1977
    for i,n in enumerate(['loki','freya','oni']):
        unit(c,n,sx(PEDX[i]),sy(PEDY)+3,cw(7)*1.75,back=False,bar=False)
    enemy=[('koschei',0,2,1),('set',1,0,1),('medusa',1,4,2),('minotaur',2,1,1),('ares',2,3,2),('jorogumo',3,5,1)]
    own=[('thor',4,2,2),('athena',4,4,1),('raijin',5,1,1),('kitsune',5,3,2),('tengu',6,5,1),('anubis',7,2,1)]
    for n,row,col,st in sorted(enemy+own,key=lambda u:u[1]):
        x,y=cell(col,row,0.62); isown=row>=4
        unit(c,n,x,y,cw(row)*1.85,back=isown,flip=(isown and col>=3),hp=0.9 if isown else 0.65,own=isown,st=st)
    # top HUD
    circle_img(c,U+'front/anubis.png',10,12,46,zoom=1.9,oy=0.08)
    text(c,'Maxsim',62,12,13); paste(c,icon('heart'),60,32,18,18); text(c,'76',80,33,12,col=(160,255,170)); rrect(c,102,38,48,7,3.5,(10,12,18),alpha=0.9); rrect(c,103,39,46*0.76,5,2.5,GREEN)
    rrect(c,158,10,74,54,14,(14,10,36),outline=GOLD,ow=1.6,alpha=0.92)
    text(c,'Раунд 7',158,14,10,'Bold',SUB,box=74,align='c',stroke=0); text(c,'0:24',158,28,22,'Black',GOLD,box=74,align='c')
    circle_img(c,U+'front/odin.png',334,12,46,zoom=1.9,oy=0.08,ring=(255,110,110))
    tw=twidth('Kraken_88',13); text(c,'Kraken_88',328-tw,12,13); paste(c,icon('heart'),310,32,18,18); tw=twidth('58',12); text(c,'58',306-tw,33,12,col=(255,150,150)); rrect(c,240,38,48,7,3.5,(10,12,18),alpha=0.9); rrect(c,241,39,46*0.58,5,2.5,RED)
    # synergy icons (2 columns panel, top-left)
    syn=[('cls_warrior','2/4',True),('cls_mage','2/2',True),('pan_japan','2/2',True),('cls_guardian','1/2',False),('pan_egypt','1/2',False),('pan_asgard','1/2',False)]
    rrect(c,6,76,84,3*50+8,12,(10,8,30),alpha=0.55)
    for i,(ic,v,act) in enumerate(syn):
        x=12+(i%2)*40; y=82+(i//2)*50
        im=ui(ic)
        if not act: im=Image.blend(im.convert('RGBA'),Image.new('RGBA',im.size,(40,40,50,0)),0)
        if not act: a=im.split()[3]; im=im.convert('LA').convert('RGBA'); im.putalpha(a.point(lambda v:int(v*0.75)))
        paste(c,im,x,y,32,32)
        text(c,v,x-4,y+33,10,'Black',WHITE if act else (170,175,195),box=40,align='c',stroke=1.3)
    return c,cell,cw
def bottom_bar(c,coins=34):
    CY=708
    paste(c,ui('ui_level_badge'),4,CY-28,80,55)
    text(c,'5',4,CY-15,20,'Black',GOLD,box=80,align='c',stroke=2)
    rrect(c,14,CY+30,60,6,3,(10,12,18),alpha=0.9); rrect(c,15,CY+31,58*0.6,4,2,(150,130,255))
    text(c,'6/10 опыта',4,CY+39,9.5,'Bold',SUB,box=80,align='c',stroke=1)
    paste(c,ui('ui_btn_xp'),88,CY-21,116,42,fit=False); text(c,'+4',122,CY-9,13,'Black'); paste(c,icon('coin'),150,CY-8,18,18); text(c,'4',170,CY-8,13,'Black',GOLD,stroke=1.4)
    text(c,'Купить опыт',88,CY+26,10,'Bold',SUB,box=116,align='c',stroke=1)
    paste(c,ui('ui_btn_fight'),210,CY-28,174,56,fit=False)
    text(c,'МАГАЗИН',246,CY-10,16,'Black',(70,36,6),box=128,align='c',stroke=0)
    rrect(c,262,CY+30,76,24,12,(12,10,34),outline=GOLD,ow=1.2,alpha=0.92); paste(c,icon('coin'),258,CY+27,30,30); text(c,str(coins),290,CY+34,13,'Black',box=44,align='c')
