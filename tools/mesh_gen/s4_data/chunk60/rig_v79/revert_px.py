# chunk429 r8:hfr crack_reown(chunk428)在 (322–324,183–184) 留 head/hfr 2+2px 碎塊 → AC12g 5px>4(四動畫)。
# 這 4 個位置 head、hair_front_right 兩層還原 v76 值(setup 合成 = v76 → 不變)。python revert_px.py <layers>
import sys,json,cv2,numpy as np
D='tools/mesh_gen/s4_data/chunk60/'; L=sys.argv[1]
m=json.load(open(L+'/manifest.json'));P={p['id']:p for p in m['parts']}
for s in ['head','hair_front_right']:
    p=P[s]; a=cv2.imread(D+'rig_v76/layers_final/'+p['file'],-1); f=L+'/'+p['file']; b=cv2.imread(f,-1); x,y=p['offset']
    b[183-y:185-y,322-x:325-x]=a[183-y:185-y,322-x:325-x]; cv2.imwrite(f,b)
