"""plays all songs in the sound test and compares every sound-chip register, frame by frame, with the score; also looks for clashing notes"""
import sys,subprocess,re; sys.path.insert(0,'tools'); import music,songs2
from concurrent.futures import ThreadPoolExecutor
S=music.songs()
def play(k):
    f=S[k][1][0]; o=['symbols build/game.noi','run 110','tap 1','run 90']+['tap down','run 8']*7+['tap 1','run 60']+['tap down','run 8']*7+['tap 1','run 60']+['tap right','run 6']*k+[f'psglog /tmp/psg{k}.txt','tap 1',f'run {len(f)+90}','psgstop']
    open(f'/tmp/st{k}.txt','w').write('\n'.join(o)); subprocess.run(['smstest','build/solstice.sms',f'/tmp/st{k}.txt'],capture_output=True)
    R=[1,15,1,15,1,15,0,15]; reg=0; fr={}; 
    for l in open(f'/tmp/psg{k}.txt'):
        a,b=l.split()[:2]; a=int(a); b=int(b,16)
        if b&128:
            reg=(b>>4)&7; c=reg>>1
            if reg&1: R[c*2+1]=b&15
            elif c==3: R[6]=b
            else: R[c*2]=R[c*2]&0x3f0|b&15
        else:
            c=reg>>1
            if reg&1: R[c*2+1]=b&15
            elif c<3: R[c*2]=R[c*2]&15|(b&63)<<4
        fr[a]=list(R)
    if not fr: return k,'no sound'
    t0,t1=min(fr),max(fr); L=[];cur=None
    for t in range(t0,t1+1): cur=fr.get(t,cur); L.append(cur)
    best=None
    for off in range(0,12):
        bad=0;n=0
        for i in range(len(f)):
            if i+off>=len(L): break
            for c in range(4):
                if c>=2 and i<60: continue
                n+=1; v=f[i][c*2+1]
                if L[i+off][c*2+1]!=v or (v<15 and L[i+off][c*2]!=f[i][c*2]): bad+=1
        if best is None or bad<best[0]: best=(bad,n,off)
    return k,best
with ThreadPoolExecutor(8) as e: R=list(e.map(play,range(len(S))))
for k,b in R: print(S[k][0],b)
print('ALL PASSED' if all(b!='no sound' and b[0]==0 and b[1]>500 for _,b in R) else 'FAILED')
for tag,ti,spd,secs in songs2.SONGS:
    for ch,mel,*_ in secs:
        if not mel: continue
        t=0; bars=ch.split()
        for m,l,sl in music.line(mel):
            if m is not None and (l>=6 or (l>=4 and t%8==0)):
                r,iv=music.chord(bars[t//16]); d=(m-r)%12; tones={x%12 for x in iv}
                if d not in tones and any((d-x)%12 in(1,11) for x in tones): print('  clash?',ti,'bar',t//16+1,bars[t//16],'note',m%12,'len',l)
            t+=l
