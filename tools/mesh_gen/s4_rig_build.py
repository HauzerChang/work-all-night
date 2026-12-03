"""S4 rig_v1:九尾焰蓮 19 切件 + rest 層 → Spine 3.8 json/atlas/png + Idle 動畫。
用法: python tools/mesh_gen/s4_rig_build.py [--params params.json] [--out DIR]
座標:圖像 (x,y 向下, 460x898) → spine (x-230, 898-y)。
動畫參數全在 PARAMS(可被 --params 覆寫),供迭代調整。
"""
import json, cv2, numpy as np, os, argparse, math
R='tools/mesh_gen/s4_data/chunk60/'
D=R+'rig_v1/layers/' if os.path.exists(R+'rig_v1/layers/manifest.json') else R+'cut_sam_v5_filled/'  # 有底層補墊就用
W0,H0=460,898
def sp(x,y): return (x-W0/2, H0-y)

# ---------- 骨架(圖像座標 pivot) ----------
BONES=[  # name, parent, pivot(img)
 ('root',None,(230,898)),
 ('hip','root',(258,372)),
 ('chest','hip',(282,300)),
 ('neck','chest',(282,212)),
 ('head','neck',(283,175)),
 ('ears','head',(276,70)),
 ('hair_main','head',(262,110)),
 ('hair_fl','head',(248,95)),
 ('hair_fr','head',(330,100)),
 ('earrings','head',(324,148)),
 ('choker','neck',(276,186)),
 ('arm_l','chest',(236,248)),
 ('hand_l','arm_l',(170,440)),
 ('arm_r','chest',(345,236)),
 ('hand_r','arm_r',(405,470)),
 ('skirt','hip',(275,365)),
 ('tag','hip',(352,415)),
 ('sash','hip',(215,500)),
 ('leg_l','hip',(228,455)),
 ('leg_r','hip',(290,490)),
 ('tails','hip',(215,520)),
 ('tails_r','hip',(330,520)),
]
# ---------- 部件 → 骨頭;draw order 由後往前 ----------
PART_BONE={'head':'head','fox_ears':'ears','hair_front_left':'hair_fl','hair_front_right':'hair_fr',
 'hair_main':'hair_main','earrings':'earrings','choker':'choker','sleeve_left':'arm_l','hand_left':'hand_l',
 'hand_right':'hand_r','belt':'hip','skirt':'skirt','tag_pendant':'tag','sash_train':'sash',
 'leg_left':'leg_l','leg_right':'leg_r','boot_left':'leg_l','boot_right':'leg_r','tails_mass':'tails',
 'rest_torso':'chest','rest_sleeve_r':'arm_r','rest_tails_r':'tails_r'}
BACK=['rest_tails_r','tails_mass','rest_torso','rest_sleeve_r']

# ---------- Idle 參數(迭代調這裡) ----------
PARAMS={
 'dur':3.0,
 # bone: {rotate:amp(deg), phase:(0..1 cycle lag), ty: px, sy: scale amp}
 'hip':{'ty':2.0,'phase':0.0},
 'chest':{'rotate':0.8,'sy':0.012,'phase':0.05},
 'neck':{'rotate':0.8,'phase':0.10},
 'head':{'rotate':1.2,'phase':0.15},
 'hair_main':{'rotate':1.6,'phase':0.25},
 'hair_fl':{'rotate':3.0,'phase':0.30},'hair_fr':{'rotate':3.0,'phase':0.32},
 'earrings':{'rotate':5.0,'phase':0.35},
 'arm_l':{'rotate':1.2,'phase':0.15},'hand_l':{'rotate':1.5,'phase':0.25},
 'arm_r':{'rotate':-1.2,'phase':0.15},'hand_r':{'rotate':-1.5,'phase':0.25},
 'skirt':{'rotate':0.6,'phase':0.20},'tag':{'rotate':4.0,'phase':0.35},
 'sash':{'rotate':1.5,'phase':0.30},
 'tails':{'rotate':2.5,'phase':0.20},'tails_r':{'rotate':-2.5,'phase':0.45},
 'ears':{'twitch':6.0,'at':0.55},
}

REST=None

def split_rest(rest):
    a=rest[:,:,3]; yy,xx=np.mgrid[:H0,:W0]
    OV=8  # 切線兩側互相重疊,轉動時直線接縫不裂
    tails_r=(yy>520-OV)&(a>0)
    sleeve_r=(yy<=520)&(xx>338-OV)&(yy>225)&(a>0)
    torso=(a>0)&(yy<=520)&~((xx>338+OV)&(yy>225))
    return {'rest_torso':torso,'rest_sleeve_r':sleeve_r,'rest_tails_r':tails_r}

def crop(full,mask=None):
    im=full.copy()
    if mask is not None and mask.dtype!=bool: im[:,:,3]=np.round(im[:,:,3]*np.clip(mask,0,1)).astype(np.uint8)  # chunk347:float = 羽化
    elif mask is not None: im[:,:,3]=np.where(mask,im[:,:,3],0)
    ys,xs=np.where(im[:,:,3]>0)
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    return im[y0:y1,x0:x1],(int(x0),int(y0))

def key(t,**v):
    d={'time':round(t,4)}; d.update(v); return d

