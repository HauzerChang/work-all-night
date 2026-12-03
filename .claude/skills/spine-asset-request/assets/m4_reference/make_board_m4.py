"""產生 Symbol_M4 的動態規劃看板內容(annotate_data/_boards/m4/plan.json)。
python scripts/make_board_m4.py   (在 m4/ 底下執行)
"""
import os, sys, json
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'tools', 'annotate')); sys.path.insert(0, HERE)
import board
from geo import PIVOT, FANG_TIP
board.set_root(PROJ)

M4 = os.path.join(PROJ, 'm4')
names = ['bg'] + [p['id'] for p in json.load(open(os.path.join(HERE, 'seeds.json'), encoding='utf-8'))['parts']]
lab = cv2.imread(os.path.join(M4, 'seg', 'r9', 'labels.png'), -1)
ZH = {'fang_L': '左倒牙', 'fang_R': '右倒牙', 'head': '頭', 'shell': '背甲', 'L1': '左腳1', 'L2': '左腳2', 'L3': '左腳3', 'R1': '右腳1', 'R2': '右腳2', 'R3': '右腳3'}
COL = {'fang_L': '#ffe14d', 'fang_R': '#ffe14d', 'head': '#c04bff', 'shell': '#28d7ff', 'L1': '#3ddc5c', 'L2': '#ff9a1f', 'L3': '#ff3b3b',
       'R1': '#3ddc5c', 'R2': '#ff9a1f', 'R3': '#ff3b3b'}


def outline(mask, eps=3, min_area=400):
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [cv2.approxPolyDP(c, eps, True)[:, 0, :].tolist() for c in cs if cv2.contourArea(c) >= min_area]


parts_sketch = []
for pid in ('shell', 'head', 'L1', 'L2', 'L3', 'R1', 'R2', 'R3', 'fang_L', 'fang_R'):
    for poly in outline(lab == names.index(pid)):
        parts_sketch.append({'type': 'poly', 'color': COL[pid], 'width': 3, 'fillA': 0.18, 'points': poly, 'label': ZH[pid]})

user = json.load(open(os.path.join(PROJ, 'annotate_data', 'Symbol_M4', 'latest_user.json'), encoding='utf-8'))
fang_sketch = [s for s in user['strokes']]
for k in ('fang_L', 'fang_R'):
    (x, y), (tx, ty) = PIVOT[k], FANG_TIP[k]
    fang_sketch.append({'type': 'ellipse', 'color': '#3ddc5c', 'width': 5, 'points': [[x - 14, y - 14], [x + 14, y + 14]]})
    fang_sketch.append({'type': 'arrow', 'color': '#28d7ff', 'width': 4, 'points': [[tx, ty], [tx + (-40 if k == 'fang_L' else 40), ty - 6]], 'label': '張開'})

gpt_sketch = []
for rec, task, lbl, col in (('round1', 'shell_rim', 'GPT 背甲前緣', '#28d7ff'), ('round1', 'belly', 'GPT 腹部', '#ff9a1f'), ('round3', 'mouth2', 'GPT 嘴腔（倒牙版）', '#ff3b3b')):
    m = np.load(os.path.join(M4, 'bridge', rec, f'm4_{task}_mask_full.npy'))
    for i, poly in enumerate(outline(m, eps=2, min_area=150)):
        gpt_sketch.append({'type': 'poly', 'color': col, 'width': 3, 'fillA': 0.35, 'points': poly, 'label': lbl if i == 0 else ''})

xr = json.load(open(os.path.join(M4, 'xval', 'r26', 'report.json'), encoding='utf-8'))
art_sketch = []
for b in xr['ownership_errors'][:6]:
    x0, y0, x1, y1 = b['bbox']
    art_sketch.append({'type': 'rect', 'color': '#ff3b3b', 'width': 4, 'points': [[x0, y0], [x1, y1]], 'fillA': 0.12,
                       'label': f"{ZH.get(b['i_said'], b['i_said'])}→{'核心暗層' if b['art_says'] == 'under' else ZH.get(b['art_says'], b['art_says'])}"})

