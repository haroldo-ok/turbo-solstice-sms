"""Pick-up checks: (1) counts what every place spawns, (2) drives a car over each kind in one- and two-player races."""
import sys,subprocess,re,os
sys.path.insert(0,'tools'); import t,stages
from concurrent.futures import ThreadPoolExecutor
noi={m[1].lstrip('_'):int(m[2],16) for m in re.finditer(r'DEF (\S+) 0x([0-9A-Fa-f]+)',open('build/game.noi').read())}
def run(name,o):
    open(f'/tmp/{name}.txt','w').write('\n'.join(o)); return subprocess.run(['smstest','build/solstice.sms',f'/tmp/{name}.txt'],capture_output=True,text=True).stdout
def layout(i):
    f=f'/tmp/dump{i}.bin'; run(f'lay{i}',t.script(1,i,[f'dumpstate {f}'])); b=open(f,'rb').read(); ram=b[-8192:]
    n=ram[noi['tlen']-0xc000]; it=ram[noi['titem']-0xc000:][:n]; c=[sum(1 for x in it if x&7==k) for k in range(6)]
    return i,n,c
with ThreadPoolExecutor(8) as e: L=list(e.map(layout,range(32)))
bad=[stages.ST[i]['n'] for i,n,c in L if not c[2] or not c[1]]
print('per lap  fuel',[c[1] for _,_,c in L]); print('per lap nitro',[c[2] for _,_,c in L]); print('places without fuel or nitro:',len(bad),bad)
fail=len(bad)
for pl in (1,2):
    for kind,name in ((1,'fuel'),(2,'nitro'),(3,'token')):
        o=[l for l in t.script(pl,0,[]) if not l.startswith('poke demo')]
        o+=['hold 1' + ('+p21' if pl==2 else ''),'poke px 0','poke px+2 0']
        o+=[f'poke titem+{s} 0 w1' for s in range(1,40) if s!=9]+[f'poke titem+9 {kind|3<<3} w1','poke pfuel 30000','poke pnit 1 w1']
        for s in range(1,40): o+=[f'poke orel+{2*s} 20000' ] if s<19 else []
        o+=['waituntil ppos > 4500 1500','poke px 0','print pspd16','print pspin w1','waituntil ppos > 5250 400','print pspd16','print pspin w1','print pfuel','print pnit w1','print ptok w1']
        v=[int(x) for x in re.findall(r'print: \S+ = (-?\d+)',run(f'pk{pl}{kind}',o))]
        ok=len(v)==7 and v[2]>=v[0]-200 and v[3]==0 and (v[4]>35000 if kind==1 else v[5]==2 if kind==2 else v[6]==1)
        fail+=not ok; print(f'{pl}P {name:5s} speed {v[0]>>4}->{v[2]>>4} spin {v[3]} fuel {v[4]} nitro {v[5]} tokens {v[6]}','ok' if ok else 'BROKEN')
print('ALL PASSED' if not fail else f'{fail} PROBLEM(S)')
