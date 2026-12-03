import sys
from PIL import Image, ImageDraw, ImageFont
src,out,x0,y0,x1,y1=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); sc=float(sys.argv[7]) if len(sys.argv)>7 else 1
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
d=ImageDraw.Draw(im,'RGBA'); f=ImageFont.truetype('arial.ttf',12)
for x in range((x0//50+1)*50,x1,50):
    X=(x-x0)*sc; d.line([(X,0),(X,im.height)],fill=(0,0,0,60))
    for y in range((y0//50+1)*50,y1,50): d.text((X+2,(y-y0)*sc+1),f'{x},{y}',fill=(0,0,0,255),font=f)
for y in range((y0//50+1)*50,y1,50):
    Y=(y-y0)*sc; d.line([(0,Y),(im.width,Y)],fill=(0,0,0,60))
im.save(out)
