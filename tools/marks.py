"""One big invented landmark for each island, drawn on a 160x192 canvas in the sprite palette."""
import math
from PIL import Image, ImageDraw
BLK,DG,LG,WH,DR,RD,YE,BL,DB,SA,SB,SC,OR=range(1,14)
def mark(n):
    im=Image.new('L',(160,192),0); d=ImageDraw.Draw(im); P=d.polygon;Q=d.rectangle;E=d.ellipse;L=d.line
    if n==0:      # giant spiral shell on a plinth
        Q([30,168,130,191],fill=LG); Q([30,168,130,174],fill=WH); E([14,40,146,176],fill=OR); E([34,54,136,160],fill=YE); E([54,72,126,146],fill=OR); E([70,86,114,132],fill=WH); E([82,98,102,118],fill=RD); P([(14,110),(0,176),(60,172)],fill=OR)
    elif n==1:    # balanced rock
        P([(40,191),(60,110),(100,110),(120,191)],fill=SC); P([(82,110),(100,110),(120,191),(96,191)],fill=DR); E([10,16,150,116],fill=OR); E([26,60,146,114],fill=SC); L([20,60,140,54],fill=DR,width=7); L([30,84,130,80],fill=DR,width=5); E([40,26,90,50],fill=YE)
    elif n==2:    # carved timber giant holding a lantern
        Q([44,60,116,191],fill=SC); Q([96,60,116,191],fill=OR); Q([36,16,124,72],fill=SC); Q([52,34,68,48],fill=YE); Q([92,34,108,48],fill=YE); P([(80,44),(68,62),(92,62)],fill=OR); Q([30,4,130,20],fill=SB); Q([10,92,44,106],fill=SC); Q([4,106,30,140],fill=YE); Q([4,104,30,110],fill=BLK); [Q([52,y,108,y+6],fill=BLK) for y in (96,124,152)]
    elif n==3:    # ice gate with a bell
        P([(8,191),(20,30),(36,6),(54,40),(54,191)],fill=SA); P([(106,191),(106,40),(124,6),(140,30),(152,191)],fill=SA); P([(36,6),(54,40),(54,191),(42,191)],fill=WH); P([(124,6),(140,30),(152,191),(136,191)],fill=WH); Q([44,48,116,66],fill=WH); Q([44,62,116,66],fill=LG); P([(80,66),(60,120),(100,120)],fill=YE); E([72,114,88,130],fill=OR)
    elif n==4:    # sky wheel
        P([(80,80),(40,191),(54,191),(80,108),(106,191),(120,191)],fill=LG); d.arc([10,10,150,150],0,360,fill=RD,width=9); [L([80,80,80+64*math.cos(a),80+64*math.sin(a)],fill=WH,width=3) for a in [i*math.pi/4 for i in range(8)]]
        for i in range(8): x=80+66*math.cos(i*math.pi/4); y=80+66*math.sin(i*math.pi/4); E([x-13,y-9,x+13,y+15],fill=(YE,BL,SA,OR)[i%4])
        E([70,70,90,90],fill=YE)
    elif n==5:    # stranded ship
        P([(4,130),(150,104),(134,176),(30,191)],fill=RD); P([(4,130),(150,104),(148,120),(8,146)],fill=WH); Q([64,70,116,116],fill=LG); Q([72,78,84,90],fill=YE); Q([94,76,106,88],fill=BLK); P([(76,28),(100,24),(104,70),(80,72)],fill=OR); Q([78,34,102,44],fill=BLK); L([30,30,36,130],fill=SC,width=7); L([14,52,56,48],fill=SC,width=5)
    elif n==6:    # horned skull, eyes alight
        E([24,50,136,150],fill=WH); Q([50,136,110,176],fill=WH); E([40,82,72,116],fill=BLK); E([88,82,120,116],fill=BLK); E([48,92,64,108],fill=RD); E([96,92,112,108],fill=RD); P([(80,112),(70,134),(90,134)],fill=BLK); P([(34,70),(0,8),(22,20),(58,56)],fill=LG); P([(126,70),(160,8),(138,20),(102,56)],fill=LG); [Q([x,156,x+4,178],fill=BLK) for x in (60,72,84,96)]; P([(20,191),(50,170),(110,170),(140,191)],fill=DG)
    else:         # listening tower with a ring
        P([(66,191),(74,60),(86,60),(94,191)],fill=WH); P([(80,60),(86,60),(94,191),(82,191)],fill=LG); d.arc([10,20,150,84],0,360,fill=SC,width=10); d.arc([18,26,142,78],0,180,fill=OR,width=5); E([62,28,98,64],fill=BL); E([68,32,82,44],fill=WH); Q([54,176,106,191],fill=DG); Q([76,4,82,30],fill=RD)
    return im
if __name__=='__main__':
    import numpy as np
    pal=np.array([(90,130,90)]+[tuple(85*c for c in q) for q in [(0,0,0),(1,1,1),(2,2,2),(3,3,3),(2,0,0),(3,0,0),(3,3,0),(0,1,3),(0,0,2),(0,3,1),(0,1,0),(2,1,0),(3,2,0)]],'uint8')
    S=Image.new('RGB',(8*164,196))
    for i in range(8): S.paste(Image.fromarray(pal[np.array(mark(i))]),(i*164,0))
    S.save('build/marks.png')
