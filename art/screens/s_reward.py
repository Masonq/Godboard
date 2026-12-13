from base import *
c,cell,cw=battle(); bottom_bar(c)
c.alpha_composite(Image.new('RGBA',c.size,(6,4,18,170)))
glow=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(glow).ellipse([P(20),P(170),P(370),P(560)],fill=(255,190,80,90)); c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(P(40))))
bx,by,bw=35,160,320; ban=ui('ui_reward_banner'); bh=bw*ban.height/ban.width
paste(c,ban,bx,by,bw,bh,fit=False)
text(c,'ПОБЕДА!',bx,by+bh*0.085,19,'Black',GOLD,box=bw,align='c',stroke=2.2)
text(c,'Раунд 7 · награда',bx,by+bh*0.22,11,'Bold',SUB,box=bw,align='c',stroke=1)
rows=[('За раунд','+5',WHITE),('За победу','+1',WHITE),('Проценты (34 монеты)','+2',(255,214,110)),('Серия побед ×3','+1',(140,240,160))]
y=by+bh*0.275
for nm,v,col in rows:
    text(c,nm,bx+74,y,11.5,'Bold',col,stroke=1.2); tw=twidth(v,13,'Black'); text(c,v,bx+bw-74-tw,y-1,13,'Black',col,stroke=1.4); y+=19
lay=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(lay).line([P(bx+74),P(y+2),P(bx+bw-74),P(y+2)],fill=(212,173,94,200),width=P(1)); c.alpha_composite(lay)
paste(c,icon('coin'),bx+bw/2-54,y+8,34,34); text(c,'+9',bx+bw/2-16,y+10,24,'Black',GOLD,stroke=2.2)
text(c,'Магазин откроется через 2 сек.',0,by+bh+14,11,'Bold',SUB,box=390,align='c',stroke=1)
save(c,'08_reward.jpg')
