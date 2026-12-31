"""Autopilot against every boss, in the starter car and in the sort of car a player would have by then."""
import sys,subprocess,re; sys.path.insert(0,'tools'); import t
from concurrent.futures import ThreadPoolExecutor
def boss(a):
    b,up=a
    pre=[f'poke boss {b+1} w1','poke crs+0 1 w1','poke crs+4 4 w1']+([f'poke upg+{k} {(b+5-k)//5} w1' for k in range(5)]+[f'poke carsel {b+1 if b else 0} w1'] if up else [])
    f=f'/tmp/boss{b}{up}.txt'; open(f,'w').write('\n'.join(t.script(1,b*4+3,['waituntil pdone == 1 14000 w1','print prank w1','print tsec','print orel s16'],pre=pre)))
    r=subprocess.run(['smstest','build/solstice.sms',f],capture_output=True,text=True).stdout
    return [int(x) for x in re.findall(r'print: \S+ = (-?\d+)',r)]
with ThreadPoolExecutor(8) as e: v=list(e.map(boss,[(b,u) for u in (0,1) for b in range(8)]))
print('starter car  [place, sec, boss lead]',v[:8]); print('earned car   ',v[8:])
