import sys
from PIL import Image
fs=sys.argv[2:]; n=3 if len(fs)>4 else 2
W=[Image.open(f).convert('RGB') for f in fs]; w,h=256,192
S=Image.new('RGB',(n*(w+4),(len(W)+n-1)//n*(h+4)),(60,60,60))
for i,im in enumerate(W):
    ox=(im.width-w)//2; oy=(im.height-h)//2; S.paste(im.crop((ox,oy,ox+w,oy+h)),((i%n)*(w+4),(i//n)*(h+4)))
S.resize((S.width*2,S.height*2),0).save(sys.argv[1])
