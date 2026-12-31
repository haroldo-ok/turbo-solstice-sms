"""Two-player races driven only through the joypads (the car is re-centred now and then so it stays on the road).
Checks that the game never takes a wheel before that player has done every lap, and that a race always ends."""
import sys,subprocess,re,os
sys.path.insert(0,'tools'); import t,stages
from concurrent.futures import ThreadPoolExecutor
noi={m[1].lstrip('_'):int(m[2],16) for m in re.finditer(r'DEF (\S+) 0x([0-9A-Fa-f]+)',open('build/game.noi').read())}
def one(a):
    i,mode=a
    o=[l for l in t.script(2,i,[]) if not l.startswith('poke demo')]
    btn={'both':'1+p21','idle':'1','p2only':'p21'}[mode]
    o+=[f'hold {btn}']
    for a_ in ('demo','pdone','pdone+1'):
        s,_,k=a_.partition('+'); ad=noi[s]+int(k or 0); o.append(f'rwatch {ad:04X} {ad:04X} 4')
    for n in range(330):
        o+=['poke px 0','poke px+2 0','poke pfuel 60000','poke pfuel+2 60000','run 20']
        if n%15==0: o+=['print plap w1','print plap+1 w1','print pdone w1','print pdone+1 w1','print demo w1','print tsec_','print tlaps w1']
    f=f'/tmp/p2_{i}{mode}.txt'; open(f,'w').write('\n'.join(o))
    r=subprocess.run(['smstest','build/solstice.sms',f],capture_output=True,text=True).stdout
    v=[int(x) for x in re.findall(r'print: \S+ = (\d+)',r)]; S=[v[k:k+7] for k in range(0,len(v)-6,7)]
    bad=[s for s in S if s[4] or (s[2] and s[0]<s[6]) or (s[3] and s[1]<s[6])]
    end='yes' if not (S[-1][2]==0 and S[-1][3]==0) else 'no finish'
    first=next((s for s in S if s[2]or s[3]),None)
    return i,mode,bad[:2],first,S[-1],[l for l in r.split('\n') if l.startswith('rwatch') and 'pc' in l][:6]
if __name__=='__main__':
    jobs=[(i,m) for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(32)) for m in('both','idle')]
    with ThreadPoolExecutor(8) as e:
        for r in e.map(one,jobs): print(r[0],stages.ST[r[0]]['n'],r[1],'EARLY TAKEOVER' if r[2] else 'ok',r[2],'first done [lap1,lap2,done1,done2,demo,sec,laps]',r[3],'last',r[4])
