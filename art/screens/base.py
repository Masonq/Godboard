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
def battle(dim=0.0,clean=False,bgonly=False,layout=None):
    c=Image.new('RGBA',(W,H),(0,0,0,255))
    CX0,CX1=70,955; SC=390/(CX1-CX0); OFF=150
    src=Image.open(G+'layers/arena_8x8.jpg').convert('RGBA').crop((CX0,0,CX1,1024))
    bg=src.resize((W,int(src.height*W/src.width)),Image.LANCZOS)
    top=bg.crop((0,0,W,P(50))).resize((W,P(OFF)+P(50))).filter(ImageFilter.GaussianBlur(P(12))); c.alpha_composite(top,(0,0))
    yb=P(OFF)+bg.height-P(40); need=H-yb
    mir=bg.crop((0,bg.height-need,W,bg.height)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(P(2)))
    c.alpha_composite(mir,(0,yb)); c.alpha_composite(Image.new('RGBA',(W,need),(10,7,22,120)),(0,yb))
    a=np.array(bg); n=a.shape[0]; ramp=np.clip(np.arange(n)/P(50),0,1)*np.clip((n-np.arange(n))/P(40),0,1); a[...,3]=(a[...,3]*ramp[:,None]).astype(np.uint8)
    c.alpha_composite(Image.fromarray(a),(0,P(OFF)))
    grad(c,0,OFF+50,(8,5,24),0.9,0.0)
    grad(c,560,844,(8,5,24),0.0,0.85)
    sx=lambda x:(x-CX0)*SC; sy=lambda y:y*SC+OFF
    RY=[439,473,509,551,596,648,706,772,848]
    hw=lambda y: 260+(421-260)*(y-439)/(848-439)
    def cell(col,row,fy=0.5):
        y=RY[row]+(RY[row+1]-RY[row])*fy; h=hw(y); x=513-h+2*h*(col+0.5)/8; return sx(x),sy(y)
    def cw(row):
        y=(RY[row]+RY[row+1])/2; return 2*hw(y)/8*SC
    if clean: return c,cell,cw
    bench=Image.open(G+'layers/bench_1.png'); bench=bench.crop((0,0,bench.width,int(bench.height*0.72)))
    bw=372; bh=bw*bench.height/bench.width; BY=sy(848)+14
    paste(c,bench,(390-bw)/2,BY,bw,bh,fit=False)
    PX=[105,200,290,380,465,555,645,740]
    if bgonly:
        L=dict(units=[],bench=[])
        for i,n in enumerate(['loki','freya','oni']): L['bench'].append(dict(n=n,x=(390-bw)/2+bw*PX[i]/851,y=BY+bh*0.42,s=cw(7)*2.0))
        enemy=[('koschei',0,3,1),('set',1,0,1),('medusa',1,5,2),('minotaur',2,2,1),('ares',3,4,2),('jorogumo',2,7,1)]
        own=[('thor',4,3,2),('athena',4,5,1),('raijin',5,1,1),('kitsune',5,4,2),('tengu',6,6,1),('anubis',7,3,1)]
        for n,row,col,st in sorted(enemy+own,key=lambda u:u[1]):
            x,y=cell(col,row,0.62); isown=row>=4
            L['units'].append(dict(n=n,x=x,y=y,s=cw(row)*2.15,back=isown,flip=bool(isown and col>=4),hp=0.9 if isown else 0.65,own=isown,st=st))
        L['cells']=[[[round(v,2) for v in cell(cc,r,0.62)] for cc in range(8)] for r in range(8)]
        L['cw']=[round(cw(r),2) for r in range(8)]
        L['ped']=[[round((390-bw)/2+bw*px/851,2),round(BY+bh*0.42,2)] for px in PX]
        return c,L
    for i,n in enumerate(['loki','freya','oni']):
        unit(c,n,(390-bw)/2+bw*PX[i]/851,BY+bh*0.42,cw(7)*2.0,back=False,bar=False)
    enemy=[('koschei',0,3,1),('set',1,0,1),('medusa',1,5,2),('minotaur',2,2,1),('ares',3,4,2),('jorogumo',2,7,1)]
    own=[('thor',4,3,2),('athena',4,5,1),('raijin',5,1,1),('kitsune',5,4,2),('tengu',6,6,1),('anubis',7,3,1)]
    for n,row,col,st in sorted(enemy+own,key=lambda u:u[1]):
        x,y=cell(col,row,0.62); isown=row>=4
        unit(c,n,x,y,cw(row)*2.15,back=isown,flip=(isown and col>=4),hp=0.9 if isown else 0.65,own=isown,st=st)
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
    CY=700
    paste(c,ui('ui_level_badge'),4,CY-28,80,55)
    text(c,'5',4,CY-15,20,'Black',GOLD,box=80,align='c',stroke=2)
    rrect(c,14,CY+30,60,6,3,(10,12,18),alpha=0.9); rrect(c,15,CY+31,58*0.6,4,2,(150,130,255))
    text(c,'6/10 опыта',4,CY+39,9.5,'Bold',SUB,box=80,align='c',stroke=1)
    paste(c,ui('ui_btn_xp'),88,CY-21,116,42,fit=False); text(c,'+4',122,CY-9,13,'Black'); paste(c,icon('coin'),150,CY-8,18,18); text(c,'4',170,CY-8,13,'Black',GOLD,stroke=1.4)
    text(c,'Купить опыт',88,CY+26,10,'Bold',SUB,box=116,align='c',stroke=1)
    paste(c,ui('ui_btn_fight'),210,CY-28,174,56,fit=False)
    text(c,'МАГАЗИН',246,CY-10,16,'Black',(70,36,6),box=128,align='c',stroke=0)
    rrect(c,262,CY+30,76,24,12,(12,10,34),outline=GOLD,ow=1.2,alpha=0.92); paste(c,icon('coin'),258,CY+27,30,30); text(c,str(coins),290,CY+34,13,'Black',box=44,align='c')
