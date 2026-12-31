"""pictures of the new things: look.py -> build/look/*.ppm and one sheet"""
import sys,subprocess,re,os; sys.path.insert(0,'tools'); import t
from PIL import Image
os.makedirs('build/look',exist_ok=True)
def run(o,name):
    f=f'/tmp/lk_{name}.txt'; open(f,'w').write('\n'.join(o)); return subprocess.run(['smstest','build/solstice.sms',f],capture_output=True,text=True).stdout
def base(pl,i): return [l for l in t.script(pl,i,[]) if not l.startswith('poke demo')]
def twid(pl,i):
    o=run(base(pl,i)+[f'print twid+{k} w1' for k in range(128)]+['print tlen w1'],f'tw{pl}{i}'); v=[int(x) for x in re.findall(r'(?:twid\+\d+|tlen) = (\d+)',o)]; return v[:128],v[128]
def go(pl,i,seg,extra,name,px=(0,0),wait=60,n=2,gap=14):
    o=base(pl,i)+['hold 1+p21','run 300',f'poke ppos {seg*512&65535}',f'poke ppos+2 {seg*512+60&65535}','poke pspd16 4700','poke pspd16+2 4700',f'poke px {px[0]}',f'poke px+2 {px[1]}']
    o+=[f'poke orel+{2*k} 20000' for k in range(19 if pl==1 else 7)] if 'clear' in extra else []
    o+=[f'run {wait}']+[e for e in extra if e!='clear']
    for k in range(n): o+=[f'run {gap}',f'screenshot build/look/{name}{k}.ppm']
    r=run(o,name); 
    if 'FAIL' in r: print(name,re.findall('FAIL.*',r)[:3])
    return [f'build/look/{name}{k}.ppm' for k in range(n)]
if __name__=='__main__':
    F=[]
    for i in (3,12,25,31):
        w,L=twid(1,i); d=[k for k in range(L) if w[k]&64]; print(i,'divided segments',d)
        if d: F+=go(1,i,max(1,d[0]-3),['clear'],f'div{i}_',px=(500,0),wait=30)
    w,L=twid(2,12); d=[k for k in range(L) if w[k]&64]; F+=go(2,12,d[0]-3,['clear'],'div2p_',px=(500,-500),wait=30) if d else []
    for i in range(2,32,4):
        w,L=twid(1,i); d=[k for k in range(L) if w[k]&128]; print(i,'landmark',d); F+=go(1,i,d[0]-4,['clear'],f'lmk{i}_',wait=20,gap=16)
    H=['poke hz_h 0','poke hz_x 40','poke hz_z 900']
    F+=go(1,5,6,H,'roll'); F+=go(1,24,8,['poke hz_h 100','poke hz_x 30','poke hz_z 1000'],'fall')
    F+=go(1,20,8,['poke gust 100 w1'],'gust'); F+=go(1,0,8,['tap 2'],'nitro',gap=20); F+=go(1,0,8,['poke hz_h 0','poke hz_x 0','poke hz_z 140'],'spin',gap=9,n=4)
    S=Image.new('RGB',(6*260,(len(F)+5)//6*196))
    for k,f in enumerate(F): S.paste(Image.open(f).resize((256,192)),(k%6*260,k//6*196))
    S.save('build/look/sheet.png'); print(len(F))
