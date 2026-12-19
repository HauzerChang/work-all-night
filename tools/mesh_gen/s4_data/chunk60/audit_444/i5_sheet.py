"""chunk444:i5 區域目視 sheet。python i5_sheet.py <layers> <Q/tag> <vis.npy> <out.png> [frames anim:idx,...]"""
import sys,json,cv2,numpy as np
L,QT,VN,OUT=sys.argv[1:5]; FR=(sys.argv[5] if len(sys.argv)>5 else 'Idle:3,Idle:6,Head_Tilt:6,Arm_Sway:12,Tail_Swish:12').split(',')
y0,y1,x0,x1=268,358,6,96; Z=5
vis=np.load(VN); man={p['id']:p for p in json.load(open(L+'/manifest.json'))['parts']}
def part(n):
  P=man[n];im=cv2.imread(L+'/'+P['file'],-1);c=np.zeros((898,460,4),np.uint8);x,y=P['offset'];h,w=im.shape[:2];c[y:y+h,x:x+w]=im;return c
def onbg(c):
  a=c[:,:,3:4]/255.;bg=np.full(c.shape[:2]+(3,),(60,200,60),float);return (c[:,:,:3]*a+bg*(1-a)).astype(np.uint8)
def crop(im): return cv2.resize(im[y0:y1,x0:x1],None,fx=Z,fy=Z,interpolation=cv2.INTER_NEAREST)
src=cv2.imread('assets/jiuwei_yanlian_char_crop.png')
tiles=[('orig',src),('tails',onbg(part('tails_mass'))),('hair_main',onbg(part('hair_main'))),('hair_under',onbg(part('hair_under')))]
ov=src.copy();ov[vis]=(0,0,255);tiles.append(('mask',cv2.addWeighted(src,.5,ov,.5,0)))
for f in FR:
  an,i=f.split(':');im=cv2.imread(f'{QT}/{an}/fr/f{int(i):02d}.png',-1)
  if im.shape[2]==4: im=onbg(im)
  tiles.append((f,im))
row=[]
for t,im in tiles:
  c=crop(im).copy();cv2.putText(c,t,(4,18),0,.6,(255,255,255),2);row.append(c)
while len(row)%5: row.append(np.zeros_like(row[0]))
g=np.vstack([np.hstack(row[i:i+5]) for i in range(0,len(row),5)]);cv2.imwrite(OUT,g);print(g.shape)
