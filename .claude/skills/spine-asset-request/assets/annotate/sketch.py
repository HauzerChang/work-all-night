"""Claude 在標記工具裡畫草圖:寫入 annotate_data/<key>/claude_latest.json(頁面 3 秒內自動顯示),
並輸出同內容的 PNG(可直接貼到對話)。
python tools/annotate/sketch.py <圖片相對路徑> <spec.json> [--out preview.png]
spec.json:{"message": "給使用者的說明", "strokes": [
   {"type": "line|pen|arrow|poly|rect|ellipse|text", "color": "#ff3b3b", "width": 8,
    "points": [[x,y],...], "text": "(type=text 時)", "label": "(可選,畫在第一點旁)", "fillA": 0.25}]}
座標一律是圖片原始像素。也可從 Python import:write_sketch(rel_path, strokes, message)。
另提供:read_user(rel_path) → 使用者最新送出的標記 json(含 legend、note、strokes)。
"""
import sys, os, json, re, time, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get('ANNOTATE_ROOT') or os.getcwd())   # 專案根目錄(和 server.py 相同)
DATA = os.path.join(ROOT, 'annotate_data')


def set_root(path):
    global ROOT, DATA
    ROOT = os.path.abspath(path); DATA = os.path.join(ROOT, 'annotate_data')
FONT = r'C:\Windows\Fonts\msjhbd.ttc'


def key_of(rel):
    rel = rel.replace('\\', '/')
    rel = re.sub(r'\.(png|jpe?g|webp)$', '', rel, flags=re.I)
    return re.sub(r'[^\w.\-\u4e00-\u9fff]+', '_', rel.replace('/', '__'))[:120]


def read_user(rel):
    p = os.path.join(DATA, key_of(rel), 'latest_user.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def render(rel, strokes, out_png, crop=None):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.open(os.path.join(ROOT, rel)).convert('RGBA')
    bg = Image.new('RGBA', img.size, (122, 120, 96, 255)); bg.alpha_composite(img)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def rgba(h, a=255): n = int(h[1:], 16); return (n >> 16 & 255, n >> 8 & 255, n & 255, a)
    for s in strokes:
        col = s.get('color', '#ff3b3b'); w = int(s.get('width', 8)); P = [tuple(p) for p in s['points']]
        t = s['type']
        if t in ('line', 'pen', 'arrow') and len(P) > 1:
            for i in range(0, 2):
                pass
            d.line(P, fill=(0, 0, 0, 140), width=w + 4, joint='curve'); d.line(P, fill=rgba(col), width=w, joint='curve')
            if t == 'arrow':
                (x0, y0), (x1, y1) = P[-2], P[-1]; a = math.atan2(y1 - y0, x1 - x0); L = max(14, w * 3.2)
                d.polygon([(x1, y1), (x1 - L * math.cos(a - .45), y1 - L * math.sin(a - .45)), (x1 - L * math.cos(a + .45), y1 - L * math.sin(a + .45))], fill=rgba(col))
        elif t == 'poly' and len(P) > 2:
            d.polygon(P, fill=rgba(col, int(255 * s.get('fillA', .25)))); d.line(P + [P[0]], fill=rgba(col), width=w, joint='curve')
        elif t in ('rect', 'ellipse'):
            box = [min(P[0][0], P[1][0]), min(P[0][1], P[1][1]), max(P[0][0], P[1][0]), max(P[0][1], P[1][1])]
            fa = int(255 * s.get('fillA', 0))
            (d.rectangle if t == 'rect' else d.ellipse)(box, outline=rgba(col), width=w, fill=rgba(col, fa) if fa else None)
        if t == 'text' or s.get('label'):
            txt = s.get('text') if t == 'text' else s['label']
            fs = int(16 + w * 2.2) if t == 'text' else 26
            f = ImageFont.truetype(FONT, fs)
            x, y = P[0] if t == 'text' else (P[0][0] + 6, P[0][1] - fs - 6)
            d.text((x, y), txt, font=f, fill=rgba(col), stroke_width=max(3, fs // 6), stroke_fill=(0, 0, 0, 220))
    bg.alpha_composite(ov)
    im = bg.convert('RGB')
    if crop: im = im.crop(crop)
    im.save(out_png)
    return out_png


def write_sketch(rel, strokes, message='', out_png=None, crop=None):
    k = key_of(rel); d = os.path.join(DATA, k); os.makedirs(d, exist_ok=True)
    for s in strokes: s.setdefault('width', 8); s.setdefault('color', '#ff3b3b')
    j = {'image': rel, 'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'message': message, 'strokes': strokes}
    sid = time.strftime('%Y%m%d_%H%M%S')
    for name in (f'{sid}_claude.json', 'claude_latest.json'):
        json.dump(j, open(os.path.join(d, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    out_png = out_png or os.path.join(d, 'claude_latest.png')
    render(rel, strokes, out_png, crop)
    return out_png


if __name__ == '__main__':
    rel, spec_p = sys.argv[1], sys.argv[2]
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    spec = json.load(open(spec_p, encoding='utf-8'))
    print(write_sketch(rel, spec['strokes'], spec.get('message', ''), out, spec.get('crop')))
