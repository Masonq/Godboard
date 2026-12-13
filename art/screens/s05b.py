import sys; sys.path.insert(0,'/home/claude/myths/scr')
from lib import *
G='/home/claude/godboard/art/'
U=G+'units/'
c=canvas(G+'layers/bg_temple.png',dim=0.0)
grad(c,0,120,(8,5,24),0.85,0)
grad(c,560,844,(8,5,24),0,0.75)
# ---- board warp
flat=cv2.imread(G+'layers/board_flat.png',cv2.IMREAD_COLOR)[:,:,::-1]
fh,fw=flat.shape[:2]
BY0,BH,BT,BB=158,328,292,386; cx=195
src=np.float32([[0,0],[fw,0],[fw,fh],[0,fh]])
dst=np.float32([[P(cx-BT/2),P(BY0)],[P(cx+BT/2),P(BY0)],[P(cx+BB/2),P(BY0+BH)],[P(cx-BB/2),P(BY0+BH)]])
M=cv2.getPerspectiveTransform(src,dst)
rgba=np.dstack([flat,np.full((fh,fw),255,np.uint8)])
warp=cv2.warpPerspective(rgba,M,(W,H),flags=cv2.INTER_AREA,borderValue=(0,0,0,0))
# drop shadow + thickness
sh=np.zeros((H,W,4),np.uint8); m=(warp[...,3]>0).astype(np.uint8)*255
m2=np.roll(m,P(10),axis=0); sh[...,3]=cv2.GaussianBlur(m2,(0,0),P(8))//1; sh[...,3]=(sh[...,3]*0.75).astype(np.uint8)
c.alpha_composite(Image.fromarray(sh,'RGBA'))
side=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(side).polygon([(P(cx-BB/2),P(BY0+BH)),(P(cx+BB/2),P(BY0+BH)),(P(cx+BB/2-2),P(BY0+BH+9)),(P(cx-BB/2+2),P(BY0+BH+9))],fill=(70,52,34,255)); c.alpha_composite(side)
c.alpha_composite(Image.fromarray(warp,'RGBA'))
X0,X1=0.009,0.991; TOP=(0.0068,0.4995); BOT=(0.515,0.9946)
def cell(col,row,fy=0.5):
    if row<4: y0,y1=TOP; r=row
    else: y0,y1=BOT; r=row-4
    fx=(X0+(X1-X0)*(col+0.5)/6)*fw; fyy=(y0+(y1-y0)*(r+fy)/4)*fh
    q=cv2.perspectiveTransform(np.float32([[[fx,fyy]]]),M)[0,0]; return q[0]/K,q[1]/K
def cw(row): a=cell(0,row);b=cell(1,row); return b[0]-a[0]
# ---- bench
bench=Image.open(G+'layers/bench_1.png'); bench=bench.crop((0,0,bench.width,int(bench.height*0.72))); bw=384; bh=bw*bench.height/bench.width; BY=494
paste(c,bench,(390-bw)/2,BY,bw,bh,fit=False)
PX=[105,200,290,380,465,555,645,740]; PY=58/172
import math
def star(x,y,r):
    pts=[(P(x+math.cos(math.pi/2+i*math.pi/5)*(r if i%2==0 else r*0.45)),P(y-math.sin(math.pi/2+i*math.pi/5)*(r if i%2==0 else r*0.45))) for i in range(10)]
    lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).polygon(pts,fill=(255,206,60,255),outline=(70,40,0,255),width=P(0.8)); c.alpha_composite(lay)
def unit(n,x,y,size,back,flip=False,hp=1.0,own=True,st=1,bar=True):
    im=Image.open(U+('back/' if back else 'front/')+n+'.png'); s=P(size)/im.width
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).ellipse([P(x-size*0.17),P(y-size*0.035),P(x+size*0.17),P(y+size*0.035)],fill=(0,0,0,120)); c.alpha_composite(lay)
    c.alpha_composite(im,(int(P(x)-im.width/2),int(P(y)-im.height*0.93)))
    if bar:
        top=y-size*0.93*0.62-6; bw2=size*0.4
        rrect(c,x-bw2/2,top,bw2,5,1.5,(10,12,18),alpha=0.9); rrect(c,x-bw2/2+1,top+1,(bw2-2)*hp,3,1,GREEN if own else RED)
        for k in range(st): star(x-(st-1)*5+k*10,top-6,5)
