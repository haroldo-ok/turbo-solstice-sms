"""Menu pictures for TURBO SOLSTICE, drawn from scratch."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
#      0 navy  1 purple 2 magenta 3 red 4 orange 5 yellow 6 white 7 black 8 grey 9 teal 10 cyan 11 dk grey 12 blue 13 text shade 14 green 15 white
PAL=[(0,0,1),(1,0,2),(2,0,2),(3,0,0),(3,2,0),(3,3,0),(3,3,3),(0,0,0),(2,2,2),(0,2,2),(0,3,3),(1,1,1),(0,0,2),(1,1,1),(0,2,0),(3,3,3)]
MP={1:7,2:11,3:8,4:6,5:1,6:3,7:5,8:10,9:12,10:14,11:14,12:4,13:4}
def paste_car(im,c,x,y):
    b=np.array(im)
    for r in range(c.shape[0]):
        for q in range(c.shape[1]):
            if c[r,q] and 0<=y+r<192 and 0<=x+q<256: b[y+r,x+q]=MP[c[r,q]]
    return Image.fromarray(b)
def dith(a,y,c0,c1,x0=0):
    for k in range(8):
        for x in range(x0,256): a[y+k,x]=c1 if [(x%4==0 and k%2==0),(x+k)%4==0,(x+k)%2==0,(x+k)%4!=0][k//2] else c0
def garage_bg(c3):
    """main menu: sun disc and car on the right, plain navy on the left for text"""
    a=np.zeros((192,256),int); im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im)
    d.ellipse([136,40,247,151],fill=5)
    for i,y in enumerate(range(72,136,8)): d.rectangle([136,y,247,y+1+i//2],fill=4 if y<104 else 3)
    d.rectangle([128,136,255,175],fill=1); 
    for i in range(5): d.rectangle([128,136+i*i*2,255,136+i*i*2],fill=2)
    d.polygon([(184,136),(192,136),(255,175),(128,175)],fill=11); d.polygon([(187,136),(189,136),(200,175),(184,175)],fill=6)
    m=c3.model(**c3.PLAYER[0]); return paste_car(im,c3.down(c3.render(m,24,36,104,64),104,64),140,112)
SPOT=[(44,120),(84,66),(40,40),(116,36),(150,84),(108,112),(200,112),(216,44)]
def tour(c3):
    a=np.full((192,256),0); a[24:144]=12; im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im); R=random.Random(5)
    for y in range(32,144,16):
        for x in range((y//16%2)*16,256,32): d.line([x+4,y+4,x+9,y+4],fill=9)
    col=[5,4,14,6,2,9,3,8]
    for (x,y),c in zip(SPOT,col):
        x&=~7; y&=~7
        blob=[(R.randrange(-20,20),R.randrange(-9,9),R.randrange(9,18),R.randrange(6,12)) for _ in range(6)]
        for grow,q in ((2,10),(0,c)):
            for dx,dy,w,h in blob: d.ellipse([x+dx-w-grow,max(25,y+dy-h-grow),x+dx+w+grow,min(142,y+dy+h+grow)],fill=q)
    for i in range(7):
        (x0,y0),(x1,y1)=SPOT[i],SPOT[i+1]; n=int(math.hypot(x1-x0,y1-y0)//9)
        for k in range(1,n): d.rectangle([x0+(x1-x0)*k//n,y0+(y1-y0)*k//n,x0+(x1-x0)*k//n+2,y0+(y1-y0)*k//n+1],fill=15 if False else 7)
    for x,y in SPOT: d.ellipse([x-4,y-4,x+4,y+4],fill=7); d.ellipse([x-2,y-2,x+2,y+2],fill=6)
    return im
def podium(c3):
    a=np.zeros((192,256),int); a[48:]=1; dith(a,40,0,1); im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im)
    for x in range(0,256,32): d.polygon([(128,24),(x,191),(x+15,191)],fill=2)
    for x,y,c,n in ((96,104,5,1),(32,120,8,2),(160,136,4,3)):
        d.rectangle([x,y,x+63,175],fill=c); d.rectangle([x,y,x+63,y+4],fill=6); d.rectangle([x+56,y+5,x+63,175],fill=11)
        q=x+24; w=7
        if n==1: d.rectangle([q+5,y+14,q+5+w-3,y+34],fill=7)
        else:
            d.rectangle([q,y+12,q+14,y+15],fill=7); d.rectangle([q,y+21,q+14,y+24],fill=7); d.rectangle([q,y+30,q+14,y+33],fill=7); d.rectangle([q+11,y+12,q+14,y+24],fill=7)
            d.rectangle([q,y+21,q+3,y+33],fill=7) if n==2 else d.rectangle([q+11,y+21,q+14,y+33],fill=7)
    d.rectangle([0,176,255,191],fill=0)
    return im
def ending(c3):
    """the finished tour: a low sun over the sea, the gate, and the car parked facing it"""
    a=np.zeros((192,256),int); a[24:]=1; dith(a,16,0,1); a[56:]=2; dith(a,48,1,2); a[80:]=4; dith(a,72,2,4)
    im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im)
    d.ellipse([88,40,167,119],fill=5); d.rectangle([0,96,255,151],fill=12)
    for i,y in enumerate(range(98,132,5)): d.rectangle([124-34+i*4,y,131+34-i*4,y+1],fill=5)
    for x in (56,192): d.rectangle([x,32,x+7,111],fill=6); d.rectangle([x+5,32,x+7,111],fill=8)
    d.rectangle([48,24,207,31],fill=5); d.rectangle([48,32,207,33],fill=4)
    d.rectangle([0,128,255,151],fill=11); d.rectangle([0,126,255,128],fill=6); [d.rectangle([x,140,x+15,141],fill=6) for x in range(0,256,32)]
    m=c3.model(**c3.PLAYER[0]); im=paste_car(im,c3.down(c3.render(m,-16,28,72,48),72,48),92,98); b=np.array(im); b[152:]=0
    return Image.fromarray(b)
def make(c3): return {'MENU':(garage_bg(c3),PAL),'MAP':(tour(c3),PAL),'PODIUM':(podium(c3),PAL),'ENDING':(ending(c3),PAL)}
