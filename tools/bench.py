"""Speed check: game frames per second on a fixed set of races, both player counts, plus cycles per call of the main routines."""
import sys,subprocess,re; sys.path.insert(0,'tools'); import t
from concurrent.futures import ThreadPoolExecutor
def one(a):
    pl,i=a
    o=[l for l in t.script(pl,i,[]) if not l.startswith('poke demo')]+['hold 1+p21']
    for k in range(40): o+=['poke px 0','poke px+2 0','run 24','print gfps w1']
    f=f'/tmp/bn{pl}{i}.txt'; open(f,'w').write('\n'.join(o)); r=subprocess.run(['smstest','build/solstice.sms',f],capture_output=True,text=True).stdout
    v=[int(x) for x in re.findall(r'gfps = (\d+)',r)][6:]; return sum(v)/len(v),min(v)
S=[0,5,9,14,17,20,25,30]
with ThreadPoolExecutor(8) as e: R=list(e.map(one,[(p,i) for p in (1,2) for i in S]))
for p in (0,1): q=R[p*8:p*8+8]; print(f'{p+1}P mean {sum(a for a,_ in q)/8:.1f} fps, lowest {min(b for _,b in q)}',[round(a,1) for a,_ in q])
