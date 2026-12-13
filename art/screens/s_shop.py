from base import *
c,cell,cw=battle(); bottom_bar(c)
def diamond(x,y,r,col):
    lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).polygon([(P(x),P(y-r)),(P(x+r),P(y)),(P(x),P(y+r)),(P(x-r),P(y))],fill=col+(255,)); c.alpha_composite(lay)
# panel: translucent slanted shelf like reference
PT,PB=300,458
m=Image.new('L',c.size,0); ImageDraw.Draw(m).polygon([(P(14),P(PT)),(P(376),P(PT)),(P(390),P(PB)),(P(0),P(PB))],fill=255)
c.paste(c.filter(ImageFilter.GaussianBlur(P(8))),(0,0),m)
lay=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
d.polygon([(P(14),P(PT)),(P(376),P(PT)),(P(390),P(PB)),(P(0),P(PB))],fill=(30,34,62,228))
d.line([(P(14),P(PT)),(P(376),P(PT))],fill=(120,130,190,220),width=P(1.2))
d.polygon([(P(0),P(PB)),(P(390),P(PB)),(P(390),P(PB+4)),(P(0),P(PB+4))],fill=(70,78,120,230))
c.alpha_composite(lay)
grad(c,PT,PT+60,(90,100,160),0.18,0)
# spotlight beams behind heroes
for i in range(5):
    x=45+i*75
    beam=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(beam).polygon([(P(x-14),P(PT-40)),(P(x+14),P(PT-40)),(P(x+30),P(PT+70)),(P(x-30),P(PT+70))],fill=(120,190,255,40)); c.alpha_composite(beam.filter(ImageFilter.GaussianBlur(P(6))))
heroes=[('valkyrie','Валькирия',1,(215,218,226),['pan_asgard','cls_guardian'],0),('leshy','Леший',1,(215,218,226),['pan_slavic','cls_guardian'],0),
        ('bastet','Бастет',2,(110,230,130),['pan_egypt','cls_assassin'],0),('oni','Они',3,(100,190,255),['pan_japan','cls_warrior'],1),('zeus','Зевс',4,(205,140,255),['pan_olympus','cls_mage'],0)]
coins=34
for i,(h,nm,cost,col,tags,have) in enumerate(heroes):
    x=45+i*75; fy=PT+70
    unit(c,h,x,fy,96,back=False,bar=False)
    cc=(255,90,90) if cost>coins else WHITE
    tw=twidth(str(cost),12,'Black'); paste(c,icon('coin'),x-(16+tw)/2-2,fy+3,16,16); text(c,str(cost),x-(16+tw)/2+15,fy+3,12,'Black',cc,stroke=1.4)
    text(c,nm,x-37,fy+21,11,'ExtraBold',col,box=74,align='c',stroke=1.5)
    n=len(tags); 
    for k,t in enumerate(tags): paste(c,ui(t),x-n*9+k*18,fy+38,17,17)
    if have: text(c,'В наличии '+str(have),x-37,fy+58,8.5,'Bold',SUB,box=74,align='c',stroke=1)
# coins in shop (top-left) + library (top-right)
rrect(c,14,PT-34,86,28,14,(12,10,34),outline=GOLD,ow=1.2,alpha=0.92); paste(c,icon('coin'),10,PT-37,34,34); text(c,str(coins),44,PT-29,14,'Black',box=50,align='c')
paste(c,icon('book'),300,PT-36,26,26); text(c,'Библиотека',326,PT-34,9,'Bold',WHITE,stroke=1.1); text(c,'героев',326,PT-23,9,'Bold',WHITE,stroke=1.1)
# lock (bottom-left corner of panel) + big refresh (right)
paste(c,ui('ui_btn_lock'),4,PB-30,42,42)
lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).ellipse([P(326),P(PB-34),P(386),P(PB+26)],fill=(242,186,60,255),outline=(255,232,160,255),width=P(2)); c.alpha_composite(lay)
grad_l=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(grad_l).ellipse([P(332),P(PB-30),P(380),P(PB-6)],fill=(255,240,190,70)); c.alpha_composite(grad_l)
paste(c,ui('ui_btn_refresh').crop((180,180,606,609)) if False else icon('refresh'),340,PB-28,32,32)
paste(c,icon('coin'),338,PB+4,16,16); text(c,'2',356,PB+3,13,'Black',(70,36,6),stroke=0)
# level + odds row with collapse chevron, hint line
OY=PB+12
rrect(c,52,OY,268,26,13,(14,12,34),alpha=0.88)
text(c,'Ур. 5',62,OY+6,11.5,'Black')
x=108
for v,col in [('70%',(225,225,235)),('25%',(90,215,120)),('5%',(80,160,255)),('0%',(200,110,255)),('0%',(255,170,50))]:
    diamond(x,OY+13,4,col); text(c,v,x+6,OY+6,10.5,'Bold',col,stroke=0); x+=10+twidth(v,10.5,'Bold')+7
lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).line([(P(302),P(OY+10)),(P(307),P(OY+15)),(P(312),P(OY+10))],fill=(255,255,255,255),width=P(1.6)); c.alpha_composite(lay)
rrect(c,52,OY+29,268,20,10,(14,12,34),alpha=0.75)
text(c,'Сейчас чаще всего выпадают герои за 1–2 монеты',52,OY+33,8.5,'Bold',SUB,box=268,align='c',stroke=0)
save(c,'07_shop.jpg')
