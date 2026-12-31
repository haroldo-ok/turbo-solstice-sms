import sys,subprocess,os; sys.path.insert(0,'tools'); import stages,t
from concurrent.futures import ThreadPoolExecutor
pl=int(sys.argv[1]) if len(sys.argv)>1 else 1
os.makedirs('shots/all',exist_ok=True)
def one(i):
    o=t.script(pl,i,['run 560',f'screenshot shots/all/{pl}_{i:02d}.ppm','run 420',f'screenshot shots/all/{pl}_{i:02d}b.ppm','print gfps w1','waituntil pdone == 1 15000 w1','print prank w1','print tsec_','print ptok w1','print pfuel','run 60','expectpace 0','spmin'])
    open(f'/tmp/a{pl}{i}.txt','w').write('\n'.join(o))
    r=subprocess.run(['smstest','build/solstice.sms',f'/tmp/a{pl}{i}.txt'],capture_output=True,text=True).stdout
    v=[l.split('=')[1].split()[0] for l in r.split('\n') if l.startswith('print')]
    return f"{i:2d} {stages.ST[i]['n']:14s} fps,rank,sec,tokens,fuel {v} {r.strip().splitlines()[-1]}"
with ThreadPoolExecutor(8) as e:
    for l in e.map(one,range(32)): print(l)
