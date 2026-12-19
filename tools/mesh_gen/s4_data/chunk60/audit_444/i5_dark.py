"""chunk444 (i5) r3:71 暗像素是「尾巴外緣抗鋸齒/輪廓」還是「髮間暗底」?量到 tails α 邊界距離 + 與原圖背景暗區連通。
另做正對照:把 hair_main 的暗內(L<45、離 hair α 邊 >3px)當「髮間暗底」樣本,看同指標分佈。"""
import sys,json,cv2,numpy as np
L,VN,OUT=sys.argv[1:4]
m={p['id']:p for p in json.load(open(L+'/manifest.json'))['parts']}
def can(n):
  P=m[n];im=cv2.imread(L+'/'+P['file'],-1);c=np.zeros((898,460,4),np.uint8);x,y=P['offset'];c[y:y+im.shape[0],x:x+im.shape[1]]=im;return c
V=np.load(VN);t=can('tails_mass')
lt=cv2.cvtColor(np.ascontiguousarray(t[:,:,:3]),cv2.COLOR_BGR2LAB)
D=V&(lt[:,:,0]<45)
dist=cv2.distanceTransform((t[:,:,3]>=128).astype(np.uint8),cv2.DIST_L2,3)
# 尾毛內部的暗(深 >3px)vs 邊緣
d=dist[D]
fur=V&(lt[:,:,0]>=45)
r={'dark':int(D.sum()),'dist_to_alpha_edge_pct':np.percentile(d,[10,50,90]).round(1).tolist(),'dark_within_3px':round(float((d<=3).mean()),3),
   'fur_dist_pct':np.percentile(dist[fur],[10,50,90]).round(1).tolist()}
json.dump(r,open(OUT,'w'),indent=1);print(json.dumps(r))
