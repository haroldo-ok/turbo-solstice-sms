"""Small polygon renderer for the game's invented cars. Every sprite is a real perspective view of a
3-D model turned around its own axis, so a steering car shows its flank instead of leaning over."""
import math
import numpy as np
from PIL import Image, ImageDraw
BLK,DG,LG,WH,DR,RD,YE,BL,DB,SA,SB,SC,OR=range(1,14)
RAMP={'red':(RD,RD,DR),'blue':(BL,BL,DB),'yellow':(YE,YE,OR),'white':(WH,WH,LG),'orange':(OR,OR,DR),'black':(DG,DG,BLK),'silver':(LG,LG,DG),'navy':(DB,DB,BLK),'maroon':(DR,DR,BLK)}
SS=16
def model(col='red',roof=None,w=1.8,l=3.5,h=1.14,deck=.80,hood=.62,cab=(.4,2.3),rf=(.85,1.6),cw=.74,rw=.56,lights='bar',spoiler=0,stripe=None,wheel=.34,box=None,plate=YE,win=None,belt=None):
    """x right, y up, z forward (0 = tail). returns [(points, colour)]"""
    F=[]; t,r,s=RAMP[col]; rt,rr,rs=RAMP[roof or col]; W=w/2
    glass=win or (BLK if col in('blue','navy') else DB)
    def q(p,c): F.append((p,c))
    # shadow and wheels
    q([(-W-.04,.02,-.02),(W+.04,.02,-.02),(W+.04,.02,l),(-W-.04,.02,l)],BLK)
    for z in (.62,l-.8):
        for sx in (-1,1):
            x0=sx*(W+.02); x1=sx*(W-.32); a=wheel
            pts=[(z+a*math.cos(i*math.pi/6),a+a*math.sin(i*math.pi/6)) for i in range(12)]
            q([(x0,y,zz) for zz,y in pts],BLK)
            q([(x0*1.005,a+.18*math.sin(i*math.pi/4),z+.18*math.cos(i*math.pi/4)) for i in range(8)],LG)
            q([(x0,0,z-a),(x1,0,z-a),(x1,2*a,z-a*.4),(x0,2*a,z-a*.4)],BLK)
    # lower body
    b=.24; m=deck-.24
    q([(-W,b,0),(W,b,0),(W,m,-.04),(-W,m,-.04)],s); q([(-W,m,-.04),(W,m,-.04),(W*.95,deck,.06),(-W*.95,deck,.06)],r); hl={'white':LG,'silver':WH,'yellow':WH,'black':LG,'navy':BL,'maroon':RD}.get(col,WH); q([(-W*.95,deck-.05,-.03),(W*.95,deck-.05,-.03),(W*.95,deck+.03,.05),(-W*.95,deck+.03,.05)],hl)
    for sx in (-1,1):
        X=sx*W; q([(X,b,0),(X,b,l-.1),(X,hood-.16,l),(X,m,cab[1]),(X,m,-.04)],s)
        X2=sx*W*.95; q([(X,m,-.04),(X,m,cab[1]),(X,hood-.16,l),(X2,hood,l-.3),(X2,deck,cab[1]),(X2,deck,.06)],r if col not in('red','maroon') else s)
    q([(-W*.95,deck,.06),(W*.95,deck,.06),(W*.95,deck,cab[0]+.1),(-W*.95,deck,cab[0]+.1)],t)
    q([(-W*.95,deck,cab[0]),(W*.95,deck,cab[0]),(W*.95,deck,cab[1]),(-W*.95,deck,cab[1])],t)
    q([(-W*.95,deck,cab[1]),(W*.95,deck,cab[1]),(W*.95,hood,l-.3),(-W*.95,hood,l-.3)],t)
    if belt: 
        for sx in(-1,1): X=sx*(W+.01); q([(X,m-.12,-.04),(X,m-.12,cab[1]),(X,m,cab[1]),(X,m,-.04)],belt)
    # cabin
    c0,c1=cab; r0,r1=rf
    q([(-cw,deck,c0),(cw,deck,c0),(rw,h,r0),(-rw,h,r0)],rr)
    q([(-cw*.88,deck+.03,c0+.03-.02),(cw*.88,deck+.03,c0+.01),(rw*.9,h-.05,r0-.06),(-rw*.9,h-.05,r0-.06)],glass)
    if glass==DB: q([(-cw*.8,deck+.05,c0),(-cw*.3,deck+.05,c0),(-rw*.1,h-.06,r0-.08),(-rw*.7,h-.06,r0-.08)],BL)
    for sx in (-1,1):
        q([(sx*cw,deck,c0),(sx*cw,deck,c1),(sx*rw,h,r1),(sx*rw,h,r0)],rs)
        q([(sx*(cw-.01),deck+.05,c0+.35),(sx*(cw-.01),deck+.05,c1-.25),(sx*(rw+.02),h-.05,r1-.02),(sx*(rw+.02),h-.05,r0+.12)],glass)
    q([(-rw,h,r0),(rw,h,r0),(rw,h,r1),(-rw,h,r1)],rt); q([(-cw,deck,c1),(cw,deck,c1),(rw,h,r1),(-rw,h,r1)],glass)
    if box:   # cargo body: (z0,z1,top,colour)
        z0,z1,top,bc=box; bt,br,bs=RAMP[bc]; X=W*.98
        q([(-X,.55,z0),(X,.55,z0),(X,top,z0),(-X,top,z0)],br); q([(-X,top,z0),(X,top,z0),(X,top,z1),(-X,top,z1)],bt)
        for sx in(-1,1): q([(sx*X,.55,z0),(sx*X,.55,z1),(sx*X,top,z1),(sx*X,top,z0)],bs)
        q([(-.03,.6,z0-.01),(.03,.6,z0-.01),(.03,top-.08,z0-.01),(-.03,top-.08,z0-.01)],bs)
        for sx in(-1,1): q([(sx*(X-.12),top-.22,z0-.01),(sx*.12,top-.22,z0-.01),(sx*.12,top-.12,z0-.01),(sx*(X-.12),top-.12,z0-.01)],bs)
    # tail
    e=-.06; y0=b+.12;y1=m-.02
    q([(-W*.92,y0,e),(W*.92,y0,e),(W*.92,y1,e),(-W*.92,y1,e)],BLK); e-=.01
    def rect(x0,x1,a,c,col_): q([(x0,a,e),(x1,a,e),(x1,c,e),(x0,c,e)],col_)
    A=y0+.04;B=y1-.03
    if lights=='bar': rect(-W*.88,W*.88,A+.02,B-.02,RD)
    elif lights=='twin':
        for sx in(-1,1):
            for u in(.74,.46): q([(sx*W*u+.13*math.cos(i*math.pi/4),(A+B)/2+.12*math.sin(i*math.pi/4),e) for i in range(8)],RD)
    elif lights=='block':
        for sx in(-1,1): q([(sx*W*.88,A,e),(sx*W*.48,A,e),(sx*W*.48,B,e),(sx*W*.88,B,e)],RD); q([(sx*W*.48,A,e),(sx*W*.36,A,e),(sx*W*.36,B,e),(sx*W*.48,B,e)],OR)
    elif lights=='tall':
        for sx in(-1,1): q([(sx*W*.95,A,e),(sx*W*.74,A,e),(sx*W*.74,deck+.02,e),(sx*W*.95,deck+.02,e)],RD)
    e-=.01; rect(-.24,.24,A,B,plate)
    rect(-W*.6,-W*.36,b-.04,b+.08,LG); rect(W*.36,W*.6,b-.04,b+.08,LG)
    if stripe:
        for z0,z1,ya,yb in ((.06,c0,deck,deck),(c1,l-.3,deck,hood)): q([(-.2,ya+.012,z0),(.2,ya+.012,z0),(.2,yb+.012,z1),(-.2,yb+.012,z1)],stripe)
        q([(-.2,h+.012,r0),(.2,h+.012,r0),(.2,h+.012,r1),(-.2,h+.012,r1)],stripe)
        q([(-.2,m,-.05),(.2,m,-.05),(.2,deck+.01,.05),(-.2,deck+.01,.05)],stripe)
    if spoiler:
        y=deck+.26*spoiler
        q([(-W*.96,y,-.02),(W*.96,y,-.02),(W*.96,y+.02,.34),(-W*.96,y+.02,.34)],t); q([(-W*.96,y-.08,-.02),(W*.96,y-.08,-.02),(W*.96,y,-.02),(-W*.96,y,-.02)],s)
        for sx in(-1,1): q([(sx*W*.72,deck,.1),(sx*W*.62,deck,.1),(sx*W*.62,y-.05,.1),(sx*W*.72,y-.05,.1)],BLK)
    return F,l
