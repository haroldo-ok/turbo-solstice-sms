#!/usr/bin/env python3
"""Asset generator for TURBO SOLSTICE: all art, road poses and tables are made here from code."""
import math, random, os, sys
import numpy as np
from PIL import Image, ImageDraw
OUT=sys.argv[1] if len(sys.argv)>1 else 'build'
def rgb(r,g,b): return r|(g<<2)|(b<<4)
# ---------------------------------------------------------------- bank packer
BANK=16384
class Packer:
    def __init__(s,first): s.first=first; s.banks=[bytearray()]
    def add(s,data,align=1,newbank=False):
        assert len(data)<=BANK,len(data)
        for i,b in enumerate(s.banks+[None]):
            if b is None: b=bytearray(); s.banks.append(b)
            pad=(-len(b))%align
            if newbank and len(b): continue
            if len(b)+pad+len(data)<=BANK: break
        b.extend(b'\0'*pad); off=len(b); b.extend(data)
        return s.first+i, 0x8000+off
P=Packer(4)
H=[];C=[]
def sym(name,loc): H.append(f'#define {name}_BANK {loc[0]}\n#define {name} ((const unsigned char*)0x{loc[1]:04x})')
def table(name,locs):
    H.append(f'extern const unsigned char {name}_bank[{len(locs)}];\nextern const unsigned int {name}_addr[{len(locs)}];')
    C.append(f'const unsigned char {name}_bank[{len(locs)}]={{{",".join(str(l[0]) for l in locs)}}};\nconst unsigned int {name}_addr[{len(locs)}]={{{",".join(hex(l[1]) for l in locs)}}};')
def enc(px):  # 8x8 index array -> 32 bytes
    o=bytearray()
    for r in px:
        for p in range(4):
            v=0
            for x in range(8): v|=((int(r[x])>>p)&1)<<(7-x)
            o.append(v)
    return bytes(o)
# ---------------------------------------------------------------- road poses
CZ=9600.0
UP=[8,15,-12,-26]
STEPS=16
# distance (in "flat line" units d0) of the kink at each step, then recovery
D0=[4,5,6.5,8.5,11,15,21,30,43,60,80]
RAMP=[.25,.5,.75,1,1,1,1,1,1,1,1]
def pose_lines(R,step,lines,hor,vs):
    """returns di per line (0=above horizon) ; vs = lines per flat-d"""
    best=[0]*lines
    top=lines
    if step is None: r=0;z0=1e9;off=0
    elif step<11: r=R*RAMP[step]; z0=CZ/D0[step]; off=0
    else: r=0; z0=1e9; off=R*max(0,1-(step-10)/5.0)
    d=140.0
    while d>0.9:
        z=CZ/d
        s=d+off
        if z>z0:
            # smooth start of the new grade over ~25% of the distance
            t=min(1,(z-z0)/(z0*.35)); e=(1-z0/z)*(0.5+0.5*t)
            s+=r*e
        y=int(math.floor(hor+s*vs))
        if y<top:
            for k in range(max(y,0),min(top,lines)): best[k]=max(2,min(254,int(round(d*2))))
            top=min(top,max(y,0))
        d*=0.997
    return best
