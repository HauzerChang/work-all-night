"""spine-asset-request 環境檢查（只用標準函式庫，什麼都不安裝、不改設定）。
python <skill>/assets/check_env.py [專案資料夾]
逐項印出 [OK]／[缺]／[選配]，最後列出要補的安裝指令。Codex 安裝與登入、網站登入要使用者本人做。
"""
import sys, os, shutil, subprocess, importlib.util, socket, json

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
PROJ = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
HOME_CLAUDE = os.path.join(os.path.expanduser('~'), '.claude')
todo, notes = [], []


def line(tag, name, msg=''):
    print(f'[{tag}] {name}' + (f'：{msg}' if msg else ''))


def run(cmd, cwd=None):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=30, encoding='utf-8', errors='replace')
        return r.returncode, (r.stdout or '').strip(), (r.stderr or '').strip()
    except Exception as e:
        return -1, '', str(e)


def walk_find(roots, want_dir, want_file, max_depth=8):
    """在 roots 底下找 <want_dir>/<want_file>；不進 node_modules 深處、不進 .git。"""
    for root in roots:
        if not os.path.isdir(root):
            continue
        base = root.rstrip(os.sep).count(os.sep)
        for dp, dns, fns in os.walk(root):
            if dp.count(os.sep) - base >= max_depth:
                dns[:] = []
            dns[:] = [d for d in dns if d not in ('.git', '__pycache__')]
            if os.path.basename(dp) == 'node_modules':
                hit = os.path.join(dp, want_dir, want_file)
                if want_dir == 'playwright' and os.path.isfile(hit):
                    return os.path.dirname(hit)
                dns[:] = []
                continue
            if want_dir != 'playwright' and dp.replace('\\', '/').endswith(want_dir) and want_file in fns:
                return dp
    return None


print(f'skill：{SKILL}')
print(f'專案：{PROJ}')
print(f'Python：{sys.executable}（{sys.version.split()[0]}）\n')

# 1. 互動工具（標記工具、看板、bridge_ctl）只要 Python 3.8+
if sys.version_info >= (3, 8):
    line('OK', '互動工具（結構標記工具、動態規劃看板、bridge_ctl）', '只需要 Python 標準函式庫')
else:
    line('缺', 'Python 版本', '需要 3.8 以上'); todo.append('安裝 Python 3.10 以上（python.org）')

# 2. 處理腳本的 Python 套件
mods = [('cv2', 'opencv-python-headless'), ('numpy', 'numpy'), ('scipy', 'scipy'), ('PIL', 'pillow'), ('psd_tools', 'psd-tools')]
missing = [pip for m, pip in mods if importlib.util.find_spec(m) is None]
if missing:
    line('缺', '處理腳本的 Python 套件', '、'.join(missing))
    todo.append(f'{sys.executable} -m pip install ' + ' '.join(missing) + '    （建議先在專案建 .venv：python -m venv .venv）')
else:
    line('OK', '處理腳本的 Python 套件', 'opencv／numpy／scipy／pillow／psd-tools')

# 3. Node
node = shutil.which('node')
if node:
    _, v, _ = run([node, '--version'])
    line('OK', 'Node', v)
else:
    line('缺', 'Node', '渲染驗收與分層 PSD 匯出要用'); todo.append('安裝 Node 18 以上（nodejs.org）')

# 4. Playwright（render.js 的找法：PLAYWRIGHT_PATH → 專案／腳本旁 node_modules → ~/.claude 底下）
pw = os.environ.get('PLAYWRIGHT_PATH') if os.environ.get('PLAYWRIGHT_PATH') and os.path.isdir(os.environ['PLAYWRIGHT_PATH']) else None
pw = pw or walk_find([os.path.join(PROJ, 'node_modules'), os.path.join(HERE, 'm4_reference', 'node_modules')], 'playwright', 'package.json', 1) \
    or walk_find([os.path.join(HOME_CLAUDE, 'plugins'), os.path.join(HOME_CLAUDE, 'skills')], 'playwright', 'package.json')
if pw:
    line('OK', 'Playwright（渲染驗收）', pw)
    notes.append('第一次渲染若說找不到瀏覽器：在專案執行 npx playwright install chromium')
