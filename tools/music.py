"""Original soundtrack for TURBO SOLSTICE, written here note by note, rendered to per-frame PSG streams.
Genre vocabulary of early-90s home-computer racers: 50-60 Hz chord arpeggios, octave-pumping bass,
singing leads with delayed vibrato, scoops and an echo tail, gated noise drums."""
import math
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def n2m(s):
    k=NN[s[0]]; i=1
    while s[i] in '#b': k+=1 if s[i]=='#' else -1; i+=1
    return k+12*(int(s[i:])+1)
def per(m): return max(1,min(1023,int(round(3579545/32/(440*2**((m-69)/12.))))))
def line(txt):
    """'E5:4 G5:2 -:2' -> [(midi|None, 16ths)] ; '~' prefix = scoop up into the note"""
    o=[]
    for t in txt.replace('|',' ').split():
        if t=='|': continue
        n,l=t.split(':'); sl=n[0]=='~'; n=n.lstrip('~')
        o.append((None if n=='-' else n2m(n),int(l),sl))
    return o
CH={'':(0,4,7),'m':(0,3,7),'7':(0,4,10),'m7':(0,3,10),'M7':(0,4,11),'s4':(0,5,7),'s2':(0,2,7),'5':(0,7,12)}
def chord(c):
    r=c[:2] if len(c)>1 and c[1] in '#b' else c[:1]
    return n2m(r+'4'),CH[c[len(r):]]
