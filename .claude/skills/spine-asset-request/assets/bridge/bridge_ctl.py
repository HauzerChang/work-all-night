"""Codex bridge 小工具（spine-asset-request skill 附帶）：找資料夾、安裝、檢查狀態、啟動、等任務跑完。

python bridge_ctl.py find                               # 找這台電腦上的 bridge 資料夾
python bridge_ctl.py install <dir> [--force]            # 把 skill 內附的 bridge 裝到 <dir>（已存在的檔不覆蓋；--force 只更新程式檔）
python bridge_ctl.py status <dir>                       # Codex 有沒有裝、有沒有登入、bridge 有沒有在跑
python bridge_ctl.py start <dir>                        # 開一個新視窗啟動 bridge（已在跑就不重複開）
python bridge_ctl.py wait <dir> <task> [--timeout 900]  # 等 briefs/<task>.md 跑完，印出結果、產出檔、Codex 的回覆

結束碼：0 = 可用／成功；1 = 參數或檔案錯誤；2 = 要使用者處理（沒裝或沒登入 Codex、bridge 沒在跑、任務失敗、逾時）。
只用 Python 標準函式庫。bridge 本體是 codex_bridge.ps1（Windows PowerShell 迴圈，輪詢 briefs/todo/*.md 後呼叫 `codex exec`）。
"""
import sys, os, json, time, shutil, hashlib, glob, argparse, datetime, subprocess, re

try:
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM = ['codex_bridge.ps1', 'codex_bridge.cmd', 'install_autostart.ps1', 'install_autostart.cmd']
SEED = ['bridge_config.json', os.path.join('briefs', '00_style.md')]          # 只在目標沒有時才放
DIRS = ['briefs/todo', 'briefs/running', 'briefs/done', 'briefs/failed', 'logs', 'out', 'ref']
LIVE = ('idle', 'running', 'restarting')


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def find_codex():
    root = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'OpenAI', 'Codex', 'bin')
    hits = glob.glob(os.path.join(root, '**', 'codex.exe'), recursive=True)
    if hits:
        return max(hits, key=os.path.getmtime)
    return shutil.which('codex')


def codex_login(codex):
    """不呼叫模型、不花額度；回傳 (True/False/None, 說明)。None = 無法判斷。"""
    try:
        r = subprocess.run([codex, 'login', 'status'], capture_output=True, text=True, timeout=30,
                           encoding='utf-8', errors='replace')
        msg = ((r.stdout or '') + (r.stderr or '')).strip().splitlines()
        msg = msg[-1] if msg else ''
        return (r.returncode == 0 and 'not logged' not in msg.lower()), msg
    except Exception as e:
        return None, str(e)


def read_json(p):
    try:
        with open(p, encoding='utf-8-sig') as f:       # ps1 寫出的 json 有 BOM
            return json.load(f)
    except FileNotFoundError:
        return None
    except Exception as e:
        return {'state': 'unreadable', 'message': str(e)}


def as_list(v):
    return v if isinstance(v, list) else []            # ps1 把空陣列寫成 {}


def bridge_state(d):
    """回傳 (代號, 說明, status dict)。代號：NOT_INSTALLED / OLD_VERSION / NEVER_STARTED / STARTING / RUNNING / STOPPED / ERROR"""
    if not os.path.exists(os.path.join(d, 'codex_bridge.ps1')):
        return 'NOT_INSTALLED', '這個資料夾沒有 codex_bridge.ps1', None
    if os.path.isdir(os.path.join(d, 'queue')) and not os.path.exists(os.path.join(d, 'bridge_config.json')):
        return 'OLD_VERSION', '舊版 bridge（任務資料夾叫 queue、沒有平行與模型探測），不要用；另裝新版', None
    st = read_json(os.path.join(d, 'logs', 'bridge_status.json'))
    if st is None:
        return 'NEVER_STARTED', '還沒啟動過（沒有 logs/bridge_status.json）', None
    cfg = read_json(os.path.join(d, 'bridge_config.json')) or {}
    try:
        interval = int(cfg.get('interval') or 15)
    except Exception:
        interval = 15
    try:
        age = (datetime.datetime.now() - datetime.datetime.fromisoformat(st.get('time', ''))).total_seconds()
    except Exception:
        age = 1e9
    state = st.get('state', '?')
    if os.path.exists(os.path.join(d, 'STOP')):
        return 'STOPPED', '資料夾裡有 STOP 檔，bridge 會停止／啟動後立刻結束', st
    if state == 'error':
        return 'ERROR', st.get('message', ''), st
    if state == 'probing' and age < 900:
        return 'STARTING', f'正在挑可用模型（{int(age)} 秒前開始）', st
    if state in LIVE and age <= max(60, 4 * interval):
        return 'RUNNING', f"{state}，模型 {st.get('model') or '(自動)'}，{int(age)} 秒前回報", st
    ago = f'{int(age // 86400)} 天' if age >= 86400 else f'{int(age // 3600)} 小時' if age >= 3600 else f'{int(age // 60)} 分鐘'
    return 'STOPPED', f"最後狀態 {state}，{ago}前；視窗可能關了", st


