"""PNG 標記工具的本機伺服器(只綁 127.0.0.1)。
python server.py [port=8770] [--root <專案資料夾>]   (預設專案資料夾 = 目前工作目錄或 ANNOTATE_ROOT)
- GET  /                      → 標記工具頁面
- GET  /api/images            → 可標記的圖片清單(專案內)
- GET  /img?path=<相對路徑>    → 圖片檔(只限專案資料夾內)
- POST /api/upload            → 拖進來的外部圖片,存到 annotate_data/<key>/source.png
- POST /api/save              → 使用者送出的標記:json + 只有標記的透明 PNG + 合成 PNG
- GET  /api/list?key=         → 該圖的歷次送出
- GET  /api/load?key=&id=     → 讀某次送出
- GET  /api/claude?key=       → Claude 的最新草圖(頁面每 3 秒輪詢)
資料都在 <專案>/annotate_data/<key>/;key = 圖片相對路徑把 / 換成 __、去副檔名。

動態規劃看板(board):
- GET  /board?name=<看板>        → 看板頁面(左:標記工具、中:spine 預覽、右:計畫清單)
- GET  /api/boards               → 看板清單
- GET  /api/board?name=          → plan.json(Claude 寫)+ responses.json(負責人員寫)
- POST /api/board/respond        → {name, item, status?, choice?, comment?}  單項回覆
- POST /api/board/gate           → {name, gate, status, comment?}           整個關卡批准/退回
- POST /api/board/pin            → {name, version, anim, t, x, y, text}      spine 預覽上的時間點留言
- POST /api/board/unpin          → {name, id}
- GET  /file?path=               → 專案內任意檔(spine json/atlas/png)
- GET  /vendor/spine-webgl.js    → spine 3.8 runtime(同資料夾 vendor/)
看板資料在 <專案>/annotate_data/_boards/<name>/;每次回覆另記一行到 log.jsonl。
"""
import sys, os, json, re, time, base64, mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
# 專案根目錄:--root <資料夾>,或環境變數 ANNOTATE_ROOT,否則目前工作目錄
def _root():
    if '--root' in sys.argv: return os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
    return os.path.abspath(os.environ.get('ANNOTATE_ROOT') or os.getcwd())
ROOT = _root()
DATA = os.path.join(ROOT, 'annotate_data')
SKIP_DIRS = {'.venv', 'node_modules', '_archive', 'eval', 'seg', 'audit', 'psd_work', '.git', '.claude', 'annotate_data', 'fx', 'layers_gpt'}
IMG_EXT = ('.png', '.jpg', '.jpeg', '.webp')


def key_of(rel):
    rel = rel.replace('\\', '/')
    rel = re.sub(r'\.(png|jpe?g|webp)$', '', rel, flags=re.I)
    return re.sub(r'[^\w.\-一-鿿]+', '_', rel.replace('/', '__'))[:120]


def safe_path(rel):
    p = os.path.abspath(os.path.join(ROOT, rel))
    if not (p == ROOT or p.startswith(ROOT + os.sep)): raise ValueError('outside root')
    return p


def list_images():
    out = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith('.')]
        rel_dir = os.path.relpath(dp, ROOT).replace('\\', '/')
        if rel_dir.count('/') > 3: continue
        for f in sorted(fns):
            if f.lower().endswith(IMG_EXT):
                rel = (f if rel_dir == '.' else rel_dir + '/' + f)
                out.append({'path': rel, 'key': key_of(rel), 'size': os.path.getsize(os.path.join(dp, f))})
    # 拖進來存過的外部圖片
    if os.path.isdir(DATA):
        for k in sorted(os.listdir(DATA)):
            sp = os.path.join(DATA, k, 'source.png')
            if os.path.exists(sp):
                out.append({'path': f'annotate_data/{k}/source.png', 'key': k, 'size': os.path.getsize(sp), 'uploaded': True})
    return out


def write_data_url(path, url):
    b = base64.b64decode(url.split(',', 1)[1])
    open(path, 'wb').write(b)


BOARDS = os.path.join(DATA, '_boards')


def board_dir(name):
    if not re.fullmatch(r'[\w.\-一-鿿]+', name): raise ValueError('bad board name')
    return os.path.join(BOARDS, name)


def load_json(p, default):
    try: return json.load(open(p, encoding='utf-8'))
    except FileNotFoundError: return default


