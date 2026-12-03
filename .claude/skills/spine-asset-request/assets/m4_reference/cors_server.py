"""本機檔案伺服器(加 CORS / Private Network 標頭),讓線上 spine-viewer 頁面能 fetch 本機的 spine 檔。
只綁 127.0.0.1。python scripts/cors_server.py <port> <dir>
"""
import sys, functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class H(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_POST(self):
        # POST /save/<name>.png:把線上檢視器擷取的畫布存到 SAVE_DIR(只接受檔名,不接受路徑)
        import os, re
        name = self.path.rsplit('/', 1)[-1]
        if not self.path.startswith('/save/') or not re.fullmatch(r'[\w.-]+\.png', name):
            self.send_response(400); self.end_headers(); return
        n = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(n)
        os.makedirs(SAVE_DIR, exist_ok=True)
        open(os.path.join(SAVE_DIR, name), 'wb').write(data)
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')


port, root = int(sys.argv[1]), sys.argv[2]
SAVE_DIR = sys.argv[3] if len(sys.argv) > 3 else 'viewer_captures'
ThreadingHTTPServer(('127.0.0.1', port), functools.partial(H, directory=root)).serve_forever()
