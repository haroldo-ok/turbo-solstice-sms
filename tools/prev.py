import sys; sys.path.insert(0,'tools')
import stages, numpy as np
from PIL import Image
fix=['000','000','111','222','333','200','300','330','013','002']
W=Image.new('RGB',(4*260,8*62))
for i,t in enumerate(stages.ST):
    pal=[t['top']]+fix[1:]+[t['a'],t['b'],t['c'],'320',t['mid'],t['low']]
    pal=np.array([[85*int(c) for c in q] for q in pal],'uint8')
    W.paste(Image.fromarray(pal[stages.skyline(t['sk'])]),((i%4)*260,(i//4)*62))
W.save('build/sky.png')