CAM=(1.75,8.0)            # height, distance behind the axis of rotation
def bbox(mod,yaws):
    F,l=mod; W0=0;lo=9;hi=-9
    for yaw in yaws:
        a=math.radians(yaw); ca,sa=math.cos(a),math.sin(a); X=[];Y=[]
        for pts,c in F:
            for x,y,z in pts:
                z-=l*.42; Z=-x*sa+z*ca+CAM[1]; X.append((x*ca+z*sa)/Z*CAM[1]); Y.append((y-CAM[0])/Z*CAM[1])
        W0=max(W0,max(X)-min(X)); lo=min(lo,min(Y)); hi=max(hi,max(Y))
    return W0,hi-lo
def fit(mod,yaws,fw,fh,vmin=.8):
    """largest scale at which every pose fits its frame, and the vertical squash still needed"""
    w,h=bbox(mod,yaws); ppm=(fw-.3)/w; vs=min(1.0,(fh-.3)/(h*ppm))
    if vs<vmin: ppm*=vs/vmin; vs=vmin
    return ppm,vs
def render(mod,yaw,ppm,fw,fh,vs=1.0):
    """yaw in degrees, positive = nose to the right. ppm = pixels per metre at the axis. bottom, centred on the outline"""
    F,l=mod; W=fw*SS;H=fh*SS
    zb=np.full((H,W),1e9); im=np.zeros((H,W),int)
    a=math.radians(yaw); ca,sa=math.cos(a),math.sin(a); pz=l*.42
    f=CAM[1]*ppm*SS
    def pr(p):
        x,y,z=p; z-=pz; X=x*ca+z*sa; Z=-x*sa+z*ca+CAM[1]; Y=y-CAM[0]
        return X/Z*f+W/2-ox, Y/Z*f*vs, Z
    ox=0; A=[pr(p) for pts,c in F for p in pts]; low=min(p[1] for p in A); ox=(max(p[0] for p in A)+min(p[0] for p in A))/2-W/2
    def sy(v): return (H-1)-(v-low)
    for pts,c in F:
        P=[pr(p) for p in pts]
        for i in range(1,len(P)-1):
            (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=P[0],P[i],P[i+1]; y0,y1,y2=sy(y0),sy(y1),sy(y2)
            d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
            if abs(d)<1e-6: continue
            X0,X1=max(0,int(min(x0,x1,x2))),min(W-1,int(max(x0,x1,x2))+1); Y0,Y1=max(0,int(min(y0,y1,y2))),min(H-1,int(max(y0,y1,y2))+1)
            if X1<X0 or Y1<Y0: continue
            xx,yy=np.meshgrid(np.arange(X0,X1+1)+.5,np.arange(Y0,Y1+1)+.5)
            u=((xx-x0)*(y2-y0)-(x2-x0)*(yy-y0))/d; v=((x1-x0)*(yy-y0)-(xx-x0)*(y1-y0))/d
            iz=1/z0+u*(1/z1-1/z0)+v*(1/z2-1/z0); zz=1/np.maximum(iz,1e-9)
            k=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(zz<zb[Y0:Y1+1,X0:X1+1]-1e-4)
            zb[Y0:Y1+1,X0:X1+1][k]=zz[k]; im[Y0:Y1+1,X0:X1+1][k]=c
    return im
def down(im,fw,fh):
    o=np.zeros((fh,fw),int); H,W=im.shape; b=H//fh
    for y in range(fh):
        for x in range(fw):
            n=np.bincount(im[y*b:y*b+b,x*b:x*b+b].ravel(),minlength=16).astype(float)
            if n[0]*2>b*b: continue
            n[0]=0; n[BLK]*=.75; n[WH]*=1.2; n[RD]*=1.15; n[YE]*=1.1; o[y,x]=n.argmax()
    return o
PLAYER=[dict(col='red',lights='twin',h=1.1),
 dict(col='blue',spoiler=1,lights='bar',h=1.08,stripe=WH),
 dict(col='yellow',lights='block',h=1.02,cab=(.5,2.4),rf=(1.05,1.6),deck=.76),
 dict(col='white',lights='tall',h=1.36,cab=(.1,2.7),rf=(.5,2.0),rw=.64,deck=.86,hood=.8,l=3.3,stripe=BL),
 dict(col='orange',lights='bar',spoiler=1.2,h=1.04,stripe=BLK,cab=(.5,2.6),rf=(1.1,1.7)),
 dict(col='black',lights='bar',h=1.06,spoiler=.7,win=DB,belt=RD),
 dict(col='silver',lights='twin',h=1.1,stripe=RD,spoiler=.6),
 dict(col='navy',lights='tall',h=1.42,cab=(.1,2.3),rf=(.4,1.8),rw=.66,deck=.9,hood=.84,l=3.4,roof='white',win=BL),
 dict(col='maroon',lights='block',h=1.0,spoiler=1.1,cab=(.5,2.3),rf=(1.0,1.5),deck=.74,stripe=YE),
 dict(col='yellow',roof='black',lights='bar',h=.98,spoiler=1.3,cab=(.6,2.2),rf=(1.0,1.5),deck=.72,belt=RD,win=BLK)]
# rivals: tall ones fill 32x32 when close, low ones 32x16
TALL=[dict(col='white',h=1.3,box=(-.02,2.5,1.85,'silver'),cab=(2.4,3.0),rf=(2.5,2.8),l=3.6,lights='tall',plate=WH),            # box truck
 dict(col='red',h=1.62,cab=(.02,2.6),rf=(.2,2.1),rw=.7,cw=.82,deck=.92,hood=.9,lights='tall',l=3.4,roof='white'),              # van
 dict(col='navy',h=1.55,cab=(.05,2.9),rf=(.3,2.2),rw=.68,cw=.8,deck=.95,hood=.9,lights='block',win=BL,wheel=.4),              # off-roader
 dict(col='yellow',h=1.4,cab=(1.3,2.5),rf=(1.5,2.1),rw=.66,cw=.8,deck=.9,hood=.86,lights='tall',wheel=.42,stripe=BLK)]        # pick-up
LOW=[dict(col='blue',lights='twin'),dict(col='yellow',lights='bar',spoiler=.9),dict(col='white',lights='block',stripe=RD),
 dict(col='orange',lights='twin',stripe=WH),dict(col='black',lights='bar',belt=LG),dict(col='red',lights='block',roof='white'),
 dict(col='silver',lights='bar',spoiler=.8,belt=RD),dict(col='maroon',lights='twin',stripe=YE)]
PY=(-17,-8.5,0,8.5,17); RY=(-11,0,11)
def frames(M,yaws,fw,fh,vmin=.8):
    m=model(**M); ppm,vs=fit(m,yaws,fw,fh,vmin); return [down(render(m,y,ppm,fw,fh,vs),fw,fh) for y in yaws]
def own(i): return frames(PLAYER[i],PY,40,32)
def spin(i):   # the rest of a full turn, 45 degrees apart; long sides are drawn a little smaller to fit
    m=model(**PLAYER[i]); o=[]
    for y in (45,90,135,180,225,270,315):
        ppm,vs=fit(m,(y,),40,32); ppm=min(ppm,fit(m,PY,40,32)[0]); o.append(down(render(m,y,ppm,40,32,vs),40,32))
    return o
def front(M):  # oncoming traffic, headlights on
    F,l=model(**M); W=.9
    for x in (-.62,.62): F.append(([(x-.2,.42,l+.02),(x+.2,.42,l+.02),(x+.2,.6,l+.02),(x-.2,.6,l+.02)],YE)); F.append(([(x-.1,.46,l+.03),(x+.1,.46,l+.03),(x+.1,.57,l+.03),(x-.1,.57,l+.03)],WH))
    F.append(([(-.35,.3,l+.02),(.35,.3,l+.02),(.35,.4,l+.02),(-.35,.4,l+.02)],BLK)); F.append(([(-W,.24,l),(W,.24,l),(W,.46,l),(-W,.46,l)],RAMP[M['col']][1]))
    m=(F,l); Y=(169,180,191); z=[]
    for fw in (16,24,32):
        ppm,vs=fit(m,Y,fw,16,.72); z.append([down(render(m,y,ppm,fw,16,vs),fw,16) for y in Y])
    return [list(q) for q in zip(*z)]
def own2(i): return frames(PLAYER[i],PY,32,16,.72)          # split screen
def rival(M,tall):
    a=frames(M,RY,16,16,.75); b=frames(M,RY,24,16,.75 if tall else .85); c=frames(M,RY,32,32 if tall else 16,.7)
    return [list(q) for q in zip(a,b,c)]
def far():
    a=np.zeros((16,8),int); a[10,2:6]=DB; a[11,1:7]=LG; a[12,0:8]=DG; a[13,0:8]=[RD,RD,BLK,YE,YE,BLK,RD,RD]; a[14,0:8]=BLK; a[15,1:3]=BLK; a[15,5:7]=BLK; return a
if __name__=='__main__':
    pal=[(90,130,90)]+[tuple(85*c for c in q) for q in [(0,0,0),(1,1,1),(2,2,2),(3,3,3),(2,0,0),(3,0,0),(3,3,0),(0,1,3),(0,0,2),(0,3,1),(0,1,0),(2,1,0),(3,2,0)]]
    S=np.zeros((230,420),int); 
    for i in range(6):
        for j,a in enumerate(own(i)): S[i*32:i*32+32,j*42:j*42+40]=a
    y=0
    for L,t in ((TALL,1),(LOW,0)):
        for n,M in enumerate(L):
            x=212 if t or n%2==0 else 318
            for r in rival(M,t):
                for a in r[::-1][:3 if t and x<240 else 1]:
                    h=a.shape[0]; S[y+(32 if t else 16)-h:y+(32 if t else 16),x:x+a.shape[1]]=a; x+=a.shape[1]+1
            if t: y+=33
            elif n%2: y+=17
    im=np.array(pal,'uint8')[S]; Image.fromarray(im).resize((1260,690),0).save('build/cars.png')
    q=np.zeros((100,170),int)
    for i in range(6):
        for j,a in enumerate(own2(i)): q[i*16:i*16+16,j*34:j*34+32]=a
    Image.fromarray(np.array(pal,'uint8')[q]).resize((680,400),0).save('build/cars2.png')