def build(params,out):
    os.makedirs(out,exist_ok=True)
    m=json.load(open(D+'manifest.json'))
    parts={}
    for p in m['parts']:
        parts[p['id']]=(cv2.imread(D+p['file'],-1),tuple(p['offset']),p['z'])
    rest=cv2.imread(REST or R+'rig_v1/rest_fg.png',-1)  # chunk345:REST 可由 build_v2 cfg 'rest_fg' 覆寫
    for k,msk in split_rest(rest).items():
        im,off=crop(rest,msk); parts[k]=(im,off,99)
    # atlas shelf pack
    names=list(parts); order=sorted(names,key=lambda n:-parts[n][0].shape[0])
    pw=1024; x=y=sh=0; pos={}
    for n in order:
        h,w=parts[n][0].shape[:2]
        if x+w+2>pw: x=0; y+=sh+2; sh=0
        pos[n]=(x,y); x+=w+2; sh=max(sh,h)
    ph=y+sh; ph=1<<(ph-1).bit_length()
    page=np.zeros((ph,pw,4),np.uint8)
    for n,(px,py) in pos.items():
        im=parts[n][0]; page[py:py+im.shape[0],px:px+im.shape[1]]=im
    cv2.imwrite(out+'/jiuwei.png',page)
    at=['','jiuwei.png',f'size: {pw},{ph}','format: RGBA8888','filter: Linear,Linear','repeat: none']
    for n in names:
        h,w=parts[n][0].shape[:2]; px,py=pos[n]
        at+= [n,'  rotate: false',f'  xy: {px}, {py}',f'  size: {w}, {h}',f'  orig: {w}, {h}','  offset: 0, 0','  index: -1']
    open(out+'/jiuwei.atlas','w').write('\n'.join(at)+'\n')
    # bones
    world={}; bones=[]
    for n,par,pv in BONES:
        wx,wy=sp(*pv); world[n]=(wx,wy)
        b={'name':n}
        if par: b['parent']=par; b['x']=round(wx-world[par][0],2); b['y']=round(wy-world[par][1],2)
        bones.append(b)
    # slots draw order back→front
    front=sorted([n for n in names if n not in BACK],key=lambda n:-parts[n][2])
    draw=BACK+front
    slots=[{'name':n,'bone':PART_BONE[n],'attachment':n} for n in draw]
    skin={}
    for n in draw:
        im,(ox,oy),_=parts[n]; h,w=im.shape[:2]
        cx,cy=sp(ox+w/2,oy+h/2); bx,by=world[PART_BONE[n]]
        skin[n]={n:{'x':round(cx-bx,2),'y':round(cy-by,2),'width':w,'height':h}}
    # idle animation: 4 keys per cycle, sine-like via bezier ease
    dur=params['dur']; EZ={'curve':0.36,'c2':0,'c3':0.64,'c4':1}
    def wave(amp,phase,field):
        # 極值在 phase、phase+0.5;用 0/0.25/0.5/0.75/1 相位取樣 → 平移
        ks=[]
        pts=[(((i*0.25)+phase)%1.0, amp*math.sin(2*math.pi*i*0.25)) for i in range(4)]
        # 補首尾,讓 loop 閉合
        val=lambda u: amp*math.sin(2*math.pi*(u-phase))
        times=sorted(set([0.0,1.0]+[((phase+i*0.25)%1.0) for i in range(4)]))
        for t in times:
            v=round(val(t),3)
            k={'time':round(t*dur,4), field: v}
            ks.append(k)
        for k in ks[:-1]: k.update(EZ)
        return ks
    tl={}
    for bn,pr in params.items():
        if bn=='dur' or not isinstance(pr,dict): continue
        t={}
        if 'rotate' in pr: t['rotate']=wave(pr['rotate'],pr['phase'],'angle')
        if 'ty' in pr:
            ks=wave(pr['ty'],pr['phase'],'y'); [k.__setitem__('x',0) for k in ks]; t['translate']=ks
        if 'sy' in pr:
            ks=wave(pr['sy'],pr['phase'],'y'); [ (k.__setitem__('y',round(1+k['y'],4)),k.__setitem__('x',1)) for k in ks]; t['scale']=ks
        if 'twitch' in pr:
            a=pr['at']*dur; A=pr['twitch']
            t['rotate']=[key(0,angle=0),key(a,angle=0),key(a+0.08,angle=A),key(a+0.2,angle=-A*0.4),key(a+0.34,angle=0),key(dur,angle=0)]
        if t: tl[bn]=t
    sk={'skeleton':{'hash':'jiuwei_rig_v1','spine':'3.8.99','x':-W0/2,'y':0,'width':W0,'height':H0,'images':'./'},
        'bones':bones,'slots':slots,'skins':[{'name':'default','attachments':skin}],
        'animations':{'Idle':{'bones':tl}}}
    json.dump(sk,open(out+'/jiuwei.json','w'),ensure_ascii=False,separators=(',',':'))
    return sk

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--params'); ap.add_argument('--out',default=R+'rig_v1/spine')
    a=ap.parse_args(); P=dict(PARAMS)
    if a.params: 
        for k,v in json.load(open(a.params)).items(): P[k]=v
    sk=build(P,a.out); print('bones',len(sk['bones']),'slots',len(sk['slots']),'anim bones',len(sk['animations']['Idle']['bones']))
