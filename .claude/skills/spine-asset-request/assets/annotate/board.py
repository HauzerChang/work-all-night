"""動態規劃看板:Claude 端工具(寫計畫、讀回覆)。
python board.py status <看板名> [--root 專案]      → 列出待回覆/要改/選擇/釘留言(給 Claude 讀)
python board.py set <看板名> <plan.json> [--root 專案] → 寫入/更新計畫(頁面 3 秒內更新)
Python:import board; board.set_root(專案); board.write_plan(name, plan); board.status(name)

plan.json 格式:
{
 "title": "Symbol_M4 動態規劃", "image": "Symbol_M4.png",
 "message": "Claude 給負責人員的話(看板上方)", "focus": "g2",           # focus = 要負責人員先看的關卡(預設展開)
 "spine": {"anim": "win", "pma": false, "half": 70, "default": "r26",
           "world_to_image": {"ox": 554, "oy": 488, "unit": 0.0891},  # 釘留言座標換回原圖像素用(可省略)
           "beats": [{"t": 0.24, "label": "張開"}],
           "versions": [{"id": "r26", "label": "第26輪", "json": "output/x.json", "atlas": "output/x.atlas", "note": ""}]},
 "gates": [{"id": "g1", "title": "關卡1 結構確認", "detail": "", "status": "approved|pending",
            "items": [
              {"id": "parts", "type": "check", "title": "...", "detail": "...", "image": "Symbol_M4.png", "sketch": [strokes], "version": "r26", "t": 0.3},
              {"id": "q1", "type": "question", "title": "...", "recommend": "a",
               "options": [{"id": "a", "label": "...", "detail": "...", "sketch": [...], "version": "r26", "t": 0.27}]},
              {"id": "note1", "type": "info", "title": "...", "detail": "..."}]}]
}
strokes 格式同 sketch.py(原圖像素座標)。item.status 可預設 "approved"(歷史已確認項目)。
回覆存在 annotate_data/_boards/<name>/responses.json;每次動作另記 log.jsonl。
"""
import sys, os, json, time

ROOT = os.path.abspath(os.environ.get('ANNOTATE_ROOT') or os.getcwd())


def set_root(p):
    global ROOT
    ROOT = os.path.abspath(p)


def bdir(name):
    return os.path.join(ROOT, 'annotate_data', '_boards', name)


def write_plan(name, plan):
    d = bdir(name); os.makedirs(d, exist_ok=True)
    plan = dict(plan); plan['updated'] = time.strftime('%Y-%m-%d %H:%M:%S')
    tmp = os.path.join(d, 'plan.json.tmp')
    json.dump(plan, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.replace(tmp, os.path.join(d, 'plan.json'))
    return os.path.join(d, 'plan.json')


def read(name):
    d = bdir(name)
    plan = json.load(open(os.path.join(d, 'plan.json'), encoding='utf-8'))
    try: resp = json.load(open(os.path.join(d, 'responses.json'), encoding='utf-8'))
    except FileNotFoundError: resp = {'items': {}, 'gates': {}, 'pins': []}
    return plan, resp


def status(name):
    plan, resp = read(name)
    w2i = (plan.get('spine') or {}).get('world_to_image')
    out = {'gates': [], 'pins': []}
    for g in plan.get('gates', []):
        gr = resp['gates'].get(g['id'], {})
        gi = {'id': g['id'], 'title': g['title'], 'gate_status': gr.get('status', g.get('status', 'pending')), 'gate_comment': gr.get('comment', ''), 'items': []}
        for it in g.get('items', []):
            if it.get('type') == 'info': continue
            r = resp['items'].get(it['id'], {})
            st = r.get('status', it.get('status', 'pending'))
            row = {'id': it['id'], 'title': it['title'], 'status': st}
            if r.get('choice'):
                opt = next((o for o in it.get('options', []) if o['id'] == r['choice']), {})
                row['choice'] = f"{r['choice']}:{opt.get('label', '')}"
            if r.get('comment'): row['comment'] = r['comment']
            gi['items'].append(row)
        out['gates'].append(gi)
    for p in resp.get('pins', []):
        q = {k: p.get(k) for k in ('version', 't', 'text')}
        if w2i and p.get('x') is not None:
            q['image_xy'] = [round(w2i['ox'] + p['x'] / w2i['unit']), round(w2i['oy'] - p['y'] / w2i['unit'])]
        out['pins'].append(q)
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--root' in a:
        i = a.index('--root'); set_root(a[i + 1]); a = a[:i] + a[i + 2:]
    if a[0] == 'status':
        print(json.dumps(status(a[1]), ensure_ascii=False, indent=1))
    elif a[0] == 'set':
        print(write_plan(a[1], json.load(open(a[2], encoding='utf-8'))))
