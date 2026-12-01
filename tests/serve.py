"""Serve the built page over local HTTP with engine/ beside it, the way GitHub Pages serves it.

A web worker can't start from a file:// page, so everything that needs the engine runs against this copy.
It is the build without accounts (data/build/playbook.html), so nothing is fetched from another host."""
import shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline'))
from assemble import site_html  # noqa: E402


STATIC = ('manifest.webmanifest', 'sw.js', 'favicon.svg', 'favicon-32.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', '404.html')


class Site:
    def __init__(self, docs=False):
        self.docs = docs   # True: the GitHub Pages page itself (docs/index.html, accounts configured), not the build without them

    def start(self):
        self.dir = tempfile.mkdtemp(prefix='playbook-site-')
        page = (ROOT / 'docs' / 'index.html').read_text() if self.docs else site_html((ROOT / 'data' / 'build' / 'playbook.html').read_text(), None)
        (Path(self.dir) / 'index.html').write_text(page)
        shutil.copytree(ROOT / 'docs' / 'engine', Path(self.dir) / 'engine')
        for f in STATIC: shutil.copy(ROOT / 'docs' / f, Path(self.dir) / f)      # what the page installs as an app with
        s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
        # a place in the app can be a path (/drill, /unit/b-caro): an address that is no file answers with the page, as
        # the website's host does (wrangler.jsonc). Anything with a file's name that isn't there is still a 404.
        code = ("import http.server, os, sys\n"
                "class H(http.server.SimpleHTTPRequestHandler):\n"
                "    def send_head(self):\n"
                "        p = self.path.split('?')[0].split('#')[0]\n"
                "        if not os.path.exists(self.translate_path(self.path)) and '.' not in p.rsplit('/', 1)[-1] and not p.startswith(('/engine/', '/v1/', '/img/')): self.path = '/index.html'\n"
                "        return super().send_head()\n"
                "    def log_message(self, *a): pass\n"
                "http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), H).serve_forever()\n")
        self.srv = subprocess.Popen([sys.executable, '-c', code, str(port)], cwd=self.dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.8)
        self.url = f'http://127.0.0.1:{port}/'
        return self.url

    def stop(self):
        self.srv.terminate(); shutil.rmtree(self.dir, ignore_errors=True)