class Song:
    def __init__(s,spd): s.spd=spd; s.f=[]    # frames: [p0,v0,p1,v1,p2,v2,noise,v3]
    def section(s,chords,lead=None,bass='pump',drums='rock',arp='full',tr=0,echo=True,bars16=16,harm=None,style=''):
        """chords: list of (name,16ths)"""
        total=sum(l for _,l in chords); n=total*s.spd
        fr=[[1,15,1,15,1,15,None,15] for _ in range(n)]
        t=0
        for c,l in chords:
            root,iv=chord(c); root+=tr
            b=root-24
            while b<45: b+=12
            while b>=57: b-=12
            for st in range(l):
                g=t+st; k=g%16
                pat={'pump':[0,0,12,0,0,12,0,12,0,0,12,0,0,12,7,12],'drive':[0]*16,'half':[0,None,None,0,None,None,12,None,0,None,None,0,None,7,12,None],
                     'gallop':[0,None,0,0,12,None,0,0,0,None,0,0,12,None,7,12],'walk':[0,None,7,None,12,None,7,None,0,None,7,None,12,None,10,12],'none':[None]*16,
                     'disco':[0,None,12,None]*4,'synco':[0,None,None,0,None,None,12,None,0,None,None,0,None,7,12,None],'stomp':[0,0,None,0,None,0,12,None,0,0,None,0,12,None,7,None],
                     'climb':[0,None,0,None,7,None,0,None,10,None,0,None,12,None,7,None],'latin':[0,None,None,7,None,None,12,None,0,None,None,7,None,12,7,None],'tom':[0,None,0,None,None,0,None,0,0,None,None,0,7,None,0,None]}[bass][k]
                for q in range(s.spd):
                    i=g*s.spd+q
                    if pat is not None: fr[i][4]=per(b+pat); fr[i][5]=min(15,2+q*(1 if q<3 else 1)+(0 if k%4 else -1)+0)
                    if arp!='none':
                        a=[root+x for x in iv]+[root+12]
                        while a[0]>69: a=[x-12 for x in a]
                        if arp=='full': seq=a[:3]; m=seq[(i%(16*s.spd)//2)%3]; v=6+ (q//2)
                        elif arp=='up': seq=a; m=seq[g%4]+12*((g//4)%2); v=5+q
                        elif arp=='gate': seq=a[:3]; m=seq[(i%(16*s.spd))%3]; v=6+q if g%2==0 else 9+q
                        elif arp=='roll': seq=[a[0],a[2],a[1]+12,a[2],a[3],a[2],a[1]+12,a[2]]; m=seq[g%8]; v=5+q
                        elif arp=='pluck':
                            if k not in (0,3,6,10,12): 
                                if g and k-1 in (0,3,6,10,12) and i>=s.spd: m=a[(i%(16*s.spd)//2)%3]; v=11+q
                                else: continue
                            else: m=a[(i%(16*s.spd)//2)%3]; v=5+q
                        fr[i][2]=per(m); fr[i][3]=min(15,v)
            t+=l
        if lead:
            if sum(l for _,l,_ in lead)!=total: print('tune length',sum(l for _,l,_ in lead),'of',total,chords[0])
            t=0; pm=None
            tl=[None]*n
            for m,l,sl in lead:
                if t>=total: break
                if m is not None:
                    m+=tr
                    for q in range(l*s.spd):
                        i=t*s.spd+q
                        if i>=n: break
                        p=per(m)
                        if sl and q<5: p=per(m-(5-q)*.4)
                        if q>14: p=int(round(p*(1+.0055*(0,1,0,-1)[((q-14)//2)%4])))
                        v=[3,1,1,2][q] if q<4 else min(7,2+q//12)
                        if style=='stac' and q>5: v=3+(q-3)//3; p=per(m)
                        elif style=='bell': p=per(m) if q>1 else per(m+12); v=min(13,q//4+1)
                        elif style=='trill' and l>=4 and q>=l*s.spd//2: p=per(m+(12 if (q//2)%2 else 0)); v=5
                        if v>14: continue
                        if q>=l*s.spd-2 and l>1: v+=4
                        tl[i]=(p,v)
                t+=l
            d=3*s.spd
            for i in range(n):
                if tl[i]: fr[i][0],fr[i][1]=tl[i][0],min(15,tl[i][1])
                elif echo and i>=d and tl[i-d]: fr[i][0],fr[i][1]=tl[i-d][0],min(15,tl[i-d][1]+6)
        elif harm: pass
        # drums
        for g in range(total):
            k=g%16; f=(g//16)%4==3
            D={'rock':{0:'k',2:'h',4:'s',6:'h',7:'k',8:'k',10:'h',12:'s',14:'h'},
               'four':{0:'k',2:'o',4:'K',6:'o',8:'k',10:'o',12:'K',14:'o'},
               'break':{0:'k',2:'h',3:'k',4:'s',6:'h',7:'g',9:'g',10:'k',12:'s',14:'h',15:'g'},
               'hat':{0:'h',4:'h',8:'h',12:'h',14:'h'},'half':{0:'k',2:'h',4:'h',6:'h',8:'s',10:'h',11:'k',12:'h',14:'o'},
               'dash':{0:'k',2:'h',4:'s',6:'h',7:'g',8:'h',9:'k',10:'k',12:'s',14:'o'},'march':{0:'k',2:'g',4:'s',6:'g',7:'g',8:'k',10:'g',12:'s',13:'g',14:'g',15:'g'},
               'latin':{0:'k',2:'h',3:'g',6:'g',8:'k',10:'g',11:'h',12:'g',14:'o'},'tom':{0:'k',3:'t',5:'t',6:'k',8:'t',10:'s',11:'t',13:'t',14:'k'},'none':{}}[drums].get(k)
            if f and drums in('rock','break','four') and k>=12: D='s' if k!=13 else 'g'
            if not D: continue
            for q in range(s.spd):
                i=g*s.spd+q
                if D in'kK':
                    if q<4: fr[i][6]=0xE6 if q else 0xE5; fr[i][7]=[2,3,6,10][q]
                    if q<3 and D=='k': fr[i][4]=per([57,51,45][q]); fr[i][5]=0
                    if D=='K' and q<5: fr[i][6]=0xE5; fr[i][7]=[2,3,5,8,11][q]
                elif D=='t' and q<5: fr[i][6]=0xE6; fr[i][7]=[4,5,7,9,12][q]; fr[i][4]=per(50-q*2-(k%3)*3); fr[i][5]=q*2
                elif D=='s' and q<6: fr[i][6]=0xE5 if q<3 else 0xE4; fr[i][7]=[1,2,4,6,9,12][q]
                elif D=='g' and q<3: fr[i][6]=0xE5; fr[i][7]=[7,9,12][q]
                elif D=='h' and q<2: fr[i][6]=0xE4; fr[i][7]=[8,11][q]
                elif D=='o' and q<5: fr[i][6]=0xE4; fr[i][7]=[6,7,9,11,13][q]
        s.f+=fr
    def stream(s,tail=0): return (s.f,tail)
def tokens(f,chs):
    """per-frame changes of some channels: flags byte then data, or 0,n = wait n frames"""
    st=[None]*8; T=[]; w=0
    def rest(w):
        while w: q=min(w,250); T.append(bytes((0,q))); w-=q
    for fr in f:
        fl=0;b=bytearray();vb=bytearray()
        for c in chs:
            p=fr[c*2]
            if fr[c*2+1]<15 and p!=st[c*2]: fl|=1<<c; st[c*2]=p; b+=bytes((0x80|c<<5|p&15,p>>4)) if c<3 else bytes([p])
        for c in chs:
            v=fr[c*2+1]
            if v!=st[c*2+1]: fl|=16<<c; vb.append(0x90|c<<5|v); st[c*2+1]=v
        if not fl: w+=1; continue
        rest(w); w=0; T.append(bytes([fl])+b+vb)
    rest(w); return T
def pack(T,base,end):          # short repeats cut up the text that longer ones copy from, so try several limits
    return min((pack1(T,base,end,m) for m in (7,9,12,16,22,30,42,60,90)),key=len)
def pack1(T,base,end,least):
    """repeats become 0,251,address,length: play that many bytes from an earlier, plain stretch"""
    o=bytearray(); lit=[]; pos=[]; ix={}; i=0
    while i<len(T):
        bl=0
        for p in ix.get(tuple(T[i:i+2]),()):
            n=l=0
            while i+n<len(T) and p+n<len(lit) and lit[p+n]==T[i+n] and l+len(T[i+n])<=255: l+=len(T[i+n]); n+=1
            if l>bl: bl,bp,bn=l,p,n
        if bl>least: a=base+pos[bp]; o+=bytes((0,251,a&255,a>>8,bl)); lit.append(None); pos.append(-1); i+=bn
        else:
            lit.append(T[i]); pos.append(len(o)); o+=T[i]; i+=1
            if len(lit)>1 and lit[-2]: ix.setdefault((lit[-2],lit[-1]),[]).append(len(lit)-2)
    return bytes(o)+bytes((0,end))
def unpack(blk,base,at):
    """what the player will read, for checking"""
    T=[]; p=at-base; back=None
    while 1:
        if back and p==back[0]: p=back[1]; back=None
        fl=blk[p]
        if fl==0:
            n=blk[p+1]
            if n==251: a=blk[p+2]|blk[p+3]<<8; assert not back; back=(a-base+blk[p+4],p+5); p=a-base; continue
            if n in(0,254): return T
            T.append(blk[p:p+2]); p+=2; continue
        n=1+2*bin(fl&7).count('1')+(fl>>3&1)+bin(fl>>4).count('1'); T.append(blk[p:p+n]); p+=n
def bars(s,l=16): return [(c,l) for c in s.split()]
def songs():
    out=[]
    # --- title: "First Light of the Solstice"
    s=Song(7)
    s.section(bars('Am F C G'),None,'none','none','roll')
    s.section(bars('Am F C G'),None,'half','hat','roll')
    v=line('~A4:6 C5:2 E5:4 D5:4 | C5:6 A4:2 C5:8 | ~E5:6 G5:2 E5:4 C5:4 | D5:12 -:4 |'
           '~A5:6 G5:2 E5:4 D5:4 | F5:6 E5:2 C5:8 | ~G5:4 E5:4 C5:4 E5:4 | D5:4 B4:4 G4:8')
    s.section(bars('Am F C G Am F C G'),v,'pump','rock','full')
    w=line('F5:3 F5:3 E5:2 C5:8 | G5:3 G5:3 F5:2 D5:8 | ~A5:3 G5:3 E5:2 A5:4 B5:4 | ~C6:12 B5:4 |'
           'A5:3 A5:3 G5:2 F5:8 | B5:3 A5:3 G5:2 D5:8 | ~E5:4 A5:4 C6:4 B5:4 | A5:14 -:2')
    s.section(bars('F G Am C F G Am Am'),w,'gallop','rock','gate')
    out.append(('TITLE',s.stream()))
    # --- menu: "Pit Wall"
    s=Song(7)
    s.section(bars('Dm7 Dm7 Bb C'),None,'half','hat','up')
    m=line('-:4 D5:2 F5:2 A5:4 G5:2 F5:2 | G5:6 F5:2 D5:4 -:4 | -:4 D5:2 F5:2 Bb5:4 A5:2 F5:2 | ~G5:10 E5:2 C5:4 |'
           '-:4 A5:2 C6:2 D6:4 C6:2 A5:2 | C6:6 A5:2 F5:4 -:4 | Bb5:3 A5:3 F5:2 D5:4 F5:4 | E5:6 G5:6 -:4')
    s.section(bars('Dm7 Dm7 Bb C Dm7 F Bb C'),m,'half','break','up')
    s.section(bars('Gm7 Am7 Bb C'),None,'walk','break','gate')
    out.append(('MENU',s.stream()))
    # --- race 1: "Salt Air Overdrive"  (bright, major, fast)
    s=Song(6)
    s.section(bars('D A Bm G'),None,'pump','four','roll')
    a=line('~F#5:3 F#5:3 E5:2 D5:4 A4:4 | ~E5:3 E5:3 D5:2 C#5:4 A4:4 | D5:2 E5:2 F#5:4 B5:4 A5:4 | ~G5:6 F#5:2 E5:4 D5:4 |'
           '~A5:3 A5:3 F#5:2 D5:4 F#5:4 | A5:3 B5:3 C#6:2 A5:8 | ~D6:4 C#6:2 B5:2 F#5:4 B5:4 | A5:3 G5:3 F#5:2 E5:4 -:4')
    s.section(bars('D A Bm G D A Bm G'),a,'pump','rock','full')
    b=line('B4:2 D5:2 F#5:2 B5:6 A5:2 F#5:2 | ~G5:8 D5:4 G5:4 | F#5:2 E5:2 D5:2 A5:6 F#5:2 D5:2 | ~E5:12 -:4 |'
           'B5:2 A5:2 F#5:2 D6:6 C#6:2 B5:2 | G5:2 A5:2 B5:4 D6:4 G6:4 | ~F#6:6 E6:2 D6:4 A5:4 | C#6:4 B5:4 A5:4 C#6:4')
    s.section(bars('Bm G D A Bm G D A'),b,'gallop','rock','gate')
    s.section(bars('F G A A'),line('~C6:3 A5:3 F5:2 C6:4 A5:4 | ~D6:3 B5:3 G5:2 D6:4 B5:4 | ~E6:16 | -:2 A5:2 B5:2 C#6:2 E6:4 A6:4'),'drive','break','gate')
    out.append(('RACE1',s.stream()))
    # --- race 2: "Redline at Dusk" (minor, urgent)
    s=Song(6)
    s.section(bars('Em Em C D'),None,'drive','four','gate')
    a=line('E5:3 G5:3 B5:2 ~A5:4 G5:2 F#5:2 | G5:3 F#5:3 E5:2 B4:8 | C5:3 E5:3 G5:2 ~E5:4 C5:4 | D5:2 E5:2 F#5:4 A5:4 F#5:4 |'
           'E5:3 G5:3 B5:2 ~D6:4 C6:2 B5:2 | ~B5:6 G5:2 E5:8 | C6:3 B5:3 G5:2 E5:4 G5:4 | ~A5:6 F#5:2 D5:4 -:4')
    s.section(bars('Em Em C D Em G C D'),a,'drive','rock','full')
    s.section(bars('Em Em C D'),line('B5:1 G5:1 E5:1 B4:1 B5:1 G5:1 E5:1 B4:1 B5:1 G5:1 E5:1 B4:1 A5:1 G5:1 E5:1 B4:1 | '*2+'C6:1 G5:1 E5:1 C5:1 C6:1 G5:1 E5:1 C5:1 B5:1 G5:1 E5:1 C5:1 G5:1 E5:1 C5:1 G4:1 | A5:1 F#5:1 D5:1 A4:1 A5:1 F#5:1 D5:1 A4:1 D6:1 A5:1 F#5:1 D5:1 F#6:1 D6:1 A5:1 F#5:1'),'pump','break','gate',echo=False)
    b=line('~G5:8 A5:4 B5:4 | ~D6:12 B5:4 | ~C6:8 B5:4 G5:4 | A5:12 -:4 | ~G5:6 A5:2 B5:4 E6:4 | ~D6:6 B5:2 G5:8 | A5:4 G5:4 A5:4 C6:4 | ~B5:12 -:4')
    s.section(bars('C G Am D C G Am B'),b,'gallop','rock','roll')
    out.append(('RACE2',s.stream()))
    # --- race 3: "Glass Boulevard" (syncopated, modal)
    s=Song(6)
    s.section(bars('Fm Eb Db Eb'),None,'walk','break','up')
    a=line('C5:3 F5:3 Ab5:4 G5:2 F5:4 | Eb5:3 G5:3 Bb5:6 -:4 | F5:3 Ab5:3 C6:4 Bb5:2 Ab5:4 | ~G5:6 F5:2 Eb5:4 C5:4 |'
           '~C6:3 Bb5:3 Ab5:2 F5:4 Ab5:4 | ~Bb5:3 Ab5:3 G5:2 Eb5:8 | Ab5:2 F5:2 Db5:2 F5:2 Ab5:4 Db6:4 | ~C6:6 Bb5:6 -:4')
    s.section(bars('Fm Eb Db Eb Fm Eb Db Eb'),a,'walk','break','gate')
    b=line('Ab5:2 -:1 Ab5:1 C6:4 Bb5:2 -:1 Ab5:1 G5:4 | Bb5:2 -:1 Bb5:1 Eb6:4 Db6:2 -:1 C6:1 Bb5:4 | ~C6:10 Ab5:2 F5:4 | E5:4 G5:4 Bb5:4 C6:4')
    s.section(bars('Db Eb Fm C7'),b,'pump','four','full')
    s.section(bars('Db Eb Fm C7'),b,'pump','rock','full',tr=0)
    out.append(('RACE3',s.stream()))
    # --- race 4: "Thin Air" (driving, heroic)
    s=Song(6)
    s.section(bars('Cm Ab Bb Cm'),None,'gallop','rock','gate')
    a=line('~G5:6 F5:2 Eb5:4 D5:2 C5:2 | ~Eb5:6 D5:2 C5:4 Ab4:4 | ~F5:6 Eb5:2 D5:4 Bb4:4 | C5:4 D5:4 Eb5:4 G5:4 |'
           '~C6:6 Bb5:2 G5:4 Eb5:4 | ~Ab5:6 G5:2 Eb5:4 C5:4 | D5:2 F5:2 Bb5:4 D6:4 Bb5:4 | ~C6:12 -:4')
    s.section(bars('Cm Ab Bb Cm Cm Ab Bb Cm'),a,'gallop','rock','full')
    b=line('Eb5:4 G5:4 Bb5:6 Ab5:2 | ~G5:6 F5:2 D5:8 | C5:4 Eb5:4 Ab5:6 G5:2 | ~F5:8 G5:4 B5:4 | ~Eb6:6 D6:2 Bb5:8 | ~D6:6 C6:2 Bb5:4 F5:4 | Ab5:3 C6:3 Eb6:2 ~F6:4 Eb6:4 | ~D6:12 B5:4')
    s.section(bars('Eb Bb Ab G Eb Bb Ab G'),b,'pump','four','roll')
    s.section(bars('Cm Ab Bb G'),None,'drive','break','gate')
    out.append(('RACE4',s.stream()))
    # --- race 5: "Lanterns in the Pines" (dorian, a dance tune at speed)
    s=Song(6)
    s.section(bars('Gm F C Gm'),None,'half','hat','up')
    a=line('G5:2 A5:2 Bb5:3 A5:1 G5:4 D5:4 | F5:2 G5:2 A5:3 G5:1 F5:4 C5:4 | E5:2 G5:2 C6:4 Bb5:2 A5:2 G5:4 | ~A5:3 G5:3 F5:2 G5:8 |'
           'D6:2 C6:2 Bb5:3 C6:1 D6:4 G5:4 | C6:2 Bb5:2 A5:3 Bb5:1 C6:4 F5:4 | ~E5:4 G5:2 A5:2 Bb5:4 A5:4 | G5:3 F5:3 D5:2 G5:4 -:4')
    s.section(bars('Gm F C Gm Gm F C Gm'),a,'gallop','rock','gate')
    b=line('~Bb5:8 F5:4 Bb5:4 | ~C6:8 A5:4 F5:4 | ~D6:6 C6:2 A5:4 F#5:4 | G5:12 -:4 | Eb5:4 G5:4 Bb5:4 D6:4 | ~C6:6 A5:2 F5:8 | ~F#5:6 A5:2 C6:4 A5:4 | ~D6:14 -:2')
    s.section(bars('Bb F D7 Gm Eb F D7 D'),b,'pump','four','roll')
    s.section(bars('Gm F C D'),None,'walk','break','up')
    out.append(('RACE5',s.stream()))
    # --- race 6: "Red Rock Radio" (mixolydian swagger)
    s=Song(6)
    s.section(bars('E E D A'),None,'gallop','rock','gate')
    a=line('-:2 B4:2 E5:2 G5:1 G#5:3 E5:2 B4:4 | -:2 B4:2 E5:2 F#5:2 ~G#5:6 -:2 | -:2 A4:2 D5:2 E5:2 F#5:4 E5:2 D5:2 | ~E5:3 C#5:3 A4:2 C#5:4 E5:4 |'
           '-:2 E5:2 G#5:2 A5:1 B5:3 G#5:2 E5:4 | -:2 B5:2 D6:2 B5:2 ~G#5:6 -:2 | F#5:3 A5:3 D6:2 ~C#6:4 A5:4 | B5:3 A5:3 F#5:2 E5:4 -:4')
    s.section(bars('E E D A E E D A'),a,'gallop','break','full')
    b=line('~C#6:6 B5:2 A5:4 E5:4 | ~B5:6 A5:2 G#5:8 | A5:3 B5:3 C#6:2 E6:4 C#6:4 | ~D6:8 F#5:4 A5:4 | ~C#6:3 A5:3 E5:2 A5:4 C#6:4 | ~E6:6 D6:2 B5:8 | D6:4 C#6:4 A5:4 F#5:4 | ~B5:12 -:4')
    s.section(bars('A E A D A E D B'),b,'pump','four','gate')
    s.section(bars('E G A B'),None,'drive','break','full')
    out.append(('RACE6',s.stream()))
    # --- race 7: "One Sixth of a G" (floating, raised fourth)
    s=Song(7)
    s.section(bars('AM7 B AM7 B'),None,'none','hat','roll')
    a=line('~E5:8 G#5:4 B5:4 | ~D#6:10 C#6:2 B5:4 | ~G#5:8 C#6:4 B5:4 | F#5:12 -:4 | ~E5:6 A5:2 C#6:8 | ~B5:6 D#6:2 F#6:8 | ~E6:4 D#6:4 C#6:4 G#5:4 | ~B5:14 -:2')
    s.section(bars('AM7 B AM7 B AM7 B C#m7 B'),a,'half','rock','roll')
    b=line('C#6:2 G#5:2 E5:2 G#5:2 C#6:2 G#5:2 E6:4 | B5:2 F#5:2 D#5:2 F#5:2 B5:2 F#5:2 D#6:4 | A5:2 E5:2 C#5:2 E5:2 A5:2 E5:2 C#6:4 | ~B5:6 A5:2 G#5:4 F#5:4 ')
    s.section(bars('C#m B A E'),b,'pump','break','full')
    s.section(bars('C#m B A B'),b,'pump','four','full')
    out.append(('RACE7',s.stream()))
    # --- race 8: "Cinder Run" (flat second, relentless)
    s=Song(6)
    s.section(bars('Dm Eb Dm C'),None,'drive','break','gate')
    a=line('D5:2 D5:1 Eb5:1 D5:2 A4:2 D5:2 F5:2 Eb5:4 | G5:2 G5:1 Ab5:1 G5:2 Eb5:2 Bb4:4 Eb5:4 | F5:2 F5:1 G5:1 A5:2 F5:2 D5:4 A5:4 | ~G5:6 E5:2 C5:8 |'
           'A5:2 A5:1 Bb5:1 A5:2 F5:2 D5:4 F5:4 | ~Bb5:3 G5:3 Eb5:2 Bb5:4 G5:4 | D6:3 A5:3 F5:2 ~A5:4 D6:4 | ~C6:6 Bb5:2 G5:4 E5:4')
    s.section(bars('Dm Eb Dm C Dm Eb Dm C'),a,'drive','rock','full')
    b=line('~D6:8 F6:4 D6:4 | ~C6:6 A5:2 F5:8 | ~Bb5:4 D6:4 G5:4 Bb5:4 | ~A5:12 C#6:4 | ~D6:6 C6:2 Bb5:4 F5:4 | ~A5:4 C6:4 F6:8 | ~Eb6:6 D6:2 Bb5:4 G5:4 | C#6:4 E6:4 A5:8')
    s.section(bars('Bb F Gm A Bb F Eb A7'),b,'gallop','rock','gate')
    s.section(bars('Dm Dm Eb Eb'),None,'drive','four','roll')
    out.append(('RACE8',s.stream()))
    import songs2
    for tag,title,spd,secs in songs2.SONGS:
        s=Song(spd)
        for ch,mel,bass,drums,arp,style in secs: s.section(bars(ch),line(mel) if mel else None,bass,drums,arp,style=style)
        out.append((tag,s.stream()))
    # --- short fanfares; each hands over to the results tune
    s=Song(6)
    s.section([('C',8),('F',8),('G',8),('C',8),('Ab',8),('Bb',8),('C',16)],line('G5:2 G5:2 C6:4 A5:2 A5:2 C6:4 B5:2 C6:2 D6:4 ~E6:8 Eb6:4 C6:4 F6:4 D6:4 ~G6:14 -:2'),'pump','four','gate')
    out.append(('JCUP',s.stream(tail=254)))
    s=Song(6)
    s.section([('Am',8),('F',8),('G',8),('A',16)],line('A5:1 C6:1 E6:2 C6:2 E6:2 F6:3 E6:3 C6:2 D6:3 B5:3 G5:2 ~A6:14 -:2'),'drive','rock','full')
    out.append(('JDUEL',s.stream(tail=254)))
    # --- results: "Cooling Down"
    s=Song(8)
    r=line('~E5:4 G5:4 C6:6 B5:2 | A5:4 F5:4 C5:8 | D5:4 F5:4 A5:4 G5:4 | ~E5:12 -:4')
    s.section(bars('C F G C'),r,'half','hat','up')
    s.section(bars('Am F G C'),line('~C6:4 B5:4 A5:6 E5:2 | ~F5:6 G5:2 A5:8 | B5:4 A5:4 G5:4 D5:4 | ~E5:6 D5:2 C5:8'),'half','rock','full')
    out.append(('RESULT',s.stream()))
    return out
def fx(fr):
    """fr: list of (period|None, vol, noise|None, nvol)"""
    s=Song(1); s.f=[[1,15,1,15,p or 1,v if p else 15,n,nv if n else 15] for p,v,n,nv in fr]+[[1,15,1,15,1,15,None,15]]
    b=bytearray(); st=[None]*4
    for f in s.f:
        fl=0;d=bytearray();e=bytearray()
        if f[5]<15 and f[4]!=st[0]: fl|=4; d+=bytes((0xC0|f[4]&15,f[4]>>4)); st[0]=f[4]
        if f[7]<15 and f[6]!=st[1]: fl|=8; d.append(f[6]); st[1]=f[6]
        if f[5]!=st[2]: fl|=64; e.append(0xD0|f[5]); st[2]=f[5]
        if f[7]!=st[3]: fl|=128; e.append(0xF0|f[7]); st[3]=f[7]
        if fl: b.append(fl); b+=d+e
        else: b+=bytes((0,1))
    return bytes(b)+b'\0\0'
def sfx():
    N=None; T=lambda m,l,v=2,d=1:[(per(m),min(14,v+i*d//2),N,15) for i in range(l)]
    return [fx(q) for q in [T(88,4)+T(95,9),                                           # 0 token
            T(72,4)+T(76,4)+T(79,4)+T(84,10),                          # 1 fuel / nitro can
            [(per(50+i*.7),2+i//8,0xE4,3+i//4) for i in range(40)],    # 2 nitro fire
            [(per(60-i*1.5),1+i//2,0xE5 if i<6 else 0xE6,1+i//2) for i in range(24)],   # 3 bump
            T(79,5)+T(84,5)+T(79,5)+T(84,10),                          # 4 lap
            T(72,7)+T(76,7)+T(79,7)+T(84,7)+T(79,5)+T(84,24,1),        # 5 finish
            T(69,12,1),                                                # 6 countdown
            T(81,30,0),                                                # 7 go
            T(84,3),                                                   # 8 cursor
            T(76,3)+T(88,6),                                           # 9 select
            [(1,15,0xE4,6+(i&1)*2) for i in range(9)],                 # 10 tyre squeal / slide
            [(per(70-i),2+i//5,0xE5 if i%4<2 else 0xE4,1+i//4) for i in range(46)],     # 11 spin
            [(per(45),2+i,0xE6,3+i*2) for i in range(6)]]]                                           # 9 select