def cmd_find(a):
    home = os.path.expanduser('~')
    cands = [os.environ.get('SPINE_BRIDGE_DIR'), os.environ.get('CODEX_BRIDGE_DIR'), os.path.join(home, 'bridge')]
    for desk in (os.path.join(home, 'Desktop'), os.path.join(home, 'OneDrive', 'Desktop'), os.path.join(home, 'OneDrive', '桌面')):
        cands.append(os.path.join(desk, 'bridge'))
        for pat in ('*', os.path.join('*', '*')):
            cands += [os.path.dirname(p) for p in glob.glob(os.path.join(desk, pat, 'codex_bridge.ps1'))]
    seen, found = set(), []
    for c in cands:
        if not c:
            continue
        c = os.path.normpath(c)
        if c.lower() in seen or not os.path.exists(os.path.join(c, 'codex_bridge.ps1')):
            continue
        seen.add(c.lower()); found.append(c)
    if not found:
        print('找不到 bridge 資料夾。用 `install <資料夾>` 裝一套（建議 ~/Desktop/bridge），或問使用者放在哪。')
        return 2
    bundled = sha(os.path.join(HERE, 'codex_bridge.ps1'))
    for c in found:
        code, msg, _ = bridge_state(c)
        same = '和 skill 內附版相同' if sha(os.path.join(c, 'codex_bridge.ps1')) == bundled else '和 skill 內附版不同'
        print(f'{c}\n  {code}：{msg}（codex_bridge.ps1 {same}）')
    return 0


def cmd_install(a):
    d = os.path.abspath(a.dir)
    if os.path.isdir(os.path.join(d, 'queue')) and not os.path.exists(os.path.join(d, 'bridge_config.json')):
        print(f'{d} 是舊版 bridge，請換一個資料夾裝新版。'); return 1
    for sub in DIRS:
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    for f in PROGRAM:
        src, dst = os.path.join(HERE, f), os.path.join(d, f)
        if not os.path.exists(dst):
            shutil.copy2(src, dst); print(f'新增 {f}')
        elif sha(src) == sha(dst):
            print(f'{f} 已是最新')
        elif a.force:
            shutil.copy2(src, dst); print(f'更新 {f}' + ('（bridge 跑著的話，手上沒任務時會自動重啟）' if f == 'codex_bridge.ps1' else ''))
        else:
            print(f'{f} 已存在且內容不同，沒動（要換成 skill 版加 --force）')
    for f in SEED:
        src, dst = os.path.join(HERE, f), os.path.join(d, f)
        if os.path.exists(dst):
            print(f'保留現有 {f}')
        else:
            shutil.copy2(src, dst); print(f'新增 {f}')
    print(f'\n裝好了：{d}\n下一步：`python bridge_ctl.py status "{d}"`')
    return 0


def report_status(d):
    codex = find_codex()
    print(f'bridge 資料夾：{d}')
    if not codex:
        print('Codex：找不到 codex.exe → 請使用者安裝 Codex（桌面版，或 `npm i -g @openai/codex`），再由本人執行 `codex login`')
        login = False
    else:
        login, msg = codex_login(codex)
        print(f'Codex：{codex}')
        print(f"登入：{msg or '?'}" + ('' if login else ' → 請使用者本人執行 `codex login`（用自己的帳號）' if login is False else ' → 無法判斷'))
    code, msg, st = bridge_state(d)
    print(f'bridge：{code}，{msg}')
    if st:
        print(f"  佇列 {len(as_list(st.get('queued')))}、執行中 {len(as_list(st.get('running')))}、"
              f"完成 {len(as_list(st.get('done')))}、失敗 {len(as_list(st.get('failed')))}")
    tips = {
        'NOT_INSTALLED': f'先 `python bridge_ctl.py install "{d}"`',
        'OLD_VERSION': '換一個資料夾 install 新版',
        'NEVER_STARTED': '請使用者雙擊 codex_bridge.cmd（視窗保持開著），或經同意後 `bridge_ctl.py start`',
        'STOPPED': '請使用者雙擊 codex_bridge.cmd，或經同意後 `bridge_ctl.py start`',
        'STARTING': '等一兩分鐘再查',
        'ERROR': '看 logs/model_choice.txt、logs/probe_*.txt；常見原因是沒登入、或帳號不支援 → 也可在 bridge_config.json 指定 model',
    }
    if code in tips:
        print('下一步：' + tips[code])
    ok = code == 'RUNNING' and bool(codex) and login is not False
    print('結論：' + ('可以交任務' if ok else '還不能交任務'))
    return (0 if ok else 2), code


