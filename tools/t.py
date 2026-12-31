"""build a smstest script that starts one tour place through the course forge. t.py players stage(0-31) tail-file [dial=value ...]"""
import sys
sys.path.insert(0,'tools'); import stages
def script(pl,i,tail,over={},pre=[]):
    t=stages.ST[i]['cv']; dials=[t[0],i>>2]+list(t[1:])+[min(7,(i>>2)*3//4+(i&3)//2),(i*37+11)&255,i&3]
    for k,v in over.items(): dials[k]=v
    o=['symbols build/game.noi','run 110']; T=lambda b,n=8:o.extend([f'tap {b}',f'run {n}'])
    T('1',90)
    for _ in range(5): T('down')
    if pl==2: T('down'); T('1',90); T('up')
    T('1',90)
    o+=[f'poke crs+{k} {v} w1' for k,v in enumerate(dials)]
    for _ in range(4): T('up')
    T('1',70); o+=pre; T('1',70)
    if pl==2: T('1')
    return o+['poke demo 2 w1','waituntil gst == 1 900 w1']+tail
if __name__=='__main__':
    ov=dict((int(a),int(b)) for a,b in (q.split('=') for q in sys.argv[4:]))
    print('\n'.join(script(int(sys.argv[1]),int(sys.argv[2]),open(sys.argv[3]).read().split('\n'),ov)))