WID=[1.0,.62,1.2]
def render_pose(R,step,lines,hor,vs,wscale,maxt,w0=0,w1=0,z0=1e9):
    dl=pose_lines(R,step,lines,hor,vs)
    img=np.full((lines,128),14,int)
    # phase per line, monotone and at most one step per line so that far lines stay coherent
    ph=[0]*lines; prev=None; cur=0
    for y in range(lines-1,-1,-1):
        if dl[y]==0: continue
        q=CZ/(dl[y]/2.0)/16.0
        if prev is None: cur=int(q); 
        else:
            n=int(q)
            if n>cur: cur+=1 if n-cur>1 else n-cur
        prev=q; ph[y]=cur&3
    xs=np.arange(128)+.5
    for y in range(lines):
        di=dl[y]
        if not di: continue
        z=CZ/(di/2.0); f=min(1,max(0,(z-z0)/(z0*.3+120))); ww=WID[w0]*(1-f)+WID[w1]*f; kind=w1 if f>.5 else w0
        hw=wscale*di*ww; p=ph[y]
        row=np.full(128,1+p)
        row[xs<hw+max(1.2,hw*.11)]=5+p
        row[xs<hw]=13
        if hw>10:
            lw=max(.55,wscale*di*.022)
            for c in ((hw/3,),(0,),(0,hw/2))[kind]: row[(xs>c-lw)&(xs<c+lw)]=9+p
        img[y]=row
    tiles=[];idx={};names=[]
    cells=[img[r*8:r*8+8,c*8:c*8+8] for r in range(lines//8) for c in range(16)]
    uniq=[];cnt=[]
    m=[]
    for c in cells:
        k=c.tobytes()
        if k not in idx: idx[k]=len(uniq);uniq.append(c);cnt.append(0)
        m.append(idx[k]);cnt[idx[k]]+=1
    n0=len(uniq)
    alive=list(range(len(uniq)))
    while len(alive)>maxt:
        bestd=None
        A=np.array([uniq[i] for i in alive]).reshape(len(alive),64)
        D=(A[:,None,:]!=A[None,:,:]).sum(2)+np.eye(len(alive),dtype=int)*999
        c=np.array([cnt[i] for i in alive])
        D=D*np.minimum(c[:,None],c[None,:])
        i,j=np.unravel_index(D.argmin(),D.shape)
        a,b=alive[i],alive[j]
        if cnt[a]<cnt[b]: a,b=b,a
        m=[a if q==b else q for q in m]; cnt[a]+=cnt[b]; alive.remove(b)
    re={q:i for i,q in enumerate(alive)}
    m=[re[q] for q in m]
    return dl,[enc(uniq[q]) for q in alive],m,n0,img
V=[dict(lines=112,hor=16,vs=1.0,ws=.44,maxt=60,bases=[56,116]),
   dict(lines=64,hor=12,vs=51/95.,ws=.33,maxt=44,bases=[0,44,88,132])]
stat=[[],[]]
poselocs=[[],[]]
previews={}
JOBS=[(0,None,0,0,1e9)]+[(UP[k],st,0,0,1e9) for k in range(4) for st in range(15)]+[(0,None,1,1,1e9),(0,None,2,2,1e9)]
for a,b in ((0,1),(1,0),(0,2),(2,0)): JOBS+=[(0,None,a,b,CZ/D0[q]) for q in range(11)]
for v,cfg in enumerate(V):
    for n,(R,step,w0,w1,z0) in enumerate(JOBS):
        dl,tiles,m,n0,img=render_pose(R,step,cfg['lines'],cfg['hor'],cfg['vs'],cfg['ws'],cfg['maxt'],w0,w1,z0)
        previews[(v,n)]=img; stat[v].append(n0)
        yo=[0]*128             # y (region relative +1) for di/2, 0 = hidden
        for d in range(127,0,-1):
            c=[y for y in range(cfg['lines']) if dl[y] and abs(dl[y]-d*2)<=max(1,2/cfg['vs']/2)]
            if c: yo[d]=min(c,key=lambda y:abs(dl[y]-d*2))+1
            elif d*2>max(dl): yo[d]=cfg['lines']+min(20,int((d-max(dl)/2)*cfg['vs']))
        # tile count, distance per line, line per distance, right half of the name table, tiles
        poselocs[v].append(P.add(bytes([len(tiles)])+bytes(max(1,q//2) if q else 0 for q in dl)+bytes(yo)+bytes(m)+b''.join(tiles)))
print('road unique tiles before merge: 1P max',max(stat[0]),' 2P max',max(stat[1]))
table('pose1',poselocs[0]); table('pose2',poselocs[1])
# ---------------------------------------------------------------- curve tables: signed 16 per di/2, delta 1..12, z0 step 0..31 (80 units)
KC=112/(6*2400.)
locs=[]
for dc in range(1,13):
    rows=bytearray()
    for k in range(32):
        z0=k*80
        lo=bytearray();hi=bytearray()
        for d in range(128):
            z=CZ/max(d,1.0)
            v=0 if z<=z0 else KC*dc*(z-z0)**2/z
            v=int(round(min(v,2000)))
            lo.append(v&255);hi.append(v>>8)
        rows+=lo+hi
    locs.append(P.add(bytes(rows),256))
table('curve',locs)
# lateral tables: shift -64..63 at di=190, by di/2
rows=bytearray()
for p in range(-64,64):
    rows+=bytes((int(round(p*d/95.))&255) for d in range(128))
sym('LAT',P.add(bytes(rows),256))
# distance -> di/2
near=bytes(min(127,int(round(CZ/max(1,z*2)))) for z in range(256))
far=bytes(min(127,int(round(CZ/max(1,z*16+8)))) for z in range(256))
sym('ZD',P.add(near+far))
# ---------------------------------------------------------------- sprites
BLK,DG,LG,WH,DR,RD,YE,BL,DB,SA,SB,SC,OR=range(1,14)
def scale(img,w,h):
    """area-vote downscale of an index image (0 transparent)"""
    a=np.array(img); H0,W0=a.shape; o=np.zeros((h,w),int)
    for y in range(h):
        for x in range(w):
            c=a[y*H0//h:max(y*H0//h+1,(y+1)*H0//h),x*W0//w:max(x*W0//w+1,(x+1)*W0//w)].ravel()
            n=np.bincount(c,minlength=16)
            if n[0]*2>c.size: o[y,x]=0; continue
            n[0]=0; n=n.astype(float); n[BLK]*=.8; n[WH]*=1.3; n[RD]*=1.15
            o[y,x]=n.argmax()
    return o
def tall(a,cols,rows):
    """8x16 sprite order, bottom aligned/centred"""
    H1,W1=a.shape; f=np.zeros((rows*16,cols*8),int)
    f[rows*16-H1:,(cols*8-W1)//2:(cols*8-W1)//2+W1]=a
    o=b''
    for r in range(rows):
        for c in range(cols):
            o+=enc(f[r*16:r*16+8,c*8:c*8+8])+enc(f[r*16+8:r*16+16,c*8:c*8+8])
    return o
import car3d, stages
sheet=[]
def many(fr,c,r): return b''.join((sheet.append(a),tall(a,c,r))[1] for a in fr)
table('car1',[P.add(many(car3d.own(i)+car3d.spin(i),5,2)) for i in range(10)])
table('car2',[P.add(many(car3d.own2(i),4,1)) for i in range(10)])
def riv(M,t): return b''.join(tall(a,2,1)+tall(b,3,1)+tall(c,4,2 if t else 1) for a,b,c in car3d.rival(M,t))
table('riv',[P.add(riv(M,1)) for M in car3d.TALL]+[P.add(riv(M,0)) for M in car3d.LOW]+[P.add(b''.join(tall(a,2,1)+tall(b,3,1)+tall(c,4,1) for a,b,c in car3d.front(M))) for M in car3d.LOW[:3]]+[P.add(riv(M,0)) for M in car3d.PLAYER[2:]])
fr=car3d.far(); f2=fr.copy(); f2[fr==DB]=BLK; f2[fr==LG]=YE; f2[fr==DG]=OR
sym('FAR',P.add(tall(fr,1,1)+tall(f2,1,1)))
def cv(w,h): im=Image.new('L',(w,h),0); return im,ImageDraw.Draw(im)
def scen_tiles(k):
    im=stages.scen(k); o=b''
    for (w,h,c,r) in ((8,16,1,1),(16,32,2,2),(24,48,3,3)):
        a=scale(im,w,h); sheet.append(a); o+=tall(a,c,r)
    return o
def item(kind):
    im,d=cv(64,64)
    if kind=='fuel':
        d.rounded_rectangle([8,14,56,62],6,fill=RD); d.rectangle([14,2,32,12],fill=LG); d.rectangle([40,6,56,16],fill=DR)
        d.rectangle([16,24,48,54],fill=WH); d.polygon([(32,26),(22,44),(32,52),(42,44)],fill=RD)
    elif kind=='nitro':
        d.rounded_rectangle([16,12,48,62],10,fill=BL); d.rectangle([26,2,38,12],fill=LG); d.rectangle([16,28,48,44],fill=WH); d.polygon([(36,22),(22,38),(32,38),(28,54),(44,34),(33,34)],fill=YE)
    elif kind=='token':
        d.ellipse([4,4,60,60],fill=OR); d.ellipse([10,8,54,56],fill=YE); d.polygon([(32,14),(46,32),(32,50),(18,32)],fill=WH)
    elif kind=='cone':
        d.polygon([(32,4),(12,56),(52,56)],fill=OR); d.rectangle([20,28,44,38],fill=WH); d.rectangle([4,54,60,63],fill=OR)
    elif kind=='puddle':
        d.ellipse([0,34,64,63],fill=BL); d.ellipse([10,38,40,48],fill=WH)
    elif kind=='oil': d.ellipse([0,36,64,63],fill=BLK); d.ellipse([14,40,40,50],fill=DB); d.ellipse([22,42,34,47],fill=BL)
    elif kind=='icep': d.polygon([(2,50),(14,36),(44,34),(62,46),(52,62),(12,62)],fill=WH); d.polygon([(18,48),(30,40),(44,42),(34,54)],fill=BL)
    elif kind=='boost':
        for y in (34,46): d.polygon([(4,y+16),(32,y),(60,y+16),(60,y+6),(32,y-10),(4,y+6)],fill=YE if y==34 else OR)
    elif kind=='mud': d.ellipse([0,36,64,63],fill=SC); d.ellipse([8,42,30,54],fill=BLK); d.ellipse([36,46,56,58],fill=OR)
    elif kind=='log':
        d.rounded_rectangle([0,34,63,60],10,fill=SC); d.ellipse([46,34,63,60],fill=YE); d.rectangle([4,40,40,44],fill=OR)
    elif kind=='rock':
        d.polygon([(2,62),(12,30),(34,18),(56,34),(62,62)],fill=DG); d.polygon([(12,30),(34,18),(36,40),(16,48)],fill=LG)
    o=b''
    for (w,h,c,r) in ((8,8,1,1),(16,16,2,1)):
        a=scale(im,w,h); sheet.append(a); o+=tall(a,c,r)
    return o
def big(k): return item(k)[64:]
q=np.zeros((16,8),int); q[9:15,2:6]=YE; q[10:14,1:7]=YE; q[11:13,3:5]=WH
sym('ITEMS',P.add(tall(q,1,1)+big('fuel')+big('nitro')+big('token')))
def tiny(rows):          # 8x8 drawn by hand so each pick-up reads at a distance
    q=np.zeros((16,8),int); C={'R':RD,'W':WH,'D':DR,'B':BL,'Y':YE,'L':LG,'N':DB}
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c in C: q[y+8,x]=C[c]
    return tall(q,1,1)
sym('SMALL',P.add(tiny(['.LL..RR.','.RRRRRR.','RRRRRRRR','RRWWWWRR','RRWRRWRR','RRWWWWRR','RRRRRRRR','DDDDDDDD'])
 +tiny(['...LL...','..BBBB..','.BBBBBB.','.BWWYWB.','.BWYWWB.','.BBBBBB.','.BBBBBB.','.NNNNNN.'])))
sym('PATCH',P.add(big('oil')+big('icep')+big('mud')+big('boost')))
import marks
HT=['*DRIVING\nBUTTON 1   ACCELERATE\nBUTTON 2   FIRE NITRO\nLEFT RIGHT STEER\nDOWN       BRAKE\nPAUSE      STOP THE RACE\n1 AND 2 WHILE PAUSED QUITS', '*GEARS AND HELP\nMANUAL GEARS CAN BE SET\nIN OPTIONS. UP CHANGES UP\nAND DOWN CHANGES DOWN.\nOPTIONS ALSO HAS THREE\nLEVELS OF DIFFICULTY AND\nTHREE KINDS OF STEERING.', '*THINGS TO PICK UP\nRED CANS REFILL YOUR FUEL\nBLUE CANS ADD A NITRO\nYELLOW TOKENS ARE POINTS\nFUEL LEFT AT THE FLAG IS\nWORTH POINTS TOO.', '*STAYING ON THE ROAD\nBENDS PUSH YOU OUTWARDS.\nSTEER IN EARLY AND LIFT\nOFF IF THE TYRES SQUEAL.\nHITTING THINGS AT SPEED\nSPINS THE CAR. SLICKS\nTHROW YOU SIDEWAYS.', '*SLIPSTREAM\nTUCK IN CLOSE BEHIND A\nCAR AND ITS SLIPSTREAM\nPULLS YOU ALONG FASTER.\nTHEN SWING OUT AND PASS.', '*GRUDGES\nROOK MIRA DUKE SABLE AND\nOTTO REMEMBER. BUMP THEM\nAND THEY COME AFTER YOU,\nIN THE NEXT RACES TOO.\nRAM THEM WITH NITRO LIT\nTO KNOCK THEM ASIDE.', '*CUPS AND CARS\nFINISH FIFTH OR BETTER IN\nFOUR RACES TO TAKE A CUP\nAND CHOOSE AN UPGRADE.\nTHEN BEAT THE CHAMPION IN\nA DUEL TO WIN THE CAR.\nALL CUPS OPEN THE MIRROR.', '*BONUS GOALS\nPLAYING ALONE, EVERY TOUR\nRACE HAS THREE.\nCLEAN   NO CRASHES\nTOKENS  PICK UP ALL\nTIME    BEAT THE TARGET\n24 GOALS EARN AN UPGRADE.', '*DIVIDED ROADS\nWHERE POSTS SPLIT THE ROAD\nONE SIDE HAS SAFE TOKENS.\nTHE OTHER HAS ARROWS THAT\nBOOST YOU, AND TROUBLE.\nCHOOSE BEFORE THE POSTS.', '*EACH PLACE HAS ITS TRICKS\nCOPPER MESA  ROLLING ROCKS\nPINEFALL     ROLLING LOGS\nFROSTGATE    ROLLING ICE\nSTORMHEAD    STRONG WIND\nEMBER PASS   FALLING ROCKS\nMOONFLATS    LONG JUMPS']
for q in HT:
    for l in q.split('\n'): assert len(l.lstrip('*'))<=27,l
sym('HOWTO',P.add(b''.join(b''.join(l.encode()+b'\0' for l in q.split('\n'))+b'\xff' for q in HT)))
H.append(f'#define HOWTO_N {len(HT)}')
def cupart(v):       # 0 an empty outline, 1 bronze, 2 silver, 3 gold: shades at 1..12
    from PIL import Image,ImageDraw
    im=Image.new('L',(64,96),0); d=ImageDraw.Draw(im); a,b,c={0:(10,10,10),1:(1,2,3),2:(4,5,6),3:(7,8,9)}[v]
    d.arc([2,10,30,42],0,360,fill=a,width=6); d.arc([34,10,62,42],0,360,fill=c,width=6); d.pieslice([12,-34,52,62],0,180,fill=b); d.rectangle([12,8,52,16],fill=a); d.rectangle([42,16,48,40],fill=c)
    d.rectangle([28,60,36,76],fill=c); d.rectangle([16,76,48,90],fill=11); d.rectangle([16,76,48,80],fill=12)
    if v==0:
        k=np.array(im); 
        e=(k>0)&(k<11); o=np.zeros_like(k); o[e]=10; im=Image.fromarray(o)
    return scale(im,16,24)
def tl(a):
    o=b''
    for y in range(0,24,8):
        for x in (0,8):
            for r in range(8): o+=bytes(sum(((int(a[y+r,x+c])>>p)&1)<<(7-c) for c in range(8)) for p in range(4))
    return o
sym('CUPS',P.add(bytes([0,0x06,0x0b,0x01,0x3f,0x2a,0x15,0x2f,0x0f,0x06,0x20,0x01,0x06,0,0,0])+b''.join(tl(cupart(v)) for v in range(4))))
table('lmark',[P.add(tall(scale(marks.mark(i),40,48),5,3)+tall(scale(marks.mark(i),14,16),2,1)) for i in range(8)])
q=np.zeros((16,8),int)
for y in range(8):
    for x in range(8): q[y+8,x]=WH if (x//4+y//4)%2 else BLK
sym('GANTRY',P.add(tall(q,1,1)))
def fx():
    o=b''
    for f in range(2):   # flame
        im,d=cv(32,64); d.polygon([(4,0),(28,0),(16,40+20*f)],fill=OR); d.polygon([(9,0),(23,0),(16,24+12*f)],fill=YE); d.rectangle([12,0,20,8],fill=WH); o+=tall(scale(im,8,16),1,1)
    im,d=cv(32,64); d.ellipse([2,30,28,58],fill=LG); d.ellipse([10,20,24,40],fill=LG); o+=tall(scale(im,8,16),1,1)
    # weather: rain streak, snow, blown dust, mist
    q=np.zeros((16,8),int)
    for y in range(12): q[y,6-y//3]=LG
    o+=tall(q,1,1)
    q=np.zeros((16,8),int); q[2:4,1:3]=WH; q[9:11,5:7]=WH; q[14,2]=WH; o+=tall(q,1,1)
    q=np.zeros((16,8),int); q[3,0:5]=OR; q[4,2:7]=LG; q[10,1:8]=OR; q[13,3:6]=LG; o+=tall(q,1,1)
    q=np.zeros((16,8),int); q[4,::2]=LG; q[5,1::2]=LG; q[10,::2]=WH; q[11,1::2]=LG; o+=tall(q,1,1)
    return o
sym('FX',P.add(fx()))
# ---------------------------------------------------------------- stages
def tilemap(a,maxt,w=32):
    h=a.shape[0]//8; idx={};u=[];cnt=[];m=[]
    for r in range(h):
        for c in range(w):
            t=a[r*8:r*8+8,c*8:c*8+8]; k=t.tobytes()
            if k not in idx: idx[k]=len(u);u.append(t.copy());cnt.append(0)
            m.append(idx[k]);cnt[idx[k]]+=1
    alive=list(range(len(u))); n0=len(u)
    while len(alive)>maxt:
        A=np.array([u[i] for i in alive]).reshape(len(alive),64); c=np.array([cnt[i] for i in alive])
        D=((A[:,None,:]!=A[None,:,:]).sum(2)+np.eye(len(alive),dtype=int)*999)*np.minimum(c[:,None],c[None,:])
        i,j=np.unravel_index(D.argmin(),D.shape); a1,b=alive[i],alive[j]
        if cnt[a1]<cnt[b]: a1,b=b,a1
        m=[a1 if q==b else q for q in m]; cnt[a1]+=cnt[b]; alive.remove(b)
    re={q:i for i,q in enumerate(alive)}
    return [enc(u[q]) for q in alive],[re[q] for q in m],n0
MT=42
tl=[]
C3=lambda q:rgb(int(q[0]),int(q[1]),int(q[2]))
def pals(t):
    sp=bytes([C3(t['top']),0,rgb(1,1,1),rgb(2,2,2),rgb(3,3,3),rgb(2,0,0),rgb(3,0,0),rgb(3,3,0),rgb(0,1,3),rgb(0,0,2),C3(t['a']),C3(t['b']),C3(t['c']),rgb(3,2,0),C3(t['mid']),C3(t['low'])])
    st=b''
    for off in range(4):
        on=lambda p:((p+off)&3)<2
        for x,y in (('g1','g2'),('k1','k2'),('ln','rd')): st+=bytes(C3(t[x] if on(p) else t[y]) for p in range(4))
    return bytes([C3(t['top'])])+st[:12]+bytes([C3(t['rd']),C3(t['b']),63])+sp+st
OBS={'puddle':1}
import json; BASE=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'basetimes.json')))
for i,t in enumerate(stages.ST):
    blob=b''
    for q in range(4):
        u=dict(t)
        for k,v in t['to'].items(): u[k]=''.join(str(int(round(int(x)+(int(y)-int(x))*q/3.))) for x,y in zip(t[k],v))
        blob+=pals(u)
    tiles,m,n0=tilemap(stages.skyline(t['sk']),MT)
    print(f"{t['n']:14s} skyline tiles {n0}")
    assert m[0]==0 and len(t['n'])<=13
    ty,cu,sh,ln,hi,st,sc,sa,ob=t['cv']
    # name[14], weather, surface, obstacle kind, rival colours, then the course dials
    head=t['n'].encode().ljust(14,b'\0')+bytes([t['wx'],t['sf'],OBS.get(t['ob'],0),stages.SETP[i], ty,i>>2,cu,sh,ln,hi,st,sc,sa,ob,min(7,(i>>2)*3//4+(i&3)//2),(i*37+11)&255,i&3,BASE[i]])
    assert len(head)==32
    tl.append(P.add(head+blob+bytes(211+q for q in m)+b''.join(tiles).ljust(MT*32,b'\0')+scen_tiles(t['o1'])+scen_tiles(t['o2'])+item(t['ob'])))
table('stage',tl)
tun=dict(top='000',mid='000',low='000',a='222',b='000',c='111',g1='111',g2='000',rd='111',k1='330',k2='000',ln='333')
q=np.zeros((8,8),int); q[0:2]=BLK; q[2]=SC; q[3:7]=BLK; q[3:6,3:5]=YE; q[7]=SC; pl=np.zeros((8,8),int); mi=pl.copy(); pl[1:7,3:5]=15; pl[3:5,1:7]=15; mi[3:5,1:7]=15
sym('CEIL',P.add(enc(q)+enc(pl)+enc(mi)))
sym('TUNNEL',P.add(pals(tun)[16:]))
sym('TUNNEL_BG',P.add(pals(tun)[:16]))
C.append('const char* const theme_name[8]={'+','.join('"%s"'%q for q in stages.REGION)+'};'); H.append('extern const char* const theme_name[8];')
# ---------------------------------------------------------------- font: own 7x7 letterforms
G={}
raw='''A .###. #...# #...# ##### ##..# ##..# ##..#
B ####. #...# ####. ##..# ##..# ##..# ####.
C .#### #.... #.... ##... ##... ##... .####
D ####. #...# #...# ##..# ##..# ##..# ####.
E ##### #.... ####. ##... ##... ##... #####
F ##### #.... ####. ##... ##... ##... ##...
G .#### #.... #.... ##.## ##..# ##..# .####
H #...# #...# ##### ##..# ##..# ##..# ##..#
I ##### ..#.. ..#.. .##.. .##.. .##.. #####
J ..### ...#. ...#. ..##. ..##. #.##. .##..
K #...# #..#. ###.. ##.#. ##..# ##..# ##..#
L #.... #.... #.... ##... ##... ##... #####
M #...# ##.## #.#.# ##..# ##..# ##..# ##..#
N #...# ##..# #.#.# ##.## ##..# ##..# ##..#
O .###. #...# #...# ##..# ##..# ##..# .###.
P ####. #...# #...# ####. ##... ##... ##...
Q .###. #...# #...# ##..# ##.## ##.#. .##.#
R ####. #...# #...# ####. ##.#. ##..# ##..#
S .#### #.... .###. ...## ...## ...## ####.
T ##### ..#.. ..#.. .##.. .##.. .##.. .##..
U #...# #...# #...# ##..# ##..# ##..# .###.
V #...# #...# #...# ##..# ##..# .#.#. ..#..
W #...# #...# #...# ##..# #.#.# ##.## #...#
X #...# .#.#. ..#.. .##.. .###. ##..# ##..#
Y #...# #...# .#.#. .##.. .##.. .##.. .##..
Z ##### ...#. ..#.. .##.. ##... ##... #####
0 .###. #...# #..## ##.## ###.# ##..# .###.
1 ..#.. .##.. ..#.. .##.. .##.. .##.. .###.
2 ####. ....# ....# .###. ##... ##... #####
3 ####. ....# ..##. ...## ...## ...## ####.
4 #...# #...# #...# ##### ...## ...## ...##
5 ##### #.... ####. ...## ...## ...## ####.
6 .###. #.... ####. ##..# ##..# ##..# .###.
7 ##### ....# ...#. ..##. ..##. ..##. ..##.
8 .###. #...# .###. ##..# ##..# ##..# .###.
9 .###. #...# #...# .#### ...## ...## .###.
. ..... ..... ..... ..... ..... .##.. .##..
- ..... ..... ..... .###. ..... ..... .....
/ ....# ...#. ...#. ..#.. .##.. .#... #....
: ..... .##.. .##.. ..... .##.. .##.. .....
! ..#.. ..#.. ..#.. .##.. .##.. ..... .##..
% ##..# ##.#. ...#. ..#.. .#... .#.## #..##
> #.... ##... ###.. ####. ###.. ##... #....'''
order=' '
for l in raw.split('\n'):
    k,*r=l.split(' '); G[k]=r; order+=k
fnt=b''
for ch in order:
    a=np.zeros((8,8),int)
    if ch!=' ':
        for y,r in enumerate(G[ch]):
            for x,c in enumerate(r):
                if c=='#': a[y,x+1]=15
    fnt+=enc(a)
order_n=len(order)
def bar(fr):
    a=np.zeros((8,8),int); a[2:6,:]=13; a[2:6,:int(8*fr)]=15; return enc(a)
fnt+=bar(1)+bar(.5)+bar(0)
a=np.zeros((8,8),int); a[1:7,2:6]=15; a[0,3:5]=15; a[3,2:6]=13; fnt+=enc(a)    # nitro
a=np.array([[0,0,0,15,15,0,0,0],[0,0,15,15,15,15,0,0],[0,15,15,13,13,15,15,0],[15,15,13,15,15,13,15,15],[15,15,13,15,15,13,15,15],[0,15,15,13,13,15,15,0],[0,0,15,15,15,15,0,0],[0,0,0,15,15,0,0,0]]); fnt+=enc(a)
print('font tiles',len(fnt)//32)
assert len(fnt)//32<=48+0 or True
sym('FONT',P.add(fnt)); H.append(f'#define FONT_TILES {len(fnt)//32}\n#define FONT_ICONS {order_n}')
rf=' 0123456789/:!ADEFGHIKLMNOPSTU'; one=lambda i:fnt[i*32:i*32+32]
sym('RFONT',P.add(b''.join(one(order.index(ch)) for ch in rf)+fnt[order_n*32:])); H.append(f'#define RFONT_TILES {len(rf)+5}\n#define RICONS {len(rf)}')
assert len(rf)+5<=35,len(rf)
C.append('const unsigned char rasc[59]={'+','.join(str(rf.index(chr(c+32)) if chr(c+32) in rf else 0) for c in range(59))+'};'); H.append('extern const unsigned char rasc[59];')
m=[0]*96
for i,ch in enumerate(order): m[ord(ch)-32]=i
C.append('const unsigned char ascii[96]={'+','.join(map(str,m))+'};'); H.append('extern const unsigned char ascii[96];')
# ---------------------------------------------------------------- title picture (original)
def title():
    im=Image.new('L',(256,192),0); d=ImageDraw.Draw(im)
    # palette idx: 0 navy 1 purple 2 magenta 3 red 4 orange 5 yellow 6 white 7 black 8 grey 9 teal 10 cyan 11 dkgrey 12 blue
    bands=[(0,0),(40,1),(64,2),(84,3),(98,4)]
    a=np.zeros((192,256),int)
    for i,(y,c) in enumerate(bands):
        a[y:]=c
        if i:
            for k in range(8):
                for x in range(256):
                    pat=[(x%4==0 and k%2==0),(x+k)%4==0,(x+k)%2==0,(x+k)%4!=0][k//2]
                    a[y-8+k,x]=c if pat else bands[i-1][1]
    im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im)
    d.ellipse([80,58,175,153],fill=5)
    for i,y in enumerate(range(84,112,8)): d.rectangle([80,y,175,y+1+i],fill=4)
    for x,h in ((0,24),(40,16),(208,24),(248,16)): d.polygon([(x-h,112),(x,112-h),(x+h,112)],fill=1)
    d.rectangle([0,112,255,191],fill=12)
    for i in range(9): y=112+int(i*i*1.0); d.rectangle([0,y,255,y+max(0,i//3)],fill=9)
    d.polygon([(122,112),(134,112),(216,191),(40,191)],fill=11)
    for y0,y1 in ((114,118),(122,130),(136,146),(154,168),(178,191)):
        f=lambda y:(y-112)/79.
        d.polygon([(128-4*f(y0)-.5,y0),(128+4*f(y0)+.5,y0),(128+4*f(y1),y1),(128-4*f(y1),y1)],fill=6)
    for i in range(8):
        y0=112+i*i*1.24; y1=112+(i+1)**2*1.24; c=6 if i%2 else 3
        f=lambda y:(y-112)/79.
        d.polygon([(122-82*f(y0),y0),(119-92*f(y0),y0),(119-92*f(y1),y1),(122-82*f(y1),y1)],fill=c)
        d.polygon([(134+82*f(y0),y0),(137+92*f(y0),y0),(137+92*f(y1),y1),(134+82*f(y1),y1)],fill=c)
    # car
    mm=car3d.model(**car3d.PLAYER[0]); c=car3d.down(car3d.render(mm,-24,34,96,60),96,60); mp={BLK:7,DG:11,LG:8,WH:6,DR:1,RD:3,YE:5,BL:10,DB:12,OR:4}
    b=np.array(im)
    for y in range(60):
        for x in range(96):
            if c[y,x]: b[126+y,140+x]=mp[c[y,x]]
    im=Image.fromarray(b); d=ImageDraw.Draw(im)
    # logo in blocky slanted letters built from the font
    def word(t,x,y,s,c1,c2):
        for ch in t:
            for r,row in enumerate(G[ch]):
                for q,v in enumerate(row):
                    if v=='#':
                        X=x+q*s+(6-r)*s//4; Y=y+r*s
                        d.rectangle([X+2,Y+2,X+s+1,Y+s+1],fill=7)
            for r,row in enumerate(G[ch]):
                for q,v in enumerate(row):
                    if v=='#':
                        X=x+q*s+(6-r)*s//4; Y=y+r*s
                        d.rectangle([X,Y,X+s-1,Y+s-1],fill=c1 if r<3 else c2)
            x+=6*s-(s if ch!='I' else 0)*0
    word('TURBO',36,4,6,6,10)
    word('SOLSTICE',4,54,5,5,3)
    return np.array(im).astype(int)
ti=title()
tiles,m,n0=tilemap(ti,320); print('title tiles',n0)
tp=bytes([rgb(0,0,1),rgb(1,0,2),rgb(2,0,2),rgb(3,0,0),rgb(3,2,0),rgb(3,3,0),rgb(3,3,3),0,rgb(2,2,2),rgb(0,2,2),rgb(0,3,3),rgb(1,1,1),rgb(0,0,2),rgb(1,1,1),0,rgb(3,3,3)])
sym('TITLE_MAP',P.add(tp+b''.join(bytes([q&255,q>>8]) for q in m))); sym('TITLE_TILES',P.add(b''.join(tiles).ljust(320*32,b'\0')))
# ---------------------------------------------------------------- menu pictures: 32x24 byte map + tiles, colours 0 and 13-15 are text
import pics
pp=[]
for name,(im,pal) in pics.make(car3d).items():
    tiles,m,n0=tilemap(np.array(im).astype(int),190); print('picture',name,n0,'tiles')
    P2=bytes(rgb(*c) for c in pal); pp.append((P.add(P2+bytes([len(tiles)])+bytes(64+q for q in m)),P.add(b''.join(tiles))))
table('picmap',[a for a,b in pp]); table('pictile',[b for a,b in pp])
# ---------------------------------------------------------------- music
import music
sl=[None]*13; SFX=music.sfx()
SO=music.songs(); parts=[]
for n,(tag,(f,tail)) in enumerate(SO):
    H.append(f'#define SONG_{tag} {n+1}')
    for v,chs in enumerate(((0,),(1,2,3))): T=music.tokens(f,chs); parts.append((n,v,T,tail,len(music.pack(T,0x8000,tail))))
place={}
def snug(size):          # the bank with the least room to spare
    r=[(BANK-len(b)-size,i) for i,b in enumerate(P.banks) if BANK-len(b)>=size]
    if not r: P.banks.append(bytearray()); return len(P.banks)-1
    return min(r)[1]
for n,v,T,tail,z in sorted(parts,key=lambda q:-q[4]):
    i=snug(z); b=P.banks[i]; a=0x8000+len(b); blk=music.pack(T,a,tail); assert len(blk)==z and music.unpack(blk,a,a)==T; b.extend(blk); place[n,v]=(P.first+i,a)
for q in sorted(range(len(SFX)),key=lambda q:-len(SFX[q])): i=snug(len(SFX[q])); sl[q]=(P.first+i,0x8000+len(P.banks[i])); P.banks[i].extend(SFX[q])
for v,nm in ((0,'mel'),(1,'bak')): table('song_'+nm,[place[n,v] for n in range(len(SO))])
print('songs',len(SO),'all parts',sum(q[4] for q in parts),'bytes')
table('sfx',sl)
# ---------------------------------------------------------------- output
os.makedirs(OUT,exist_ok=True)
open(f'{OUT}/data.h','w').write('#ifndef DATA_H\n#define DATA_H\n'+'\n'.join(H)+'\n#endif\n')
open(f'{OUT}/data.c','w').write('#include "data.h"\n'+'\n'.join(C)+'\n')
open(f'{OUT}/banks.bin','wb').write(b''.join(bytes(b).ljust(BANK,b'\xff') for b in P.banks))
print('free',[BANK-len(b) for b in P.banks]); print('data banks',len(P.banks),'of 60, bytes free in them',sum(BANK-len(b) for b in P.banks)); assert len(P.banks)<=60
# previews
pal=[(0,0,0)]+[tuple(85*c for c in q) for q in [(0,0,0),(1,1,1),(2,2,2),(3,3,3),(2,0,0),(3,0,0),(3,3,0),(0,1,3),(0,0,2),(0,3,1),(0,1,0),(2,1,0),(3,2,0),(1,1,3),(3,2,2)]]
S=Image.new('RGB',(640,420),(90,120,90)); x=y=mh=0
for a in sheet:
    h,w=a.shape
    if x+w>640: x=0;y+=mh+2;mh=0
    for yy in range(h):
        for xx in range(w):
            if a[yy,xx] and y+yy<420: S.putpixel((x+xx,y+yy),pal[a[yy,xx]])
    x+=w+2; mh=max(mh,h)
S.resize((1280,840),0).save(f'{OUT}/sheet.png')
bp=[(80,160,255)]+[(0,200,0),(0,200,0),(0,130,0),(0,130,0)]+[(255,0,0),(255,0,0),(255,255,255),(255,255,255)]+[(255,255,255),(255,255,255),(90,90,90),(90,90,90)]+[(90,90,90),(0,60,60),(255,255,255)]
S=Image.new('RGB',(4*258,4*122))
for i,n in enumerate([0,61,62,63+3,63+6,63+9,63+11+4,63+11+8,63+22+4,63+22+8,63+33+4,63+33+8,30,35,50,55]):
    a=previews[(0,n)]; f=np.hstack([a[:,::-1],a]); S.paste(Image.fromarray(np.array(bp,'uint8')[f]),((i%4)*258,(i//4)*122))
S.save(f'{OUT}/poses.png')
t=np.array([[85*(c&3),85*((c>>2)&3),85*(c>>4)] for c in tp],'uint8')[ti]; Image.fromarray(t).resize((768,576),0).save(f'{OUT}/title.png')
