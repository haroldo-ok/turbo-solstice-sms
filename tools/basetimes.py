"""Autopilot alone on every tour course: the reference for target times and medals. Writes tools/basetimes.json (seconds)."""
import sys,subprocess,re,json; sys.path.insert(0,'tools'); import t
from concurrent.futures import ThreadPoolExecutor
def one(i):
    o=t.script(1,i,['waituntil pdone == 1 14000 w1','run 8','print res+4','print pcrash w1'],pre=['poke trial 1 w1','poke ghost_ok 0 w1'])
    open(f'/tmp/b{i}.txt','w').write('\n'.join(o)); r=subprocess.run(['smstest','build/solstice.sms',f'/tmp/b{i}.txt'],capture_output=True,text=True).stdout
    return [int(x) for x in re.findall(r'print: \S+ = (\d+)',r)]
with ThreadPoolExecutor(8) as e: v=list(e.map(one,range(32)))
print(v); json.dump([round(a[0]/10) for a in v],open('tools/basetimes.json','w'))