def cmd_status(a):
    return report_status(os.path.abspath(a.dir))[0]


def cmd_start(a):
    d = os.path.abspath(a.dir)
    code, msg, _ = bridge_state(d)
    if code in ('RUNNING', 'STARTING'):
        print(f'已經在跑（{msg}），不重複啟動：同一個資料夾只能跑一個 bridge。'); return 0
    if code in ('NOT_INSTALLED', 'OLD_VERSION'):
        print(msg + f'；先 `install "{d}"`'); return 1
    if not find_codex():
        print('找不到 codex.exe，啟動也會立刻失敗；先請使用者安裝並登入 Codex。'); return 2
    if os.name != 'nt':
        print('bridge 是 Windows PowerShell 腳本，這台不是 Windows。'); return 1
    stop = os.path.join(d, 'STOP')
    if os.path.exists(stop):
        os.remove(stop); print('刪掉了 STOP 檔（它會讓 bridge 一啟動就結束）')
    os.startfile(os.path.join(d, 'codex_bridge.cmd'))     # 開新視窗；關掉視窗＝停止
    print('已開新視窗啟動 bridge，等它回報狀態…')
    t0 = time.time()
    while time.time() - t0 < a.timeout:
        time.sleep(5)
        code, msg, _ = bridge_state(d)
        if code == 'RUNNING':
            print(f'bridge 在跑了：{msg}'); return 0
        if code == 'ERROR':
            print(f'bridge 啟動失敗：{msg}'); return 2
    print(f'{a.timeout} 秒內沒等到回報（{code}：{msg}）；挑模型可能還在跑，稍後用 status 再查。')
    return 2


def tail(p, n):
    try:
        with open(p, encoding='utf-8-sig', errors='replace') as f:
            return f.read().strip().splitlines()[-n:]
    except Exception:
        return []


def cmd_wait(a):
    d = os.path.abspath(a.dir)
    task = a.task[:-3] if a.task.endswith('.md') else a.task
    where = lambda: next((s for s in ('todo', 'running', 'done', 'failed')
                          if os.path.exists(os.path.join(d, 'briefs', s, task + '.md'))), None)
    if where() is None:
        print(f'briefs/ 底下找不到 {task}.md'); return 1
    t0 = time.time(); warned = False
    while where() in ('todo', 'running'):
        if time.time() - t0 > a.timeout:
            print(f'等了 {a.timeout} 秒還在 {where()}；用 status 看 bridge 有沒有在跑。'); return 2
        if not warned and time.time() - t0 > 60 and bridge_state(d)[0] not in ('RUNNING', 'STARTING'):
            print('注意：bridge 看起來沒在跑，任務不會被處理。'); warned = True
        time.sleep(a.poll)
    time.sleep(2)                                           # ps1 先搬檔再寫 exit.txt
    dest = where()
    brief = open(os.path.join(d, 'briefs', dest, task + '.md'), encoding='utf-8-sig', errors='replace').read()
    m = re.search(r'Save the result as `([^`]+)`', brief)
    print(f'結果：{dest}（{int(time.time() - t0)} 秒）')
    print('exit：' + ' / '.join(tail(os.path.join(d, 'logs', task + '.exit.txt'), 1)))
    if m:
        out = os.path.join(d, m.group(1).replace('/', os.sep))
        print(f'產出：{out}' + (f'（{os.path.getsize(out)} bytes）' if os.path.exists(out) else '（不存在）'))
    last = tail(os.path.join(d, 'logs', task + '.last.txt'), 15)
    if last:
        print('Codex 回覆：\n  ' + '\n  '.join(last))
    if dest == 'failed':
        print('run.txt 最後幾行：\n  ' + '\n  '.join(tail(os.path.join(d, 'logs', task + '.run.txt'), 20)))
        return 2
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('find').set_defaults(fn=cmd_find)
    p = sp.add_parser('install'); p.add_argument('dir'); p.add_argument('--force', action='store_true'); p.set_defaults(fn=cmd_install)
    p = sp.add_parser('status'); p.add_argument('dir'); p.set_defaults(fn=cmd_status)
    p = sp.add_parser('start'); p.add_argument('dir'); p.add_argument('--timeout', type=int, default=180); p.set_defaults(fn=cmd_start)
    p = sp.add_parser('wait'); p.add_argument('dir'); p.add_argument('task')
    p.add_argument('--timeout', type=int, default=900); p.add_argument('--poll', type=int, default=10); p.set_defaults(fn=cmd_wait)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == '__main__':
    main()