plan = {
    'title': 'Symbol_M4 機關蛛｜動態規劃看板',
    'image': 'Symbol_M4.png',
    'focus': 'g2',
    'message': ('目前在【關卡 2 動態審核】。\n'
                '1. 中間是動態預覽：拖時間軸或點下方拍點；有意見就按「📌 釘留言」、暫停在那一幀點畫面寫下來。\n'
                '2. 右邊回答「倒牙張開角度」這一題，並批准或退回動作與接縫兩項。\n'
                '3. 左邊是原圖，「在圖上看」會把對應的範圍畫上去；要補充結構可以直接在左邊畫線、送給 Claude。\n'
                '關卡 1 是已確認的結構紀錄；關卡 3 等前面完成再批准。回覆都會自動存，全部完成後回對話說一聲即可。'),
    'spine': {
        'anim': 'win', 'pma': False, 'half': 70.0, 'default': 'r26',
        'world_to_image': {'ox': 554, 'oy': 488, 'unit': 0.0891},
        'beats': [{'t': 0.10, 'label': '蓄力'}, {'t': 0.24, 'label': '張開'}, {'t': 0.52, 'label': '再張'}, {'t': 0.60, 'label': '踏步完'}, {'t': 0.80, 'label': '回位'}],
        'versions': [
            {'id': 'r26', 'label': '第26輪（目前交付，倒牙張 14°）', 'json': 'output/Symbol_M4/symbol_m4.json', 'atlas': 'output/Symbol_M4/symbol_m4.atlas',
             'note': '倒牙尖盤面位移 3.9px'},
            {'id': 'r27_18', 'label': '試做：倒牙張 18°', 'json': 'output/board/m4_fang18/symbol_m4.json', 'atlas': 'output/board/m4_fang18/symbol_m4.atlas',
             'note': '倒牙尖盤面位移 5.3px，兩尖最近 28px'},
        ]},
    'gates': [
        {'id': 'g1', 'title': '關卡 1　結構確認', 'status': 'approved', 'detail': '開工前和負責人員確認的結構（12/03 已確認，留作紀錄）。',
         'items': [
             {'id': 'parts', 'type': 'check', 'status': 'approved', 'title': '部件清單（10 件＋腹部陰影＋特效 4 層）',
              'detail': '背甲、頭、左右倒牙、六隻腳（每隻一層、2 骨 mesh）、腹部陰影；特效：眼光×2、玉紋光、掃光。',
              'image': 'Symbol_M4.png', 'sketch': parts_sketch},
             {'id': 'fang', 'type': 'check', 'status': 'approved', 'title': '倒牙結構：尖端在上、支點在刃中段',
              'detail': '黃線＝倒牙尖（使用者 12/03 標）、綠圈＝轉動支點。張開時倒牙尖往外分、咬合時往中間夾。',
              'image': 'Symbol_M4.png', 'sketch': fang_sketch},
             {'id': 'pref', 'type': 'info', 'title': '偏好', 'detail': '預覽一律不勾預乘 Alpha；一律繁體中文；動作節奏 12/02 已定案。'},
         ]},
        {'id': 'g2', 'title': '關卡 2　動態審核（第 26 輪）', 'detail': '確認動作和接縫。不滿意的地方請在預覽上釘留言。',
         'items': [
             {'id': 'q_angle', 'type': 'question', 'title': '倒牙張開角度', 'recommend': 'a', 't': 0.27,
              'detail': '支點移到刃中段後，倒牙尖的擺動半徑變小。14° 在盤面上位移 3.9px（我原訂門檻 5px）；18° 可到 5.3px，但張開時左倒牙尖會多蓋到左眼。',
              'options': [
                  {'id': 'a', 'label': '維持 14°（目前交付）', 'detail': '你 12/03 確認過的版本', 'version': 'r26', 't': 0.27},
                  {'id': 'b', 'label': '改成 18°', 'detail': '動作較明顯；所有驗收都過', 'version': 'r27_18', 't': 0.27}]},
             {'id': 'motion', 'type': 'check', 'title': '整體動作', 'version': 'r26', 't': 0.0,
              'detail': '蓄力 → 撐起＋頭前撲＋倒牙張開 → 0.34 咬合（♪clack）→ 掃光、玉紋亮、三腳步態踏步 → 0.80 回位＝靜態圖。'},
             {'id': 'seams', 'type': 'check', 'title': '接縫與補圖', 'version': 'r26', 't': 0.27,
              'detail': '倒牙張開露出的嘴腔、腳張開露出的腹部、頭前撲露出的背甲前緣，都換成 GPT 補圖。「在圖上看」會標出 GPT 畫的範圍。',
              'image': 'Symbol_M4.png', 'sketch': gpt_sketch},
         ]},
        {'id': 'g3', 'title': '關卡 3　交付驗收', 'detail': '前兩關批准後再看這裡。',
         'items': [
             {'id': 'files', 'type': 'check', 'title': '交付檔（第 26 輪）',
              'detail': 'output/Symbol_M4/：symbol_m4.json／.atlas／.png、Symbol_M4_預覽.html、Symbol_M4_分層.psd（34 層）\noutput/Symbol_M4_spine.zip'},
             {'id': 'q_next', 'type': 'question', 'title': '下一步：照美術拆法重做 M4？', 'recommend': 'a',
              'detail': ('美術的 PSD 和目前版本可見部分 95.8% 一致；主要差在「身體核心暗層」（嘴腔、內牙、腳根陰影）、眼睛獨立、腳分三段、倒牙後的安裝臂。'
                         '「在圖上看」標出歸屬不同的區域。'),
              'image': 'Symbol_M4.png', 'sketch': art_sketch,
              'options': [
                  {'id': 'a', 'label': '用美術 PSD 的 25 層重建 spine', 'detail': '品質最好；動作沿用目前節奏，骨架要重綁'},
                  {'id': 'b', 'label': '維持目前第 26 輪', 'detail': '不再改'}]},
         ]},
    ],
}
print(board.write_plan('m4', plan))
print(json.dumps({'parts_polys': len(parts_sketch), 'gpt_polys': len(gpt_sketch), 'art_rects': len(art_sketch)}))
