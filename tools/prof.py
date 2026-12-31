"""profile: prof.py players stage  -> inclusive cycles per routine, race bank included"""
import sys,re,subprocess,glob; sys.path.insert(0,'tools'); import t
pl,st=int(sys.argv[1]),int(sys.argv[2])
o=[l for l in t.script(pl,st,[]) if not l.startswith('poke demo')]+['hold 1+p21']
z=['poke px 0','poke px+2 0','run 24']
o+=z*12+['cgstart']+z*10+['cgstop','cgdump build/cg.out']
open('/tmp/pp.txt','w').write('\n'.join(o)); subprocess.run(['smstest','build/solstice.sms','/tmp/pp.txt'],capture_output=True)
sym={}
for f in glob.glob('build/*.rst'):
    if re.search(r'/(ui|ui2)\.rst',f): continue
    for l in open(f,errors='replace'):
        m=re.match(r'\s+([0-9A-F]{6,8})\s+\d+\s+(_\w+):+',l) or re.match(r'\s+([0-9A-F]{4})\s+\d+\s+(_\w+):+',l)
        if m:
            a=int(m[1],16)
            if a>=0x30000: continue
            if a>0xffff: a&=0xffff
            if a<0x8000: sym[a]=m[2][1:]
open('/tmp/r.noi','w').write(''.join(f'DEF _{n} 0x{a:X}\n' for a,n in sorted(sym.items())))
P=glob.glob('/root/.claude/skills/**/prof2.py',recursive=True)[0]
r=subprocess.run(['python3',P,'build/cg.out','/tmp/r.noi','--frames','240','--top','44'],capture_output=True,text=True); print(r.stdout[-9000:],r.stderr[-500:])