# ---- units: enemies (front) rows 0..3, own (back) rows 4..7
enemy=[('koschei',0,2,1),('set',1,0,1),('medusa',1,4,2),('minotaur',2,1,1),('ares',2,3,2),('jorogumo',3,5,1)]
own=[('thor',4,2,2),('athena',4,4,1),('raijin',5,1,1),('kitsune',5,3,2),('tengu',6,5,1),('anubis',7,2,1)]
for n,row,col,st in sorted(enemy+own,key=lambda u:u[1]):
    x,y=cell(col,row,0.62); w=cw(row); isown=row>=4
    unit(n,x,y,w*2.0,back=isown,flip=(isown and col>=3),hp=0.9 if isown else 0.65,own=isown,st=st)
for i,n in enumerate(['loki','freya','oni']):
    x=(390-bw)/2+bw*PX[i]/851; y=BY+bh*PY
    unit(n,x,y,74,back=False,bar=False)
# ---- HUD top
circle_img(c,U+'front/anubis.png',10,12,46,zoom=1.9,oy=0.08)
text(c,'Maxsim',62,12,13); paste(c,icon('heart'),60,32,18,18); text(c,'76',80,33,12,col=(160,255,170)); rrect(c,102,38,48,7,3.5,(10,12,18),alpha=0.9); rrect(c,103,39,46*0.76,5,2.5,GREEN)
rrect(c,158,10,74,54,14,(14,10,36),outline=GOLD,ow=1.6,alpha=0.92)
text(c,'Раунд 7',158,14,10,'Bold',SUB,box=74,align='c',stroke=0); text(c,'0:24',158,28,22,'Black',GOLD,box=74,align='c')
circle_img(c,U+'front/odin.png',334,12,46,zoom=1.9,oy=0.08,ring=(255,110,110))
tw=twidth('Kraken_88',13); text(c,'Kraken_88',328-tw,12,13); paste(c,icon('heart'),310,32,18,18); tw=twidth('58',12); text(c,'58',306-tw,33,12,col=(255,150,150)); rrect(c,240,38,48,7,3.5,(10,12,18),alpha=0.9); rrect(c,241,39,46*0.58,5,2.5,RED)
rrect(c,8,72,86,28,14,(12,10,34),alpha=0.85); paste(c,icon('coin'),9,73,26,26); text(c,'34',40,76,14)
rrect(c,100,72,104,28,14,(12,10,34),alpha=0.85); text(c,'Проценты +4',100,79,10.5,'Bold',GOLD,box=104,align='c',stroke=0)
rrect(c,210,72,134,28,14,(12,10,34),alpha=0.85); text(c,'Серия побед 3 · +1',210,79,10.5,'Bold',(140,240,160),box=134,align='c',stroke=0)
rrect(c,350,72,32,28,14,(12,10,34),alpha=0.85); paste(c,icon('settings'),353,73,26,26)
# synergies column (left, over bg edge)
syn=[('Воины','2/4',True,(232,184,74)),('Маги','2/2',True,(143,123,255)),('Ёкаи','2/2',True,(255,122,122)),('Египет','1/2',False,(224,160,64)),('Асгард','1/2',False,(90,169,255))]
for i,(nm,v,act,col) in enumerate(syn[:4]):
    y=162+i*36; rrect(c,3,y,40,32,8,(12,10,34),outline=col if act else (90,90,120),ow=1.3,alpha=0.88)
    text(c,nm,3,y+3,7.5,'ExtraBold',col if act else (200,200,215),box=40,align='c',stroke=1.1)
    text(c,v,3,y+15,10,'Black',WHITE if act else SUB,box=40,align='c',stroke=1.2)
