"""Box art and printed manual. Everything is drawn here: the game's own 3-D cars and letterforms, plus screenshots from build/look."""
import sys,math,re; sys.path.insert(0,'tools'); import car3d
import numpy as np
from PIL import Image,ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor as C
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for n,f in (('B','barlow-400'),('BB','barlow-700'),('N','barlow-condensed-600'),('H','barlow-condensed-800')): pdfmetrics.registerFont(TTFont(n,f'build/fonts/{f}.ttf'))
INK='#1d1230';SUN='#ffc531';HOT='#ff5a36';SEA='#1f6fa8';PAPER='#fff8ea';TEAL='#17b3a3'
src=open('tools/gen.py').read(); G={}
for l in re.search(r"raw='''(.*?)'''",src,re.S)[1].strip('\n').split('\n'):
    k,*r=l.split(' ')
    if len(r)==7: G[k]=r
COL={1:(24,16,34),2:(86,84,98),3:(178,180,196),4:(250,248,240),5:(150,22,30),6:(226,38,40),7:(255,204,60),8:(48,120,214),9:(28,54,120),10:(60,200,150),11:(20,100,60),12:(150,90,40),13:(255,138,38)}
def car(i,yaw,px,extra=None):
    """anti-aliased picture of a car, px wide"""
    fw=100; m=car3d.model(**(extra or car3d.PLAYER[i])); ppm,vs=car3d.fit(m,(yaw,),fw,70)
    im=car3d.render(m,yaw,ppm,fw,70,1.0); a=np.zeros(im.shape+(4,),'uint8')
    for k,c in COL.items(): a[im==k]=c+(255,)
    r=Image.fromarray(a); r=r.crop(r.getbbox()); return r.resize((px,px*r.height//r.width),Image.LANCZOS)
def word(d,t,x,y,s,grad,edge,lean=.25):
    """slanted block letters from the game's font"""
    for pas in (0,1):
        X0=x
        for ch in t:
            for r,row in enumerate(G[ch]):
                for q,v in enumerate(row):
                    if v!='#': continue
                    e=s*.16 if pas==0 else 0
                    def P(a,b): return (X0+a*s+(7-b)*s*lean,y+b*s)
                    p=[P(q,r),P(q+1,r),P(q+1,r+1),P(q,r+1)]
                    if pas==0: p=[(p[0][0]-e,p[0][1]-e),(p[1][0]+e*2.4,p[1][1]-e),(p[2][0]+e*2.4,p[2][1]+e*2.4),(p[3][0]-e,p[3][1]+e*2.4)]; d.polygon(p,fill=edge)
                    else:
                        d.polygon([(a,b+(1 if k>1 else 0)) for k,(a,b) in enumerate(p)],fill=grad[r])
            X0+=6*s
def wlen(t,s): return (6*len(t)-1)*s+7*s*.25
def mix(a,b,f): return tuple(int(a[i]+(b[i]-a[i])*f) for i in range(3))
def hx(s): return tuple(int(s[i:i+2],16) for i in (1,3,5))
def scene(W,H,hz,big=True):
    """evening coast road, hz = horizon as a fraction of the height"""
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im); Y=int(H*hz)
    st=[(0,'#2a1650'),(.35,'#7a1f6b'),(.65,'#e2414f'),(.88,'#ff9a3c'),(1,'#ffd766')]
    for y in range(Y+1):
        f=y/Y
        for (a,c),(b,e) in zip(st,st[1:]):
            if a<=f<=b: d.line([(0,y),(W,y)],fill=mix(hx(c),hx(e),(f-a)/(b-a))); break
    R=W*.33; cx=W*.40; cy=Y-R*.42
    sun=Image.new('L',(W,H),0); sd=ImageDraw.Draw(sun); sd.ellipse([cx-R,cy-R,cx+R,cy+R],fill=255)
    for i in range(7): y=cy+R*(.02+i*.135); sd.rectangle([0,y,W,y+R*(.018+.012*i)],fill=0)
    sg=Image.new('RGB',(1,H)); 
    for y in range(H): f=min(1,max(0,(y-cy+R)/(1.6*R))); sg.putpixel((0,y),mix((255,244,170),(255,120,60),f))
    im.paste(sg.resize((W,H)),(0,0),sun); d=ImageDraw.Draw(im)
    def ridge(col,base,amp,seed,x0=0,x1=1):
        r=np.random.RandomState(seed); p=[(W*x0,Y)]; n=9
        for i in range(n+1): p.append((W*(x0+(x1-x0)*i/n),Y-H*(base+amp*r.rand()*(i%2*1.0+.15))))
        d.polygon(p+[(W*x1,Y)],fill=col)
    ridge('#5a1c58',.012,.055,4,.52,1.05); ridge('#3a1547',.006,.035,9,.68,1.05); ridge('#5a1c58',.004,.035,7,-.05,.2)
    for y in range(Y,H): d.line([(0,y),(W,y)],fill=mix(hx('#f0803c'),hx('#123a6e'),min(1,((y-Y)/(H-Y))**.5*1.5)))
    r=np.random.RandomState(2)
    for i in range(170):
        f=r.rand()**2; y=Y+3+f*(H-Y)*.55; w=W*(.01+.07*f)*(.4+r.rand()); x=cx+(r.rand()-.5)*W*(.55+f*.9); d.line([(x-w,y),(x+w,y)],fill=(255,206,120) if i%3 else (255,150,90),width=max(1,int(H*.0012+f*H*.004)))
    # land on the right, road sweeping in from the horizon
    def rd(f): return W*(.60+.34*(1-f)**2.2*0+.0)+W*(.22*(1-f)**3)-W*.10*f*f, W*(.006+.60*f**1.15)
    N=H-Y
    for y in range(N):
        f=(y+1)/N; c,w=rd(f); z=1/(f+.012); s=int(z*3.1+.0)%2
        yy=Y+y; d.line([(c-w*1.42,yy),(W,yy)],fill=hx('#d9853f') if s else hx('#c87236'))
        k=w*.085; d.line([(c-w-k,yy),(c+w+k,yy)],fill=(250,246,236) if int(z*5)%2 else (222,48,44)); d.line([(c-w,yy),(c+w,yy)],fill=mix((112,84,110),(52,46,66),f))
        if int(z*2.4)%2==0:
            for u in (-.34,.34): d.line([(c+w*u-w*.014,yy),(c+w*u+w*.014,yy)],fill=(250,240,220))
    def palm(f,side,h):
        c,w=rd(f); x=c+side*w*1.28; y=Y+f*N; hh=h*H*(f+.03); k=hx('#24102f'); t=(x+hh*.12*side,y-hh)
        for q in range(12): a=q/12; d.line([(x+hh*.12*side*a**2,y-hh*a),(x+hh*.12*side*((q+1)/12)**2,y-hh*(q+1)/12)],fill=k,width=max(2,int(hh*.05*(1.3-a*.6))))
        for a in (-165,-140,-105,-75,-40,-15,10,170):
            L=hh*.46; r_=math.radians(a); pts=[]
            for q in range(9): u=q/8; pts.append((t[0]+math.cos(r_)*L*u,t[1]+math.sin(r_)*L*u*.8+L*.75*u*u))
            up=[(px,py-hh*.055*math.sin(math.pi*min(1,i/8+.1))) for i,(px,py) in enumerate(pts)]; d.polygon(pts+up[::-1],fill=k)
    for f,s,h in ((.03,1,.9),(.06,1,.95),(.11,1,1.0),(.2,1,1.05),(.36,1,1.05)): palm(f,s,h)
    if big:
        for (i,f,u,yaw,sc) in ((9,.10,.25,10,1),(1,.22,-.38,7,1)):
            c,w=rd(f); p=car(i,yaw,int(w*.66)); im.paste(p,(int(c+u*w-p.width/2),int(Y+f*N-p.height)),p)
    return im,rd,Y,N
YG=[(255,250,200),(255,238,140),(255,222,90),(255,200,50),(255,170,40),(255,138,36),(250,104,36)]
WG=[(255,255,255),(236,250,255),(204,240,255),(160,224,252),(110,200,244),(64,170,230),(36,136,208)]
def logo(im,cx,y,s):
    d=ImageDraw.Draw(im); a=wlen('TURBO',s*1.2); word(d,'TURBO',cx-a/2,y,s*1.2,WG,(30,14,52)); b=wlen('SOLSTICE',s); word(d,'SOLSTICE',cx-b/2,y+s*9.6,s,YG,(30,14,52)); return y+s*17
def front(W=1488*2,H=2126*2):
    im,rd,Y,N=scene(W,H,.50); c=car(0,-24,int(W*.66)); x,y=int(W*.30),int(H*.90-c.height)
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse([x+c.width*.02,y+c.height*.86,x+c.width*.98,y+c.height*1.04],fill=150); im.paste((26,16,36),(0,0),sh); im.paste(c,(x,y),c)
    logo(im,W/2,int(H*.045),W/54); return im.resize((W//2,H//2),Image.LANCZOS)
SH='build/look/'
def shot(n): return Image.open(SH+n+'.ppm').convert('RGB').crop((8,0,256,192)).resize((992,768),0)
def pic(c,im,x,y,w,h=None):
    h=h or w*im.height/im.width; c.drawImage(ImageReader(im),x,y,w,h,mask='auto'); return h
def wrap(t,f,s,w):
    o=[];l=''
    for q in t.split():
        if pdfmetrics.stringWidth((l+' '+q).strip(),f,s)>w: o.append(l); l=q
        else: l=(l+' '+q).strip()
    return o+[l]
def para(c,t,x,y,w,f='B',s=11,ld=1.36,col=INK):
    c.setFillColor(C(col)); c.setFont(f,s)
    for l in wrap(t,f,s,w): c.drawString(x,y,l); y-=s*ld
    return y
def wrapcover(fn,F):
    fw,sp,fh,m=126*mm,22*mm,180*mm,8*mm; W=2*fw+sp; c=canvas.Canvas(fn,pagesize=(W+2*m,fh+2*m)); c.setTitle('Turbo Solstice - box cover'); c.translate(m,m)
    c.setFillColor(C(INK)); c.rect(0,0,fw+sp,fh,0,1); pic(c,F,fw+sp,0,fw,fh)
    # back
    c.setFillColor(C(SUN)); c.setFont('H',25); c.drawString(10*mm,fh-19*mm,'Chase the sun around the world.')
    y=para(c,'Eight islands, thirty-two roads, one very long day. Start last on the grid, slip through the pack, and keep one eye on the fuel gauge.',10*mm,fh-27*mm,fw-20*mm,s=10.5,col=PAPER)
    g=4*mm; w=(fw-20*mm-g)/2; h=w*768/992; yy=y-h-1*mm
    for k,(n,t) in enumerate((('lmk26_1','A landmark on every island'),('dvl1','Safe side, or boost side?'),('g020','Two players, split screen'),('lmk18_1','Rain, snow, dust and neon nights'))):
        x=10*mm+(k%2)*(w+g); y0=yy-(k//2)*(h+8*mm); pic(c,shot(n),x,y0,w); c.setFillColor(C(SUN)); c.setFont('N',9.5); c.drawString(x,y0-3.8*mm,t)
    y=yy-(h+8*mm)-12*mm
    c.setFont('N',11); c.setFillColor(C(PAPER))
    for k,t in enumerate(('Ten cars, eight to be won in duels','Rivals who remember being bumped','Time trials against your own ghost','Head to head, first to three','Build and share your own courses','Easy, normal and hard')): c.setFillColor(C(HOT)); X=10*mm+(k%2)*(w+g); YY=y-(k//2)*5.6*mm; c.rect(X,YY+.4,2.2*mm,2.2*mm,0,1); c.setFillColor(C(PAPER)); c.drawString(X+4*mm,YY,t)
    c.setFillColor(C('#b9a9d0')); c.setFont('B',7); c.drawString(10*mm,8*mm,'For 1 or 2 players. 1-megabyte cartridge image with battery save. An independent homebrew game,'); c.drawString(10*mm,5*mm,'not made, licensed or endorsed by any console maker.')
    # spine
    s=Image.new('RGB',(int(fh/mm*12),int(sp/mm*12)),hx(INK)); d=ImageDraw.Draw(s); hh=s.height; u=hh/14; word(d,'TURBO',70,hh/2-3.5*u,u,WG,(30,14,52)); word(d,'SOLSTICE',70+wlen('TURBO',u)+5*u,hh/2-3.5*u,u,YG,(30,14,52)); p=car(0,-24,int(hh*1.25)); s.paste(p,(s.width-p.width-60,(hh-p.height)//2),p)
    c.saveState(); c.translate(fw+sp,fh); c.rotate(-90); c.drawImage(ImageReader(s),0,-sp,fh,sp); c.restoreState()
    # crop marks
    c.setStrokeColor(C('#000000')); c.setLineWidth(.4)
    for x in (0,fw,fw+sp,W): c.line(x,-6*mm,x,-2*mm); c.line(x,fh+2*mm,x,fh+6*mm)
    for y in (0,fh): c.line(-6*mm,y,-2*mm,y); c.line(W+2*mm,y,W+6*mm,y)
    c.save()
PW,PH=148*mm,210*mm; M=13*mm
def manual(fn,F):
    c=canvas.Canvas(fn,pagesize=(PW,PH)); c.setTitle('Turbo Solstice - manual'); n=[1]; T=PW-2*M
    def head(t):
        c.setFillColor(C(PAPER)); c.rect(0,0,PW,PH,0,1); c.setFillColor(C(HOT)); c.rect(0,PH-5*mm,PW,5*mm,0,1); c.setFillColor(C(SUN)); c.rect(0,PH-7*mm,PW,2*mm,0,1)
        c.setFillColor(C(INK)); c.setFont('H',27); c.drawString(M,PH-21*mm,t); c.setFont('N',9); c.drawCentredString(PW/2,7*mm,str(n[0])); return PH-30*mm
    def sub(t,y): c.setFillColor(C('#c93a1c')); c.setFont('H',16); c.drawString(M,y-1*mm,t); return y-7*mm
    def end(): c.showPage(); n[0]+=1
    def rows(R,y,a,s=11,gap=3):
        for k,v in R: c.setFillColor(C(INK)); c.setFont('BB',s); c.drawString(M,y,k); y=para(c,v,M+a,y,T-a,s=s)-gap
        return y
    # 1 cover
    f=F.height*PW/F.width; c.drawImage(ImageReader(F),0,(PH-f)/2,PW,f); c.setFillColor(C(INK)); c.rect(-9,-9,PW+18,14*mm+9,0,1); c.setFillColor(C(SUN)); c.setFont('H',15); c.drawCentredString(PW/2,5*mm,"Driver's manual"); end()
    # 2
    y=head('Welcome to the longest day'); y=para(c,'Once a year the sun hangs over the islands and refuses to go down. The drivers race it all the way round the world: eight islands, four roads on each, from the beach at Sunreef to the grey plains of Moonflats.',M,y,T,s=11.5)
    y=para(c,'You begin at the back of the grid in a Kestrel, with a full tank and three bottles of nitro. Everything else has to be won.',M,y-2*mm,T,s=10.5); w=T; p=shot('m0'); h=pic(c,p,M,y-3*mm-T*.62*768/992,T*.62); y=y-3*mm-h-9*mm
    y=sub('In this manual',y)
    for a,b in (('Driving',3),('On the road',4),('Rivals',5),('World Tour',6),('The islands',7),('The cars',8),('Other ways to play',9),('Your own courses',10),('Options and saving',11)): c.setFont('B',11); c.setFillColor(C(INK)); c.drawString(M,y,a); c.drawRightString(M+T*.6,y,str(b)); c.setStrokeColor(C('#c9b99a')); c.setDash(1,2); c.line(M+pdfmetrics.stringWidth(a,'B',11)+5,y+1,M+T*.6-12,y+1); c.setDash(); y-=6*mm
    end()
    # 3
    y=head('Driving'); y=rows((('Button 1','Accelerate. In menus: choose.'),('Button 2','Fire one bottle of nitro. In menus: go back.'),('Left, right','Steer.'),('Down','Brake. With manual gears it also changes down.'),('Up','Changes up, with manual gears.'),('Pause','Stops the race. Hold buttons 1 and 2 together while paused to give up.')),y,30*mm)
    y=sub('The screen',y-3*mm); h=pic(c,shot('lmk2_2'),M,y-T*.56*768/992,T*.56); yy=y-3*mm; x=M+T*.6
    for a,b in (('Top row','place, lap, time, speed'),('F bar','fuel left'),('Bottles','nitro left'),('Token','tokens picked up')): c.setFont('BB',11); c.setFillColor(C(INK)); c.drawString(x,yy,a); yy=para(c,b,x,yy-4.8*mm,T*.4)-2*mm
    y=y-h-9*mm; y=sub('Bends',y); y=para(c,'A bend pushes the car outwards, and harder the faster you go. Steer in early. If the tyres squeal, lift off the accelerator for a moment. Running wide puts you on the grass, where the car slows to a crawl.',M,y,T); end()
    # 4
    y=head('On the road'); y=rows((('Red can','Fuel. Run dry and the race is over.'),('Blue bottle','One more nitro, up to five.'),('Yellow token','One point each. Take every one in a race for ten extra points.'),('Slicks','Oil, ice or mud. They throw the car sideways.'),('Obstacles','Hit one fast and the car spins right round.')),y,30*mm)
    y=sub('Divided roads',y-2*mm); w=T*.48; h=pic(c,shot('dvl1'),M,y-w*768/992+3*mm,w); para(c,'On seven roads a line of posts splits the track. One side is calm and has tokens. The other has yellow arrows that shoot you forward, and obstacles between them. Pick a side before the first post: brushing the posts costs speed.',M+w+4*mm,y,T-w-4*mm); y=y-max(h,42*mm)-7*mm
    y=sub('Jumps and tunnels',y); y=para(c,'Crest a hill quickly and the car leaves the ground. You cannot steer in the air, but slicks and obstacles pass underneath. In a tunnel the walls keep you on the road and take some speed for it.',M,y,T); end()
    # 5
    y=head('Rivals'); y=sub('Slipstream',y); y=para(c,'Tuck in close behind another car and it pulls you along faster than you could go alone. Swing out at the last moment and use the extra speed to pass. In split screen this works for player 1 only.',M,y,T)
    y=sub('Grudges',y-3*mm); y=para(c,'Five of the drivers have names: Rook, Mira, Duke, Sable and Otto. Bump one and they remember. An angry driver comes looking for you, and stays angry for the rest of the cup. The standings show who is.',M,y,T)
    y=sub('Ramming',y-3*mm); y=para(c,'With nitro lit you can knock a named driver out of your way. It costs you a quarter of your speed, and they will not forget it. Without nitro, running hard into the back of anyone spins you instead.',M,y,T)
    pic(c,shot('spin1'),M,y-3*mm-T*.7*768/992,T*.7); end()
    # 6
    y=head('World Tour'); y=para(c,'Each island is a cup of four races. Finish fifth or better to go on to the next one; otherwise try again or leave the cup. Points from all four decide the trophy.',M,y,T)
    y=sub('Upgrades',y-3*mm); y=para(c,'The first time you win any trophy on an island, choose an upgrade: top speed, power, grip, tank or nitro. Each can be raised four times, and upgrades count for every car.',M,y,T)
    y=sub('The duel',y-3*mm); y=para(c,'After the cup, the island champion challenges you, one on one. Win and the car is yours. Lose and you can try again whenever you like.',M,y,T)
    y=sub('Bonus goals',y-3*mm); y=para(c,'Playing alone, every race has three goals: no crashes, every token, and beating the target time. They do not have to be done in the same run. Every 24 goals earn another upgrade.',M,y,T)
    y=sub('Mirror Tour',y-3*mm); y=para(c,'Win all eight cups and the whole tour opens again the other way round, with faster rivals.',M,y,T)
    y=sub('Trophy room',y-3*mm); y=para(c,'On the main menu. It shows your cups, the cars you have won, medals, goals and upgrades.',M,y,T); end()
    # 7
    y=head('The islands'); L=(('Sunreef','Beaches and harbours. A gentle start.','lmk2_1'),('Copper Mesa','Rocks roll across the road.','lmk6_1'),('Pinefall','Logs roll across the road.','lmk10_1'),('Frostgate','Ice boulders, and ice under you.','lmk14_1'),('Neon Bay','City nights, tunnels, heavy traffic.','lmk18_1'),('Stormhead','Gusts shove the car sideways.','lmk22_1'),('Ember Pass','Rocks fall from above.','lmk26_1'),('Moonflats','Low gravity: jumps last twice as long.','lmk30_1')); w=(T-5*mm)/2; w2=w*.66
    for k,(a,b,s) in enumerate(L): x=M+(k%2)*(w+5*mm); y0=y+3*mm-(k//2)*42.5*mm; h=pic(c,shot(s),x,y0-w2*768/992,w2); c.setFont('H',12.5); c.setFillColor(C('#c93a1c')); c.drawString(x,y0-h-4.8*mm,a); para(c,b,x,y0-h-8.8*mm,w,s=9.5)
    end()
    # 8
    y=head('The cars'); y=para(c,'You start with the first two. The rest belong to the island champions.',M,y,T); y-=1*mm
    names=("Kestrel","Marlin","Hornet","Bison","Salamander","Nightjar","Tempest","Atlas","Banshee","Solaris"); who=("yours","yours","Rook, Sunreef","Mira, Copper Mesa","Duke, Pinefall","Sable, Frostgate","Otto, Neon Bay","Vesper, Stormhead","Cinder, Ember Pass","Sol, Moonflats"); S=eval(re.search(r'car_stat\[10\]\[5\]=(.*?);',open('src/engine.c').read())[1].replace('{','(').replace('}',')'))
    X=[M+68*mm+k*11.2*mm for k in range(5)]; c.setFont('N',9.5); c.setFillColor(C('#c93a1c'))
    for q,t in zip(X,('Speed','Power','Grip','Tank','Nitro')): c.drawCentredString(q+3*mm,y,t)
    y-=2*mm
    for i in range(10):
        y-=14.2*mm
        if i%2==0: c.setFillColor(C('#fdebc8')); c.rect(M-2*mm,y,T+4*mm,14.2*mm,0,1)
        p=car(i,-24,300); hh=min(12*mm,22*mm*p.height/p.width); c.drawImage(ImageReader(p),M,y+1.1*mm,hh*p.width/p.height,hh,mask='auto')
        c.setFont('BB',10.5); c.setFillColor(C(INK)); c.drawString(M+27*mm,y+7.6*mm,names[i]); c.setFont('B',8.5); c.drawString(M+27*mm,y+3.4*mm,who[i])
        c.setFont('H',14)
        for q,v in zip(X,S[i]): c.drawCentredString(q+3*mm,y+5*mm,str(v))
    end()
    # 9
    y=head('Other ways to play'); y=rows((('Time Trial','Any tour road with nobody else on it. Your best drive is kept as a ghost to chase, and there are gold, silver and bronze times to beat.'),('Endurance','Random roads that keep getting harder. It ends the first time you miss the top five.'),('Head to Head','Two players and no rivals, on random roads. First to three wins.'),('Course Lists','Play a set of courses in a row, or make a list of your own.')),y,30*mm,gap=6)
    y=sub('Two players',y-1*mm); y=para(c,'Set Players to 2 on the main menu. Player 1 has the top half of the screen and player 2 the bottom. Tour, Endurance and the lists can all be played together, against each other and the rest of the field.',M,y,T)
    y=para(c,'When one of you finishes, that car pulls over and the other has 45 seconds to get home. Options has two other rules: no time limit, or first home ends it.',M,y-2*mm,T); w=T*.6; pic(c,shot('g020'),M,y-3*mm-w*768/992,w); end()
    # 10
    y=head('Your own courses'); y=para(c,'The Course Forge builds a road from a row of dials: island, bends, sharpness, length, hills, scenery, obstacles, difficulty and more. Move up and down to pick a dial, left and right to turn it.',M,y,T)
    y=para(c,'Every course has a short code. Write it down and anyone can type it in on their own cartridge and drive exactly the same road. Tour races show their codes too.',M,y-2*mm,T)
    y=sub('Courses worth keeping',y-4*mm); c.setFont('N',10); c.setFillColor(C(INK)); c.drawString(M,y,'Name'); c.drawString(M+46*mm,y,'Code'); c.drawString(M+94*mm,y,'Best time'); c.setStrokeColor(C('#b9a47c')); y-=9*mm
    while y>16*mm: c.line(M,y,M+42*mm,y); c.line(M+46*mm,y,M+90*mm,y); c.line(M+94*mm,y,M+T,y); y-=9.2*mm
    end()
    # 11
    y=head('Options and saving'); y=rows((('Difficulty','Easy has slower rivals, a bigger tank and shorter spins. Hard has faster rivals.'),('Steering','Gentle, normal or sharp.'),('Gears','Automatic, or manual with up and down.'),('Auto throttle','The car accelerates by itself. Down still brakes.'),('Engine sound','Turn it off to hear the full music.'),('2P finish','What happens when one player is home.'),('Sound test','Listen to all the songs.'),('Clear save','Wipes everything. There is no way back.')),y,32*mm,gap=3)
    y=sub('Saving',y-2*mm); y=para(c,'Progress, best times and ghosts are saved to the cartridge battery, or by your emulator, as you go. Saves from earlier versions of the game carry over.',M,y,T)
    y=sub('Watch your eyes',y-3*mm); y=para(c,'This game has moving stripes, lightning and flashing colours. If you or anyone in your family is sensitive to flashing light, ask a doctor before playing. Stop at once if you feel dizzy or unwell.',M,y,T,f='BB'); end()
    # 12
    im,_,_,_=scene(1400,1987,.62,False); logo(im,700,220,1400/56); c.drawImage(ImageReader(im),0,0,PW,PH); c.setFillColor(C(INK)); c.rect(-9,-9,PW+18,24*mm+9,0,1); para(c,'Turbo Solstice is an independent homebrew game. Its name, cars, drivers, places, art and music are original. It is not made, licensed or endorsed by any console maker.',M,16*mm,T,s=8.5,col=PAPER); c.save()
if __name__=='__main__':
    F=front(); F.save('dist/turbo-solstice-box-front.png'); wrapcover('dist/turbo-solstice-box-cover.pdf',F.resize((1488,2126))); manual('dist/turbo-solstice-manual.pdf',F)
