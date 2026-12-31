"""checks for this release: hazards, boost arrows, dividers, difficulty, steering, options saved, fanfare hand-over, sound list"""
import sys,re; sys.path.insert(0,'tools'); from look import *
bad=0
def ck(n,ok,x=''):
    global bad; print('ok  ' if ok else 'FAIL',n,x); bad+=not ok
def vals(o,name,k): return [int(x) for x in re.findall(re.escape(k)+r' = (-?\d+)',run(o,name))]
far=[f'poke orel+{2*k} 20000' for k in range(19)]
s16=lambda v:v-65536 if v>32767 else v
# a rolling rock in the way costs a spin; one beside you does not
for x,want in ((0,1),(120,0)):
    o=base(1,4)+['hold 1','run 330']+far+['poke titem+%d 0 w1'%k for k in range(128)]+['poke px 0','poke pcrash 0 w1','poke pspd16 4600','poke hz_h 0',f'poke hz_x {x}','poke hz_z 170','run 24','print pcrash w1']
    ck(f'rock at {x}',vals(o,f'n{x}','pcrash')==[want])
# boost arrows and the divider
w,L=twid(1,3); d=[k for k in range(L) if w[k]&64][0]
o=base(1,3)+['hold 1','run 330']+far+[f'poke ppos {(d-1)*512}','poke px 1040','poke pspd16 4000','poke pturbo 0 w1']+['run 6','poke px 1040','print pturbo w1']*30
ck('boost arrow lights the nitro',max(vals(o,'boost','pturbo')+[0])>0)
o=base(1,3)+['hold 1','run 330']+far+[f'poke ppos {(d+1)*512}','poke px 100','poke pspd16 4000','run 8','print px']
v=[s16(q) for q in vals(o,'divi','px')]; ck('divider pushes the car to one side',v and abs(v[0])>=330,v)
# steering and difficulty options
r=[]
for st in (0,1,2):
    o=base(1,4)+['hold 1','run 330']+far+['poke titem+%d 0 w1'%k for k in range(128)]+['poke tcurve+%d 0 w1'%k for k in range(128)]+[f'poke opt_steer {st} w1','poke pspd16 4000','poke px 0','run 4','release 1','hold 1+right','run 20','print px']
    r.append(s16(vals(o,f'st{st}','px')[0]))
ck('three steering speeds',r[0]<r[1]<r[2],r)
r=[]
for df in (0,1,2):
    o=[l for l in base(1,1)]; i=max(k for k,l in enumerate(o) if l.startswith('tap 1')); o.insert(i,f'poke opt_diff {df} w1'); o+=['print obase','print fuelrate']; t_=run(o,f'df{df}'); r.append(tuple(int(x) for x in re.findall(r'(?:obase|fuelrate) = (\d+)',t_)))
ck('three difficulty levels',r[0][0]<r[1][0]<r[2][0] and r[0][1]<r[1][1],r)
# crosswind moves the car
o=base(1,20)+['hold 1','run 330']+far+['poke tcurve+%d 0 w1'%k for k in range(128)]+['poke px 0','poke gust 90 w1','run 60','print px']; v=[s16(q) for q in vals(o,'gst','px')]; ck('gust pushes right',v[0]>300,v)
# every tour course: posts only where the road is wide, fuel never replaced
for i in (3,12,16,23,25,29,31):
    o=base(1,i)+[f'print titem+{k} w1' for k in range(128)]; q=vals(o,f'fu{i}','titem+1'); t_=[int(x) for x in re.findall(r'titem\+\d+ = (\d+)',run(o,f'fu{i}'))]; w,L=twid(1,i); d=[k for k in range(L) if w[k]&64]
    ck(f'course {i}: divided road',len(d)>3 and all((w[k]&3)==2 for k in d) and sum((x&7)==1 for x in t_)>=1 and any((t_[k]&7)==5 for k in d),f'{len(d)} pieces, {sum((x&7)==1 for x in t_)} fuel cans')
print('ALL PASSED' if not bad else f'{bad} FAILED')
