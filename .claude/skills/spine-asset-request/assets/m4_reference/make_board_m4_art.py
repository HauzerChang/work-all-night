"""M4 看板第二階段:美術版重建(12/03 看板決定)待審。python scripts/make_board_m4_art.py"""
import os, sys, json
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); M4 = os.path.join(PROJ, 'm4')
sys.path.insert(0, os.path.join(PROJ, 'tools', 'annotate')); sys.path.insert(0, HERE)
import board
board.set_root(PROJ)
plan, resp = board.read('m4')
# 舊關卡留作紀錄:標成已批准、收合
for g in plan['gates']:
    g['status'] = 'approved'; g['title'] = g['title'].replace('（第 26 輪）', '（第 26 輪，已完成）')
    for it in g['items']:
        if it['type'] != 'info': it['status'] = 'approved'
plan['gates'][1]['items'][0]['detail'] += '\n→ 你選了 18°，並備註「蓄力時兩支牙上移、收尾回位」。'
plan['gates'][2]['items'][1]['detail'] = '→ 你選了「用美術 PSD 的 25 層重建」，見下方關卡 4、5。'

def outline(mask, eps=2, min_area=80):
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [cv2.approxPolyDP(c, eps, True)[:, 0, :].tolist() for c in cs if cv2.contourArea(c) >= min_area]
L = os.path.join(M4, 'layers_art'); man = json.load(open(os.path.join(L, 'manifest.json'), encoding='utf-8')); G = json.load(open(os.path.join(L, 'art_geo.json')))
def full_alpha(file, off):
    im = cv2.imread(os.path.join(L, file), -1); c = np.zeros((1111, 1108), bool); c[off[1]:off[1] + im.shape[0], off[0]:off[0] + im.shape[1]] = im[:, :, 3] > 60; return c
bk = json.load(open(os.path.join(L, 'root_backing.json')))
bk_sketch = [{'type': 'poly', 'color': '#ff3b3b', 'width': 3, 'fillA': 0.45, 'points': p, 'label': 'AI 補的墊底' if i == 0 else ''} for i, p in enumerate(outline(full_alpha('root_backing.png', bk['offset'])))]
joint_sketch = []
COL = {'L': '#3ddc5c', 'R': '#ff9a1f'}
for lg, g in G['legs'].items():
    pts = [g['root'], g['knee']] + ([g['ankle']] if g['segments'] == 3 else []) + [g['tip']]
    joint_sketch.append({'type': 'line', 'color': COL[lg[0]], 'width': 4, 'points': pts, 'label': lg})
    for q in pts[:-1]:
        joint_sketch.append({'type': 'ellipse', 'color': '#ffffff', 'width': 3, 'points': [[q[0] - 9, q[1] - 9], [q[0] + 9, q[1] + 9]]})
for f in ('fang_L', 'fang_R'):
    p = json.load(open(os.path.join(HERE, 'seeds.json'), encoding='utf-8'))
from geo import PIVOT
for f in ('fang_L', 'fang_R'):
    x, y = PIVOT[f]; tx, ty = G['fang_tip'][f]
    joint_sketch.append({'type': 'ellipse', 'color': '#28d7ff', 'width': 4, 'points': [[x - 14, y - 14], [x + 14, y + 14]]})
    joint_sketch.append({'type': 'arrow', 'color': '#28d7ff', 'width': 4, 'points': [[tx, ty + 60], [tx, ty]], 'label': '蓄力上移'})

plan['spine']['versions'] = [
    {'id': 'art', 'label': '美術版（18°＋蓄力上移 22px）', 'json': 'output/board/m4_art/symbol_m4.json', 'atlas': 'output/board/m4_art/symbol_m4.atlas', 'note': '倒牙尖盤面位移 6.9px'},
    {'id': 'art_up40', 'label': '美術版（上移加大到 40px）', 'json': 'output/board/m4_art_up40/symbol_m4.json', 'atlas': 'output/board/m4_art_up40/symbol_m4.atlas', 'note': '倒牙尖盤面位移 8.4px'},
    {'id': 'r27_18', 'label': '對照：舊拆法 18°', 'json': 'output/board/m4_fang18/symbol_m4.json', 'atlas': 'output/board/m4_fang18/symbol_m4.atlas', 'note': '我自己拆的版本'},
    {'id': 'r26', 'label': '對照：第 26 輪（目前交付）', 'json': 'output/Symbol_M4/symbol_m4.json', 'atlas': 'output/Symbol_M4/symbol_m4.atlas', 'note': '14°'},
]
plan['spine']['default'] = 'art'
plan['focus'] = 'g4'
plan['message'] = ('美術版已建好，請看【關卡 4】。\n'
                   '・預覽預設是美術版；版本下拉可以切到「上移 40px」或舊版對照。\n'
                   '・美術已經把被遮住的部分畫完整，所以這版沒有用 CPU 或 GPT 補圖，只在幾隻腳根和倒牙上半段後面墊了一塊暗色（「在圖上看」標紅），靜止時看不到。\n'
                   '・看完回答關卡 4 的兩項，關卡 5 批准後我才換掉交付檔。')
plan['gates'] += [
    {'id': 'g4', 'title': '關卡 4　動態審核（美術版）', 'detail': '動作節奏沿用定案版；倒牙 18°、蓄力時上移、收尾回位。',
     'items': [
         {'id': 'art_motion', 'type': 'check', 'title': '整體動作（美術版）', 'version': 'art', 't': 0.0,
          'detail': '腳照美術拆成大腿／小腿／爪三段（後腳兩段），關節點從相鄰兩段的重疊處算出；倒牙和後面的安裝臂一起轉；眼睛是獨立圖層。',
          'image': 'Symbol_M4.png', 'sketch': joint_sketch},
         {'id': 'art_up', 'type': 'question', 'title': '倒牙蓄力上移的幅度', 'recommend': 'a', 't': 0.20,
          'detail': '0.10 秒蓄力時兩支牙一起上移，0.62 秒開始回到原位。上移也會讓張開時倒牙尖更靠近眼睛。',
          'options': [{'id': 'a', 'label': '22px（盤面約 2px）', 'detail': '比較含蓄', 'version': 'art', 't': 0.20},
                      {'id': 'b', 'label': '40px（盤面約 3.6px）', 'detail': '比較明顯；左倒牙尖張開時會蓋到更多左眼', 'version': 'art_up40', 't': 0.20}]},
         {'id': 'art_backing', 'type': 'check', 'title': 'AI 補的墊底（美術沒畫到的地方）', 'version': 'art', 't': 0.20,
          'detail': '腳張開、倒牙轉動時，會露出美術沒畫的空隙（腳根和頭殼之間、倒牙上半段旁邊）。我墊了一塊和身體核心同色的暗色，只在原剪影內，靜止時完全看不到。',
          'image': 'Symbol_M4.png', 'sketch': bk_sketch},
     ]},
    {'id': 'g5', 'title': '關卡 5　交付驗收（美術版）', 'detail': '批准後才會換掉 output/ 的交付檔。',
     'items': [
         {'id': 'art_files', 'type': 'check', 'title': '交付檔（美術版）',
          'detail': 'spine 三檔：output/board/m4_art/（json 18KB、atlas 512×512）\n分層 PSD：output/board/m4_art/Symbol_M4_分層.psd（美術 25 層＋墊底＋特效，30 層；合成和原圖平均差 0.19）\n預覽：output/board/m4_art/Symbol_M4_預覽.html、preview/ 的 GIF'},
     ]},
]
print(board.write_plan('m4', plan))