rrect(c,3,306,40,20,8,(12,10,34),alpha=0.88); text(c,'+1',3,309,10,'Black',SUB,box=40,align='c',stroke=0)
text(c,'На поле 6/6',300,466,10,'ExtraBold',WHITE,stroke=1.6)
# ---- shop panel
SY=598
lay=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
d.rounded_rectangle([P(2),P(SY),P(388),P(844+20)],P(18),fill=(16,12,38,240),outline=(212,173,94,255),width=P(1.6)); c.alpha_composite(lay)
grad(c,SY,SY+30,(60,44,110),0.35,0)
text(c,'Ур. 5',14,SY+8,13,'Black'); rrect(c,58,SY+13,50,6,3,(10,12,18)); rrect(c,59,SY+14,48*0.6,4,2,(150,130,255)); 
x=118
for v,col in [('70%',(200,200,210)),('25%',(90,210,120)),('5%',(80,150,255)),('0%',(190,110,255)),('0%',(255,180,50))]:
    lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).ellipse([P(x),P(SY+12),P(x+8),P(SY+20)],fill=col+(255,)); c.alpha_composite(lay)
    text(c,v,x+11,SY+9,10,'Bold',col,stroke=0); x+=12+twidth(v,10,'Bold')+8
paste(c,icon('book'),356,SY+4,26,26)
cards=[('valkyrie','Валькирия',1,(170,176,190)),('leshy','Леший',1,(170,176,190)),('bastet','Бастет',2,(90,210,120)),('oni','Они',2,(90,210,120)),('zeus','Зевс',3,(80,150,255))]
for i,(h,nm,cost,col) in enumerate(cards):
    x=8+i*62; y=SY+32; w,hh=58,128
    lay=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    g=np.zeros((P(hh),P(w),4),np.uint8); g[...,:3]=col; g[...,3]=np.linspace(150,20,P(hh))[:,None].astype(np.uint8)
    tile=Image.fromarray(g,'RGBA'); m=Image.new('L',tile.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,tile.width-1,tile.height-1],P(9),fill=255)
    base=Image.new('RGBA',tile.size,(22,20,48,255)); base.alpha_composite(tile); base.putalpha(m); c.alpha_composite(base,(P(x),P(y)))
    im=Image.open(U+'front/'+h+'.png'); im=im.crop((120,60,648,720)); paste(c,im,x-4,y+2,66,82)
    rrect(c,x,y+84,w,44,0,(12,10,30),alpha=0.85)
    rrect(c,x,y,w,hh,9,(0,0,0),outline=col,ow=2,alpha=0)
    text(c,nm,x,y+86,9.5,'ExtraBold',col,box=w,align='c',stroke=1.5)
    for k,sc in enumerate(['#e8b84a','#8f7bff'][: (1 if i%2 else 2)]):
        pass
    paste(c,icon('coin'),x+14,y+104,17,17); text(c,str(cost),x+33,y+104,12.5,'Black',(255,220,90),stroke=1.5)
# right column: refresh + lock
rrect(c,322,SY+32,62,62,31,(48,34,10),outline=GOLD,ow=2); paste(c,icon('refresh'),335,SY+38,36,36); 
paste(c,icon('coin'),336,SY+74,14,14); text(c,'2',352,SY+74,11,'Black',GOLD,stroke=1.4)
rrect(c,331,SY+104,44,44,22,(24,26,52),outline=(120,120,150),ow=1.5); paste(c,icon('lock'),339,SY+111,28,30)
# bottom row
rrect(c,8,SY+170,130,46,14,(40,34,90),outline=(150,130,255),ow=2); paste(c,icon('xp'),12,SY+176,34,34); text(c,'+4 опыта',50,SY+176,12,'Black'); paste(c,icon('coin'),50,SY+194,15,15); text(c,'4',68,SY+194,11.5,'Black',GOLD,stroke=1.4)
paste(c,kit('k00'),146,SY+168,236,50,fit=False); text(c,'В БОЙ',146,SY+180,20,'Black',(64,34,6),box=236,align='c',stroke=0)
out=save(c,'05_battle_prep.jpg'); print(out)
