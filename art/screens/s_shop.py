from base import *
c,cell=battle(); bottom_bar(c)
c.alpha_composite(Image.new('RGBA',c.size,(6,4,18,120)))
SY=420
panel=nine(ui('ui_shop_panel'),394,844-SY+30,f=0.2); c.alpha_composite(panel,(P(-2),P(SY)))
# grabber + header
rrect(c,175,SY+10,40,5,2.5,(200,190,230),alpha=0.6)
text(c,'Магазин героев',18,SY+24,16,'Black',GOLD)
paste(c,ui('ui_coin_plate'),222,SY+20,112,30,fit=False); text(c,'34',262,SY+26,14,'Black',box=60,align='c')
lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).ellipse([P(344),P(SY+19),P(376),P(SY+51)],fill=(30,22,60,255),outline=GOLD+(255,),width=P(1.5)); c.alpha_composite(lay)
lay=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(lay); d.line([P(353),P(SY+28),P(367),P(SY+42)],fill=(255,255,255,255),width=P(2.4)); d.line([P(367),P(SY+28),P(353),P(SY+42)],fill=(255,255,255,255),width=P(2.4)); c.alpha_composite(lay)
# odds
x=18; text(c,'Ур. 5  шансы:',x,SY+60,10.5,'Bold',SUB,stroke=0); x+=twidth('Ур. 5  шансы:',10.5,'Bold')+8
for v,col in [('70%',(200,200,210)),('25%',(90,210,120)),('5%',(80,150,255)),('0%',(190,110,255)),('0%',(255,180,50))]:
    lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).ellipse([P(x),P(SY+63),P(x+8),P(SY+71)],fill=col+(255,)); c.alpha_composite(lay)
    text(c,v,x+11,SY+60,10.5,'Bold',col,stroke=0); x+=12+twidth(v,10.5,'Bold')+8
paste(c,icon('book'),344,SY+57,22,22)
cards=[('valkyrie','Валькирия',1,'grey',(200,205,215),['pan_asgard','cls_guardian']),('leshy','Леший',1,'grey',(200,205,215),['pan_slavic','cls_guardian']),
       ('bastet','Бастет',2,'green',(110,230,130),['pan_egypt','cls_assassin']),('oni','Они',3,'blue',(110,170,255),['pan_japan','cls_warrior']),('zeus','Зевс',4,'purple',(200,140,255),['pan_olympus','cls_mage'])]
CW,CH,GAP=70,104,4.5; x0=(390-(5*CW+4*GAP))/2; cy=SY+86
for i,(h,nm,cost,fr,col,tags) in enumerate(cards):
    x=x0+i*(CW+GAP)
    frame=ui('ui_card_'+fr); fw_,fh_=frame.size
    # hero inside, clipped to inner area
    inner=(x+CW*0.1,cy+CH*0.07,CW*0.8,CH*0.72)
    im=Image.open(U+'front/'+h+'.png').crop((110,40,658,720))
    s_=P(inner[2]*1.25)/im.width; im=im.resize((int(im.width*s_),int(im.height*s_)),Image.LANCZOS)
    paste(c,frame,x,cy,CW,CH,fit=False)
    clip=Image.new('RGBA',(P(inner[2]),P(inner[3])),(0,0,0,0)); clip.alpha_composite(im,((clip.width-im.width)//2,P(inner[3])-im.height+P(4)))
    c.alpha_composite(clip,(P(inner[0]),P(inner[1])))
    for k,t in enumerate(tags): paste(c,ui(t),x+5,cy+6+k*17,15,15)
    text(c,nm,x,cy+CH*0.80,9,'ExtraBold',col,box=CW,align='c',stroke=1.5)
    paste(c,icon('coin'),x+CW/2-15,cy+CH+3,17,17); text(c,str(cost),x+CW/2+3,cy+CH+3,12.5,'Black',(255,220,90) if cost<=34 else RED,stroke=1.5)
# action row
AY=SY+222
paste(c,ui('ui_btn_lock'),18,AY+2,46,46)
text(c,'Замок',18,AY+50,9.5,'Bold',SUB,box=46,align='c',stroke=1)
paste(c,ui('ui_btn_xp'),76,AY+4,136,44,fit=False); text(c,'+4 опыта',122,AY+10,11,'Black',box=84,align='c'); paste(c,icon('coin'),150,AY+26,15,15); text(c,'4',167,AY+26,11.5,'Black',GOLD,stroke=1.3)
rrect(c,86,AY+54,116,6,3,(10,12,18),alpha=0.9); rrect(c,87,AY+55,114*0.6,4,2,(150,130,255)); text(c,'Ур. 5 · 6/10',76,AY+62,9.5,'Bold',SUB,box=136,align='c',stroke=1)
paste(c,ui('ui_btn_refresh'),300,AY-6,64,64)
text(c,'Обновить',284,AY+58,10,'Bold',WHITE,box=96,align='c',stroke=1.2); paste(c,icon('coin'),314,AY+72,15,15); text(c,'2',331,AY+72,11.5,'Black',GOLD,stroke=1.3)
# close button
paste(c,ui('ui_btn_fight'),70,AY+96,250,52,fit=False); text(c,'ГОТОВО',120,AY+112,17,'Black',(70,36,6),box=200,align='c',stroke=0)
save(c,'07_shop.jpg')