def save_json(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp'
    json.dump(obj, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def board_responses(name):
    return load_json(os.path.join(board_dir(name), 'responses.json'), {'items': {}, 'gates': {}, 'pins': []})


def board_log(name, entry):
    entry = dict(entry, time=time.strftime('%Y-%m-%d %H:%M:%S'))
    with open(os.path.join(board_dir(name), 'log.jsonl'), 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    return entry


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, body, ctype='application/json; charset=utf-8'):
        if isinstance(body, (dict, list)): body = json.dumps(body, ensure_ascii=False).encode('utf-8')
        elif isinstance(body, str): body = body.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path in ('/', '/index.html'):
                return self.send(200, open(os.path.join(HERE, 'index.html'), 'rb').read(), 'text/html; charset=utf-8')
            if u.path == '/api/images':
                return self.send(200, list_images())
            if u.path == '/img':
                p = safe_path(q['path'])
                return self.send(200, open(p, 'rb').read(), mimetypes.guess_type(p)[0] or 'application/octet-stream')
            if u.path == '/api/list':
                d = os.path.join(DATA, key_of(q['key']) if '/' in q['key'] else q['key'])
                items = []
                if os.path.isdir(d):
                    for f in sorted(os.listdir(d), reverse=True):
                        if f.endswith('_user.json'):
                            j = json.load(open(os.path.join(d, f), encoding='utf-8'))
                            items.append({'id': f[:-10], 'time': j.get('time'), 'n': len(j.get('strokes', [])), 'note': (j.get('note') or '')[:40]})
                return self.send(200, items)
            if u.path == '/api/load':
                p = os.path.join(DATA, q['key'], q['id'] + '_user.json')
                return self.send(200, json.load(open(p, encoding='utf-8')))
            if u.path == '/api/claude':
                p = os.path.join(DATA, q['key'], 'claude_latest.json')
                if not os.path.exists(p): return self.send(200, {})
                return self.send(200, json.load(open(p, encoding='utf-8')))
            if u.path == '/board':
                return self.send(200, open(os.path.join(HERE, 'board.html'), 'rb').read(), 'text/html; charset=utf-8')
            if u.path == '/api/boards':
                out = []
                if os.path.isdir(BOARDS):
                    for n in sorted(os.listdir(BOARDS)):
                        pl = load_json(os.path.join(BOARDS, n, 'plan.json'), None)
                        if pl: out.append({'name': n, 'title': pl.get('title', n), 'updated': pl.get('updated')})
                return self.send(200, out)
            if u.path == '/api/board':
                d = board_dir(q['name'])
                return self.send(200, {'plan': load_json(os.path.join(d, 'plan.json'), {}), 'responses': board_responses(q['name'])})
            if u.path == '/file':
                p = safe_path(q['path'])
                return self.send(200, open(p, 'rb').read(), mimetypes.guess_type(p)[0] or 'application/octet-stream')
            if u.path == '/vendor/spine-webgl.js':
                return self.send(200, open(os.path.join(HERE, 'vendor', 'spine-webgl-3.8.js'), 'rb').read(), 'application/javascript')
            return self.send(404, {'error': 'not found'})
        except Exception as e:
            return self.send(400, {'error': str(e)})

    def do_POST(self):
        u = urlparse(self.path)
        n = int(self.headers.get('Content-Length', 0))
        try:
            body = json.loads(self.rfile.read(n).decode('utf-8'))
            if u.path == '/api/upload':
                k = 'upload_' + key_of(body['name'])
                os.makedirs(os.path.join(DATA, k), exist_ok=True)
                write_data_url(os.path.join(DATA, k, 'source.png'), body['dataUrl'])
                return self.send(200, {'key': k, 'path': f'annotate_data/{k}/source.png'})
            if u.path == '/api/save':
                k = body['key']; d = os.path.join(DATA, k); os.makedirs(d, exist_ok=True)
                sid = time.strftime('%Y%m%d_%H%M%S')
                overlay, comp = body.pop('overlay', None), body.pop('composite', None)
                body['time'] = time.strftime('%Y-%m-%d %H:%M:%S'); body['id'] = sid
                for name in (f'{sid}_user.json', 'latest_user.json'):
                    json.dump(body, open(os.path.join(d, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                if overlay:
                    write_data_url(os.path.join(d, f'{sid}_user_overlay.png'), overlay); write_data_url(os.path.join(d, 'latest_user_overlay.png'), overlay)
                if comp:
                    write_data_url(os.path.join(d, f'{sid}_user_composite.png'), comp); write_data_url(os.path.join(d, 'latest_user_composite.png'), comp)
                return self.send(200, {'ok': True, 'id': sid, 'dir': os.path.relpath(d, ROOT)})
            if u.path.startswith('/api/board/'):
                name = body['name']; d = board_dir(name); r = board_responses(name)
                act = u.path.rsplit('/', 1)[1]
                if act == 'respond':
                    it = r['items'].setdefault(body['item'], {})
                    for k in ('status', 'choice', 'comment'):
                        if k in body: it[k] = body[k]
                    it['time'] = time.strftime('%Y-%m-%d %H:%M:%S')
                    board_log(name, {'act': 'respond', **{k: body[k] for k in ('item', 'status', 'choice', 'comment') if k in body}})
                elif act == 'gate':
                    r['gates'][body['gate']] = {'status': body['status'], 'comment': body.get('comment', ''), 'time': time.strftime('%Y-%m-%d %H:%M:%S')}
                    board_log(name, {'act': 'gate', 'gate': body['gate'], 'status': body['status'], 'comment': body.get('comment', '')})
                elif act == 'pin':
                    pin = {k: body.get(k) for k in ('version', 'anim', 't', 'x', 'y', 'text')}
                    pin['id'] = 'p' + time.strftime('%H%M%S') + str(len(r['pins'])); pin['time'] = time.strftime('%Y-%m-%d %H:%M:%S')
                    r['pins'].append(pin); board_log(name, {'act': 'pin', **pin})
                elif act == 'unpin':
                    r['pins'] = [p for p in r['pins'] if p.get('id') != body['id']]; board_log(name, {'act': 'unpin', 'id': body['id']})
                else:
                    return self.send(404, {'error': 'unknown action'})
                save_json(os.path.join(d, 'responses.json'), r)
                return self.send(200, {'ok': True, 'responses': r})
            return self.send(404, {'error': 'not found'})
        except Exception as e:
            return self.send(400, {'error': str(e)})


if __name__ == '__main__':
    args = [a for i, a in enumerate(sys.argv[1:], 1) if a != '--root' and sys.argv[i - 1] != '--root']
    port = int(args[0]) if args else 8770
    os.makedirs(DATA, exist_ok=True)
    print(f'annotate server http://127.0.0.1:{port}  root={ROOT}', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