else:
    line('缺', 'Playwright（渲染驗收）', '')
    todo.append(f'cd "{PROJ}" && npm i -D playwright && npx playwright install chromium')

# 5. 分層 PSD 匯出（ag-psd）
psd_dir = os.path.join(HERE, 'm4_reference', 'psd')
ag = None   # 匯出器要裝在專案裡（scripts/psd/），不要在 skill 資料夾裡 npm ci
for dp, dns, fns in os.walk(PROJ):
    dns[:] = [d for d in dns if d not in ('.git', '.venv', 'annotate_data', '_archive', 'output')]
    if os.path.basename(dp) == 'psd' and os.path.isdir(os.path.join(dp, 'node_modules', 'ag-psd')):
        ag = dp; break
    if os.path.basename(dp) == 'node_modules' or dp.count(os.sep) - PROJ.count(os.sep) >= 3:
        dns[:] = []
if ag:
    line('OK', '分層 PSD 匯出（ag-psd）', ag)
else:
    line('缺', '分層 PSD 匯出（ag-psd）', '要交付分層 PSD 時才需要')
    todo.append(f'把 "{psd_dir}" 複製到專案的 scripts/psd/，在那裡 npm ci')

# 6. spine-ai-editor 的 curve_tools（motion_metric.py 檢查曲線用）
ct = os.environ.get('SPINE_AI_EDITOR_ASSETS')
ct = ct if ct and os.path.isfile(os.path.join(ct, 'curve_tools.py')) else walk_find([os.path.join(HOME_CLAUDE, 'skills'), os.path.join(HOME_CLAUDE, 'plugins')], 'spine-ai-editor/assets', 'curve_tools.py', 10)
if ct:
    line('OK', 'spine-ai-editor（曲線檢查 curve_tools）', ct)
else:
    line('選配', 'spine-ai-editor（曲線檢查 curve_tools）', '沒有就跳過「曲線不煞車」這一項；有的話設 SPINE_AI_EDITOR_ASSETS')

# 7. Codex（要用 GPT 生圖補圖時才需要）
codex = None
try:
    sys.path.insert(0, os.path.join(HERE, 'bridge'))
    import bridge_ctl
    codex = bridge_ctl.find_codex()
except Exception:
    codex = shutil.which('codex')
if codex:
    line('OK', 'Codex（GPT 生圖）', codex)
    notes.append(f'有沒有登入、bridge 有沒有在跑：python "{os.path.join(HERE, "bridge", "bridge_ctl.py")}" find → status <資料夾>')
else:
    line('選配', 'Codex（GPT 生圖）', '只用 CPU 補圖可以不裝；要生圖請本人安裝 Codex 並 codex login')

# 8. 埠 8770（標記工具／看板預設埠）
s = socket.socket(); s.settimeout(0.3)
busy = s.connect_ex(('127.0.0.1', 8770)) == 0; s.close()
if busy:
    line('選配', '埠 8770', '已有程式在用（可能標記工具已經開著）；要另開就換埠，例如 8771')
else:
    line('OK', '埠 8770', '可用')

# 9. 專案資料夾內容
imgs = [f for f in os.listdir(PROJ) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))] if os.path.isdir(PROJ) else []
psds = []
for dp, dns, fns in os.walk(PROJ):
    dns[:] = [d for d in dns if d not in ('node_modules', '.git', '.venv', 'annotate_data', '_archive')]
    psds += [os.path.relpath(os.path.join(dp, f), PROJ) for f in fns if f.lower().endswith('.psd')]
    if dp.count(os.sep) - PROJ.count(os.sep) >= 2:
        dns[:] = []
line('OK' if imgs else '缺', '專案裡的原圖', '、'.join(imgs[:5]) or '把 symbol 原圖（PNG）放進專案資料夾')
line('OK' if psds else '選配', '美術分層 PSD', '、'.join(psds[:5]) or '沒有就走平圖拆件；有的話品質最好也最快')

print()
if todo:
    print('要補的（Python／Node 套件可以請 Claude 代裝）：')
    for t in todo:
        print('  - ' + t)
if notes:
    print('備註：')
    for n in notes:
        print('  - ' + n)
if not todo:
    print('環境齊全，可以開始。')
sys.exit(1 if todo else 0)
