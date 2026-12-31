"""The 32 invented places of TURBO SOLSTICE: 8 regions x 4 races. Colours are 'rgb' digits 0-3."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
BLK,DG,LG,WH,DR,RD,YE,BL,DB,SA,SB,SC,OR=range(1,14); SM,SL=14,15
REGION=['SUNREEF','COPPER MESA','PINEFALL','FROSTGATE','NEON BAY','STORMHEAD','EMBER PASS','MOONFLATS']
# keys: n name, sky top/mid/low, a light accent, b dark accent (also the far ground), c third accent, g1/g2 ground stripes,
# rd road, k1/k2 kerb, ln lane colour, sk skyline, o1/o2 roadside, ob hazard, wx weather, sf surface, to = colours at the end of the race
# wx: 0 dry 1 rain 2 snow 3 dust/ash 4 fog.  sf: 0 tarmac 1 wet 2 dirt 3 ice
# cv = type,curves,sharp,length,hills,steep,roadside,scatter,obstacles
def S(n,sky,a,b,c,g,rd,k,ln,sk,o1,o2,ob,cv,wx=0,sf=0,to=None):
    t,m,l=sky.split(); g1,g2=g.split(); k1,k2=k.split()
    return dict(n=n,top=t,mid=m,low=l,a=a,b=b,c=c,g1=g1,g2=g2,rd=rd,k1=k1,k2=k2,ln=ln,sk=sk,o1=o1,o2=o2,ob=ob,wx=wx,sf=sf,to=to or {},cv=cv)
ST=[
 S('PALM PARADE','023 133 332','031','012','210','331 321','111','301 333','333','sea','palm','parasol','puddle',(0,2,1,2,1,1,6,0,0)),
 S('CLIFFTOP ROAD','013 023 233','130','020','211','030 020','111','333 300','330','cliffs','cypress','villa','rock',(0,4,2,2,6,3,6,1,1)),
 S('CORAL DUSK','102 302 320','310','101','210','211 201','112','330 302','333','sunset','sail','palm','puddle',(1,3,2,4,3,1,5,2,1),to=dict(top='001',mid='102',low='301',g1='101',g2='001')),
 S('HARBOUR NIGHT','000 001 012','022','001','110','012 001','111','330 111','333','harbour','crane','lamp','cone',(0,5,3,3,2,2,7,0,2)),
 S('CACTUS FLATS','023 233 332','130','210','210','320 210','111','310 333','333','mesa','cactus','skull','rock',(0,2,2,4,1,1,5,2,1)),
 S('CANYON RIM','113 321 331','310','200','210','310 200','110','333 200','333','canyon','mesa','arrow','rock',(0,6,4,2,5,4,5,1,2)),
 S('SALT TEMPEST','221 221 332','221','211','210','332 322','221','211 221','221','dunes','tent','cactus','rock',(1,3,3,5,2,2,3,3,2),wx=3,sf=2),
 S('STARLIT WELLS','000 001 101','120','100','210','101 100','111','330 100','330','desertnight','well','cactus','log',(0,5,4,3,4,3,5,2,3)),
 S('TALL TIMBER','013 123 233','020','010','110','030 020','111','300 333','333','mount','pine','logs','log',(0,5,3,3,3,2,7,0,2)),
 S('AMBER WOODS','123 233 332','310','200','110','320 210','111','333 310','333','autumn','maple','fence','log',(0,4,4,4,5,3,7,1,1)),
 S('LAKE MIST','122 222 222','121','122','111','121 111','111','222 111','222','lake','reeds','pine','puddle',(1,4,3,4,2,2,5,2,1),wx=4),
 S('LUMBER TRAIL','012 112 321','120','010','110','120 010','210','100 210','210','castle','logs','maple','log',(0,7,5,2,6,4,6,3,4),sf=2,to=dict(top='001',mid='101',low='200')),
 S('FIRST SNOW','123 233 333','132','112','110','333 223','111','013 300','333','peaks','snowpine','snowman','rock',(0,3,2,3,3,2,6,1,1),wx=2),
 S('GLACIER RUN','013 033 233','133','023','113','233 133','123','033 333','333','glacier','ice','flag','rock',(1,5,4,4,4,4,5,2,2),sf=3),
 S('AURORA PASS','000 001 012','031','001','111','112 001','111','030 111','333','aurora','snowpine','igloo','rock',(0,6,5,3,5,3,5,2,2),sf=3,to=dict(mid='010',low='021')),
 S('WHITEOUT','222 222 333','222','222','111','333 222','222','300 222','222','village','flag','snowman','cone',(0,5,4,4,3,3,4,3,4),wx=2,sf=3),
 S('SKYLINE LOOP','001 102 302','033','001','303','102 001','111','303 033','333','city','tower','neon','cone',(0,4,4,3,2,1,7,0,2)),
 S('IRON BRIDGE','013 123 332','222','112','111','122 112','111','330 111','330','bridge','girder','lamp','cone',(1,2,3,5,4,3,7,0,3),to=dict(top='001',mid='102',low='310',g1='111',g2='001')),
 S('ARCADE MILE','000 100 200','303','100','031','111 000','111','033 303','303','signs','neon','billboard','cone',(0,6,6,3,1,1,7,1,3)),
 S('DAWN FREIGHT','112 211 321','221','111','210','221 211','111','310 333','333','docks','crate','crane','cone',(0,5,5,4,3,2,6,2,5),to=dict(top='023',mid='133',low='332')),
 S('TURBINE HILL','112 222 233','120','011','110','130 020','111','333 111','333','turbines','turbine','fence','puddle',(0,4,3,4,6,4,5,1,2)),
 S('RAIN COAST','111 112 222','121','011','110','120 010','011','330 111','333','light','lamp','wreck','puddle',(0,5,5,3,4,3,6,2,3),wx=1,sf=1),
 S('MARSH TRACK','011 111 221','120','011','110','111 010','110','010 110','110','marsh','reeds','wreck','puddle',(1,6,5,5,2,2,6,3,5),wx=4,sf=2),
 S('THUNDER RIDGE','001 101 112','022','001','111','012 001','111','330 111','330','storm','pylon','wreck','log',(0,7,5,4,7,5,5,2,4),wx=1,sf=1),
 S('CINDER ROAD','100 300 320','310','100','101','200 100','111','320 100','333','volcano','spire','vent','rock',(0,5,5,4,4,4,5,1,3)),
 S('ASHFALL','111 111 211','222','111','110','111 000','111','300 111','222','crater','deadtree','vent','rock',(1,6,5,6,3,4,5,2,4),wx=3),
 S('SUNKEN TEMPLE','113 213 321','130','110','210','220 110','210','321 110','210','temple','column','idol','rock',(0,7,6,4,5,4,6,1,4),sf=2),
 S('LAVA NIGHT','000 100 300','320','100','200','100 000','111','300 320','330','lavafield','crystal','spire','rock',(0,7,6,4,6,5,5,2,5)),
 S('LANDING STRIP','000 001 112','223','111','112','222 111','001','033 111','333','moon','dish','dome','rock',(0,5,5,5,3,3,5,0,3)),
 S('RINGWORLD','001 101 201','313','101','203','212 101','112','330 313','333','rings','crystal','dome','rock',(1,7,6,6,5,4,5,2,4)),
 S('EARTHRISE','000 000 001','222','111','111','333 222','111','300 333','111','earth','rocket','dish','rock',(0,6,6,6,6,5,4,3,5)),
 S('SOLSTICE GATE','013 303 330','330','202','033','303 202','111','330 033','333','gate','gatepost','crystal','cone',(0,7,7,7,6,5,7,1,5),to=dict(top='320',mid='331',low='333',g1='321',g2='310')),
]
assert len(ST)==32
# set pieces: 1 narrow stretches, 2 wide stretches, 4 tunnels, 8 oncoming traffic, 16 roadworks, 32 avenues
SETP=[32,1|4,2|32,2|16, 2,1|4,32,1|8, 1|16,8|32,1,1|16, 2,4,1|32,16, 2|4|16,1|2|8,4|2|32,16|8, 1|8,1|4,1,4|2, 1|4,2|16,1|32,1|4|16, 2|32,2|4,1|2,55]
for q in (3,12,16,23,25,29,31): SETP[q]|=64          # the road splits round a divider
for q in range(2,32,4): assert not SETP[q]&8
def cv(w,h): im=Image.new('L',(w,h),0); return im,ImageDraw.Draw(im)
# ---------------------------------------------------------------- roadside objects, 96x192 canvas, foot at the bottom
def scen(k):
    im,d=cv(96,192); R=random.Random(k); P=d.polygon; Q=d.rectangle; E=d.ellipse; L=d.line
    if k=='palm':
        for i in range(12): Q([44+i//2,60+i*11,52+i//2,72+i*11],fill=SC if i%2 else OR)
        for a in range(0,360,45):
            x=48+44*math.cos(math.radians(a)); y=48+34*math.sin(math.radians(a))+10*abs(math.cos(math.radians(a)))
            L([48,48,x,y],fill=SB,width=13); L([48,44,x,y-5],fill=SA,width=7)
    elif k=='parasol': Q([45,80,51,191],fill=LG); d.pieslice([4,50,92,140],180,360,fill=RD); d.pieslice([30,50,66,140],180,360,fill=WH); Q([20,170,76,186],fill=YE)
    elif k=='cypress': P([(48,20),(28,120),(34,176),(62,176),(68,120)],fill=SB); P([(48,20),(28,120),(34,176),(46,170)],fill=SA); Q([44,176,52,191],fill=SC)
    elif k=='villa': Q([8,100,88,191],fill=WH); Q([60,100,88,191],fill=LG); P([(0,104),(48,66),(96,104)],fill=OR); P([(48,66),(96,104),(60,104)],fill=DR); Q([20,120,36,140],fill=BL); Q([64,120,78,140],fill=DB); Q([38,150,54,191],fill=SC)
    elif k=='sail': P([(8,166),(88,166),(74,191),(22,191)],fill=RD); Q([46,20,50,166],fill=LG); P([(52,24),(52,156),(90,156)],fill=WH); P([(44,40),(44,156),(12,156)],fill=OR)
    elif k=='crane': Q([40,30,54,191],fill=OR); Q([4,24,92,36],fill=OR); L([47,4,8,26],fill=LG,width=5); L([47,4,90,26],fill=LG,width=5); Q([12,36,16,90],fill=LG); Q([2,90,30,112],fill=RD); Q([28,176,68,191],fill=DG); 
    elif k=='lamp': Q([44,20,52,191],fill=LG); Q([14,14,82,24],fill=DG); Q([10,22,34,34],fill=YE); Q([62,22,86,34],fill=YE); Q([34,176,62,191],fill=DG)
    elif k=='cactus':
        for (x,y0,y1,w) in ((40,40,191,18),(12,80,120,12),(72,64,110,12)): d.rounded_rectangle([x,y0,x+w,y1],6,fill=SB); Q([x+3,y0+5,x+8,y1-3],fill=SA)
        Q([18,112,42,122],fill=SB); Q([56,102,80,112],fill=SB)
    elif k=='skull': E([14,110,82,176],fill=WH); Q([30,160,66,191],fill=WH); E([24,132,42,154],fill=BLK); E([54,132,72,154],fill=BLK); P([(16,130),(0,90),(26,116)],fill=LG); P([(80,130),(96,90),(70,116)],fill=LG)
    elif k=='mesa': P([(8,191),(22,90),(74,80),(90,191)],fill=SC); P([(22,90),(74,80),(70,110),(26,120)],fill=OR); L([40,110,36,190],fill=DR,width=5); L([62,100,68,190],fill=DR,width=5)
    elif k=='arrow': Q([42,110,54,191],fill=LG); Q([4,40,92,112],fill=WH); P([(14,50),(48,76),(14,102)],fill=RD); P([(46,50),(80,76),(46,102)],fill=RD)
    elif k=='tent': P([(48,90),(2,191),(94,191)],fill=WH); P([(48,90),(30,191),(50,191)],fill=RD); P([(48,90),(66,191),(94,191)],fill=LG); Q([46,70,50,92],fill=DR); P([(50,70),(70,77),(50,84)],fill=RD)
    elif k=='well': Q([18,140,78,191],fill=LG); Q([18,140,78,150],fill=WH); Q([20,90,28,142],fill=SC); Q([68,90,76,142],fill=SC); P([(8,94),(48,62),(88,94)],fill=OR); Q([44,94,50,130],fill=BLK)
    elif k in('pine','snowpine'):
        Q([42,160,54,191],fill=SC)
        for i in range(4):
            y=10+i*38; w=20+i*9; P([(48,y-8),(48-w,y+52),(48+w,y+52)],fill=SB)
            P([(48,y-8),(48-w,y+34),(48+w//2,y+20)] if k=='snowpine' else [(48,y-8),(48-w,y+46),(44,y+40)],fill=WH if k=='snowpine' else SA)
    elif k=='logs':
        for x,y in ((6,150),(36,150),(66,150),(20,122),(50,122),(36,94)): E([x-4,y,x+30,y+40],fill=SC); E([x+3,y+8,x+23,y+32],fill=OR); E([x+9,y+15,x+17,y+25],fill=SC)
    elif k=='maple': Q([42,120,54,191],fill=SC); E([4,40,68,130],fill=SA); E([30,20,92,110],fill=SA); E([40,60,92,130],fill=SB); E([20,44,40,64],fill=YE)
    elif k=='fence':
        for x in (4,40,78): Q([x,110,x+13,191],fill=SC)
        Q([0,124,95,136],fill=OR); Q([0,154,95,166],fill=OR)
    elif k=='reeds':
        for i in range(9): x=8+i*10; h=60+R.randrange(70); L([x,191,x+R.randrange(-8,9),191-h],fill=SA if i%2 else SB,width=6); Q([x-4,186-h,x+4,206-h],fill=SC)
    elif k=='snowman': E([14,110,82,191],fill=WH); E([26,64,70,116],fill=WH); E([60,120,82,185],fill=LG); Q([30,46,66,66],fill=BLK); Q([22,64,74,70],fill=BLK); Q([24,108,72,116],fill=RD); Q([36,82,42,88],fill=BLK); Q([54,82,60,88],fill=BLK); Q([46,90,52,98],fill=OR)
    elif k=='ice': P([(8,191),(24,80),(40,120),(54,30),(74,110),(90,191)],fill=SA); P([(54,30),(74,110),(90,191),(58,191)],fill=SB); P([(24,80),(30,180),(16,180)],fill=WH); P([(54,30),(56,180),(44,180)],fill=WH)
    elif k=='flag': Q([22,30,30,191],fill=LG); P([(30,32),(90,54),(30,84)],fill=RD); P([(30,32),(60,43),(60,73),(30,84)],fill=OR)
    elif k=='igloo': d.pieslice([2,106,94,276],180,360,fill=WH); L([4,160,92,160],fill=LG,width=4); L([20,130,76,130],fill=LG,width=4); d.pieslice([32,140,64,240],180,360,fill=DB)
    elif k=='tower':
        Q([16,16,80,191],fill=DB); Q([60,16,80,191],fill=BLK)
        for y in range(26,185,18):
            for x in (22,40,62):
                if R.random()<.7: Q([x,y,x+10,y+9],fill=R.choice([YE,SA,WH]))
        Q([44,0,50,16],fill=RD)
    elif k=='neon': Q([42,90,54,191],fill=LG); Q([4,30,92,96],fill=BLK); Q([4,30,92,38],fill=SA); Q([4,88,92,96],fill=SA); P([(20,50),(48,63),(20,78)],fill=YE); P([(50,50),(78,63),(50,78)],fill=YE)
    elif k=='billboard': Q([14,120,22,191],fill=LG); Q([74,120,82,191],fill=LG); Q([0,40,95,122],fill=SC); Q([6,46,89,116],fill=BLK); E([20,56,56,106],fill=OR); Q([50,64,84,76],fill=WH); Q([50,86,76,98],fill=SA)
    elif k=='girder':
        Q([18,6,28,191],fill=RD); Q([68,6,78,191],fill=DR)
        for y in range(10,185,40): L([24,y,72,y+38],fill=RD,width=7); L([72,y,24,y+38],fill=DR,width=7)
    elif k=='crate': Q([4,110,60,191],fill=RD); Q([4,110,60,118],fill=OR); Q([44,60,92,122],fill=BL); Q([64,122,92,191],fill=SC)
    elif k=='turbine': P([(44,70),(52,70),(58,191),(38,191)],fill=WH); [P([(48,66),(48+60*math.cos(a)-6*math.sin(a),66+60*math.sin(a)+6*math.cos(a)),(48+22*math.cos(a+.4),66+22*math.sin(a+.4))],fill=WH) for a in (-1.4,.7,2.8)]; E([40,58,56,74],fill=LG)
    elif k=='wreck': P([(6,191),(16,130),(60,110),(90,150),(92,191)],fill=SB); L([48,120,20,40],fill=SC,width=9); L([34,80,70,50],fill=SC,width=7); L([28,60,8,44],fill=SC,width=6); P([(16,130),(60,110),(50,140)],fill=SA)
    elif k=='pylon':
        L([48,10,20,191],fill=LG,width=6); L([48,10,76,191],fill=LG,width=6)
        for y,w in ((40,34),(76,42)): Q([48-w,y,48+w,y+7],fill=LG); Q([48-w,y+7,52-w,y+18],fill=SA); Q([44+w,y+7,48+w,y+18],fill=SA)
        L([40,80,66,130],fill=DG,width=5); L([56,80,30,130],fill=DG,width=5); L([30,130,74,186],fill=DG,width=5)
    elif k=='spire': P([(10,191),(40,20),(56,6),(66,60),(88,191)],fill=DG); P([(40,20),(56,6),(50,191),(24,191)],fill=SC); L([56,40,62,190],fill=OR,width=7); L([62,110,76,190],fill=RD,width=6)
    elif k=='vent':
        P([(4,191),(30,120),(66,120),(92,191)],fill=DR); Q([30,112,66,124],fill=OR)
        for i,(x,r) in enumerate(((48,18),(40,22),(56,24))): E([x-r,84-i*32-r,x+r,84-i*32+r],fill=LG if i%2 else DG)
    elif k=='deadtree': L([48,191,46,90],fill=BLK,width=14); L([46,110,14,50],fill=BLK,width=9); L([46,96,80,30],fill=BLK,width=9); L([64,62,90,60],fill=BLK,width=7); L([28,76,6,84],fill=BLK,width=7)
    elif k=='column': Q([26,60,70,191],fill=LG); Q([34,60,42,191],fill=WH); Q([60,60,70,191],fill=DG); Q([16,44,80,62],fill=WH); Q([16,176,80,191],fill=LG); P([(50,44),(80,44),(80,60)],fill=SB)
    elif k=='idol': Q([14,60,82,191],fill=SC); Q([14,60,30,191],fill=OR); Q([24,86,42,104],fill=YE); Q([56,86,74,104],fill=YE); Q([44,104,54,130],fill=SB); Q([28,144,70,160],fill=BLK); Q([6,40,90,62],fill=OR)
    elif k=='crystal': P([(48,20),(70,70),(62,191),(34,191),(26,70)],fill=SA); P([(48,20),(70,70),(62,191),(48,191)],fill=SC); P([(16,110),(28,140),(26,191),(8,191),(4,140)],fill=SA); P([(80,100),(92,130),(90,191),(70,191),(70,130)],fill=SC); Q([40,60,44,150],fill=WH)
    elif k=='dish': P([(40,191),(46,110),(54,110),(60,191)],fill=LG); d.pieslice([4,20,92,130],20,200,fill=WH); d.pieslice([18,34,80,112],20,200,fill=DG); L([48,76,78,34],fill=RD,width=6)
    elif k=='dome': d.pieslice([2,96,94,286],180,360,fill=SA); d.pieslice([40,96,94,286],180,360,fill=SC); Q([36,154,60,191],fill=BLK); Q([16,150,28,162],fill=YE); Q([44,70,50,98],fill=RD)
    elif k=='rocket': P([(48,6),(66,50),(66,150),(30,150),(30,50)],fill=WH); P([(52,14),(66,50),(66,150),(54,150)],fill=LG); P([(30,110),(12,170),(30,160)],fill=RD); P([(66,110),(84,170),(66,160)],fill=DR); E([40,54,56,72],fill=BL); P([(34,150),(62,150),(48,191)],fill=OR)
    elif k=='gatepost': Q([30,30,66,191],fill=WH); Q([54,30,66,191],fill=LG); Q([30,70,66,84],fill=SA); Q([30,120,66,134],fill=SA); E([24,0,72,46],fill=YE); E([36,10,60,34],fill=WH); Q([20,176,76,191],fill=SC)
    else: raise KeyError(k)
    return im
# ---------------------------------------------------------------- skylines: 256x56, unique across the whole width
def skyline(style):
    R=random.Random(style); a=np.zeros((56,256),int)
    def band(y0,c0,c1):
        for y in range(y0,y0+8):
            for x in range(256):
                l=(y-y0)//2; a[y,x]=c1 if [(x%4==0 and y%2==0),(x+y)%4==0,(x+y)%2==0,(x+y)%4!=0][l] else c0
        a[y0+8:]=c1
    band(8,0,SM); band(24,SM,SL)
    im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im); P=d.polygon;Q=d.rectangle;E=d.ellipse;L=d.line
    G=lambda y=52:Q([0,y,255,55],fill=SB)
    def cone(x,h,l,dk,cap=None,k=1):
        P([(x,56-h),(x-h*k,56),(x+h*k,56)],fill=dk); P([(x,56-h),(x-h*k,56),(x-h//4*k,56)],fill=l)
        if cap: P([(x,56-h),(x-7*k,63-h),(x+7*k,63-h)],fill=cap)
    def stars(n,ymax=24):
        T=[(R.randrange(8),R.randrange(8)) for _ in range(3)]
        for _ in range(n): x,y=T[R.randrange(3)]; d.point([x+8*R.randrange(32),y+8*R.randrange(ymax//8)],fill=WH)
    if style=='sea':
        E([184,24,207,47],fill=YE); G(48)
        for x in (16,88,232): P([(x,48),(x+8,40),(x+24,40),(x+40,48)],fill=SA)
        for x in (188,196,204): Q([x-4,49,x+2,49],fill=YE)
    elif style=='cliffs':
        G(48)
        for x,w,h in ((0,48,32),(48,24,24),(168,40,24),(208,48,40)): Q([x,56-h,x+w-1,55],fill=LG); Q([x,56-h,x+w-1,59-h],fill=SA); [Q([x+i,60-h,x+i+2,55],fill=DG) for i in range(4,w,8)]
        Q([96,46,103,47],fill=WH); P([(98,36),(98,45),(106,45)],fill=WH)
    elif style=='sunset':
        E([88,14,151,77],fill=YE); [Q([88,y,151,y+(y-28)//10],fill=OR) for y in (32,38,44)]; G(48); [Q([104+i,49+i//4,135-i,49+i//4],fill=OR) for i in (0,8)]
        for x in (0,200): P([(x,48),(x+16,32),(x+32,40),(x+56,48)],fill=SB)
    elif style in('harbour','docks'):
        for x in range(0,256,8):
            h=R.choice([8,16,16,24]); Q([x,56-h,x+7,55],fill=BLK if style=='harbour' else DG)
            if style=='harbour':
                for y in range(58-h,54,4): d.point([x+2,y],fill=YE); d.point([x+5,y+1],fill=YE)
        for x in (40,120,200): Q([x,16,x+2,55],fill=RD if style=='docks' else LG); Q([x-16,16,x+23,18],fill=RD if style=='docks' else LG); Q([x-14,18,x-14,30],fill=LG)
        if style=='harbour': E([224,2,239,17],fill=WH); stars(14)
    elif style=='mesa':
        for x,w,h in ((0,32,24),(56,16,40),(88,48,16),(160,24,32),(208,40,24)): Q([x,56-h,x+w-1,55],fill=OR); Q([x+w-8,56-h,x+w-1,55],fill=SB); Q([x,63-h,x+w-1,65-h],fill=DR)
        E([128,8,143,23],fill=YE); Q([0,50,255,55],fill=SB)
    elif style=='canyon':
        for x,w,h in ((0,64,40),(64,16,32),(120,24,24),(176,16,32),(192,64,48)):
            for y in range(56-h,56): Q([x,y,x+w-1,y],fill=(OR,OR,OR,DR,DR,OR,SC,SC)[y%8])
        G(53)
    elif style=='dunes':
        for x,w,h in ((0,96,16),(80,80,24),(150,106,16)): P([(x,56),(x+w*2//3,56-h),(x+w,56)],fill=SA); P([(x+w*2//3,56-h),(x+w,56),(x+w//2,56)],fill=SB)
        for x,h in ((40,24),(120,32),(216,24)): P([(x,56-h),(x-h,56),(x+h,56)],fill=SC); P([(x,56-h),(x+h,56),(x+h//4,56)],fill=OR)
    elif style=='desertnight':
        stars(26); E([40,4,55,19],fill=WH); E([46,2,61,17],fill=0)
        for x,w,h in ((0,40,16),(72,16,32),(128,56,8),(200,32,24)): Q([x,56-h,x+w-1,55],fill=SB)
        G()
    elif style in('mount','peaks','castle','lake'):
        for x,h in ((0,24),(40,32),(80,16),(120,40),(168,24),(208,32),(256,24)): cone(x,h,SA if style!='peaks' else LG,SB,WH if style in('mount','peaks') else None)
        if style=='castle': Q([152,8,175,40],fill=DG); [Q([x,4,x+3,8],fill=DG) for x in (152,160,168)]; Q([144,0,151,40],fill=LG); Q([176,0,183,40],fill=LG); [d.point([x,y],fill=YE) for x in (147,162,179) for y in (12,20)]
        if style=='lake': Q([0,44,255,55],fill=SM); [Q([x,46+(x//8)%4*2,x+11,46+(x//8)%4*2],fill=WH) for x in range(0,256,16)]
        G(53 if style!='lake' else 55)
    elif style=='autumn':
        for x in range(-8,256,24): E([x,34,x+39,72],fill=(SA,SB,OR)[(x//24)%3])
        E([200,6,215,21],fill=YE); G(53)
    elif style=='glacier':
        for x,w,h in ((0,40,24),(40,24,40),(64,48,16),(136,32,32),(168,56,24),(224,32,40)): P([(x,56),(x,60-h),(x+8,56-h),(x+w,58-h),(x+w,56)],fill=WH); P([(x+w-8,57-h),(x+w,58-h),(x+w,56),(x+w-8,56)],fill=SA)
        G(53)
    elif style=='aurora':
        for x in range(256):
            y=10+int(5*math.sin(x*math.pi/32)); Q([x,y,x,y+9],fill=SA if x%2 else 0); Q([x,y+4,x,y+6],fill=SA)
        for x,h in ((16,16),(72,24),(144,16),(200,24)): cone(x,h,LG,SB)
        stars(8,8); G()
    elif style=='village':
        for x in range(8,256,40): Q([x,44,x+15,55],fill=SC); P([(x-3,44),(x+7,34),(x+18,44)],fill=WH); Q([x+4,47,x+7,50],fill=YE)
        for x in range(32,256,40): P([(x,28),(x-7,55),(x+7,55)],fill=LG)
    elif style in('city','signs'):
        E([216,4,231,19],fill=WH)
        for i in range(32):
            h=R.choice([8,16,24,32,40]); Q([i*8,56-h,i*8+7,55],fill=BLK if i%3 else DB)
            for y in range(58-h,55,4):
                for x in (1,4):
                    if (i%4*7+y*3+x)%5<2: Q([i*8+x,y,i*8+x+1,y],fill=YE)
        if style=='signs':
            for x,c in ((24,RD),(80,SA),(136,SC),(192,OR)): Q([x,20,x+23,35],fill=c); Q([x+2,22,x+21,33],fill=BLK); P([(x+6,24),(x+16,28),(x+6,32)],fill=c)
    elif style=='bridge':
        for x in (64,184): Q([x,8,x+7,55],fill=RD); Q([x+5,8,x+7,55],fill=DR)
        for x in range(0,256):
            u=((x-68)%120)/120.; y=int(12+30*(1-(2*u-1)**2)); Q([x,y,x,y+1],fill=RD)
            if x%8==0: Q([x,y,x,46],fill=LG)
        Q([0,46,255,48],fill=DR); G()
    elif style in('turbines','storm','marsh','light'):
        for x,w,h in ((-20,90,16),(60,80,24),(130,90,16),(200,80,24)): E([x,56-h,x+w,56+h],fill=SB if style!='turbines' else SA)
        if style=='turbines':
            for x in (24,96,168,232): Q([x,20,x+1,50],fill=WH); L([x,20,x+9,12],fill=WH,width=2); L([x,20,x-9,15],fill=WH,width=2); L([x,20,x+2,31],fill=WH,width=2)
        if style=='storm':
            for x in (72,200): P([(x+8,8),(x,22),(x+6,22),(x-2,40),(x+16,18),(x+9,18),(x+16,8)],fill=WH)
        if style in('storm','light'): [E([x,-6,x+47,13],fill=DG) for x in range(-10,256,32)]
        if style=='light': Q([120,12,127,55],fill=WH); [Q([120,y,127,y+4],fill=RD) for y in (20,32,44)]; Q([118,6,129,12],fill=YE); P([(130,6),(200,0),(200,16),(130,11)],fill=SL); G(50)
        if style=='marsh': [L([x,55,x+(x%5)-2,38+(x%7)],fill=SC,width=2) for x in range(4,256,12)]
        G(54)
    elif style in('volcano','crater','lavafield'):
        for x,h in ((0,16),(56,40),(104,16),(152,24),(208,32),(256,16)): 
            cone(x,h,DR,SB,OR if style!='crater' else LG)
            if style=='lavafield': L([x,58-h,x+h//2,56],fill=OR,width=2)
        if style=='volcano': E([44,0,60,10],fill=DG); E([54,2,76,14],fill=DG)
        if style=='crater': [E([x,2,x+39,18],fill=DG) for x in range(0,256,32)]
        G()
        if style=='lavafield': [Q([x,53,x+9,54],fill=OR) for x in range(0,256,16)]
    elif style=='temple':
        for k,x in enumerate((24,144)):
            for i in range(5): Q([x+i*8,48-i*8,x+87-i*8,55-i*8],fill=OR if i%2 else SA); Q([x+80-i*8,48-i*8,x+87-i*8,55-i*8],fill=SC)
            Q([x+40,20,x+47,55],fill=DG)
        for x in range(0,256,16): E([x-4,46,x+15,66],fill=SB)
    elif style in('moon','rings','earth'):
        stars(30)
        if style=='moon': E([176,4,199,27],fill=BL); E([180,7,192,16],fill=WH); E([188,16,196,24],fill=SA)
        if style=='rings': E([72,4,119,51],fill=SC); E([72,4,103,51],fill=SA); L([48,38,144,16],fill=YE,width=3); L([48,42,144,20],fill=OR,width=1); E([200,8,211,19],fill=OR)
        if style=='earth': E([96,8,159,71],fill=BL); E([104,14,132,34],fill=WH); E([124,26,152,46],fill=SA); E([110,38,126,48],fill=WH); Q([96,53,159,55],fill=SB)
        for x,w in ((0,40),(56,24),(160,32),(208,48)): P([(x,56),(x+8,46),(x+w-8,46),(x+w,56)],fill=LG); P([(x+w-8,46),(x+w,56),(x+w-14,56)],fill=DG)
        G(53)
    elif style=='gate':
        E([96,8,159,71],fill=YE); E([106,18,149,61],fill=WH); 
        for x in (72,176): Q([x,8,x+7,55],fill=WH); Q([x+5,8,x+7,55],fill=LG)
        Q([64,4,191,9],fill=SA); [Q([x,9,x+3,11],fill=SA) for x in range(64,192,8)]
        for x,h in ((0,24),(40,16),(216,16),(256,24)): cone(x,h,SC,SB)
        G()
    else: raise KeyError(style)
    o=np.array(im).astype(int); o[55,:]=np.where(o[55,:]==0,SB,o[55,:]); return o
