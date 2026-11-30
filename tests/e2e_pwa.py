"""The website as an app that installs: the manifest and its icons, the service worker, and the app with no connection.

The page is served over local HTTP as the website serves it (docs/index.html with manifest.webmanifest, sw.js and the
icons beside it). Checked: the head's tags and that every file they name is there and is what it says; the manifest's
fields (a relative start and scope, so the site works under any domain and in any folder); the service worker takes
the page over and keeps a copy of it; with the connection gone the app opens again from that copy, progress and all;
the engine's files are kept once it has run; a newer page replaces the kept one; requests to other hosts for the
player's data are never answered from a copy. Then Settings: Install as an app, with the browser's own prompt where
the browser gives one, the two steps on an iPhone, and no row inside the installed app or on the claude.ai copy. And
the phone's status bar colour (theme-color) follows the theme."""
import json, struct, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from e2e_white import launch, out, HOUSE, TOURED  # noqa: E402
from serve import Site  # noqa: E402

site = Site(docs=True); APP = site.start()
errors = []
def hook(pg, name):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text and 'net::' not in m.text and 'Failed to load resource' not in m.text else None)

def png_size(b):
    assert b[:8] == b'\x89PNG\r\n\x1a\n', 'a PNG'
    return struct.unpack('>II', b[16:24])

try:
    with sync_playwright() as p:
        b = launch(p)
        # this suite wants the service worker the others keep out
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, service_workers='allow')
        pg = ctx.new_page(); hook(pg, 'app'); pg.goto(APP); pg.wait_for_timeout(1500)

        # ---- the head: a manifest, the icons, the status bar's colour, the name under the icon; every file is there
        head = pg.evaluate("""(() => { const q = s => document.querySelector(s), a = (s, k) => (q(s) || {getAttribute(){ return null; }}).getAttribute(k);
          return {manifest: a('link[rel=manifest]', 'href'), touch: a('link[rel="apple-touch-icon"]', 'href'), theme: a('meta[name="theme-color"]', 'content'), capable: a('meta[name="apple-mobile-web-app-capable"]', 'content'),
            title: a('meta[name="apple-mobile-web-app-title"]', 'content'), icon: a('link[rel=icon][type="image/svg+xml"]', 'href'), fit: a('meta[name=viewport]', 'content'), doc: document.title}; })()""")
        print('head:', head)
        assert head['manifest'] == 'manifest.webmanifest' and head['touch'] == 'apple-touch-icon.png' and head['capable'] == 'yes' and head['title'] == 'mychessprep' and 'viewport-fit=cover' in head['fit'] and head['doc'] == 'mychessprep'
        assert not any(h and (h.startswith('/') or h.startswith('http')) for h in (head['manifest'], head['touch'], head['icon'])), 'relative addresses: any domain, any folder'
        M = json.loads(ctx.request.get(APP + head['manifest']).text())
        assert M['name'] == 'mychessprep' and M['short_name'] == 'mychessprep' and M['display'] == 'standalone' and M['start_url'] == './' and M['scope'] == './', M
        sizes = {}
        for ic in M['icons']:
            r = ctx.request.get(APP + ic['src']); assert r.ok, ic
            w, h = png_size(r.body()); assert f'{w}x{h}' == ic['sizes'], (ic, w, h); sizes[ic['purpose']] = max(sizes.get(ic['purpose'], 0), w)
        assert sizes == {'any': 512, 'maskable': 512}, sizes
        assert png_size(ctx.request.get(APP + head['touch']).body()) == (180, 180), 'the iPhone home screen icon'
        assert ctx.request.get(APP + head['icon']).ok and ctx.request.get(APP + '404.html').ok

        # ---- the status bar's colour is the page's background, and follows the theme
        light = pg.evaluate("[document.querySelector('meta[name=\"theme-color\"]').content, getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()]")
        pg.evaluate("setSetting('theme', 'dark')"); pg.wait_for_timeout(200)
        dark = pg.evaluate("[document.querySelector('meta[name=\"theme-color\"]').content, getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()]")
        print('theme-color:', light, dark); assert light[0] == light[1] and dark[0] == dark[1] and light[0] != dark[0]
        pg.evaluate("setSetting('theme', 'system')"); pg.wait_for_timeout(200)

        # ---- the site's own address: what a shared link and a search engine are given, and the old github.io address
        # goes on to it (the script is there; it only acts on that host)
        share = pg.evaluate("[document.querySelector('link[rel=canonical]').href, document.querySelector('meta[property=\"og:url\"]').content, document.querySelector('meta[property=\"og:image\"]').content, document.querySelector('meta[property=\"og:title\"]').content, [...document.head.querySelectorAll('script')].some(x => /github\\\\.io/.test(x.textContent) && x.textContent.includes('location.replace(\"https://mychessprep.com/\"+location.search+location.hash)') && x.textContent.includes('h===\"www.mychessprep.com\"') && x.textContent.includes('(h===\"mychessprep.com\"&&location.protocol===\"http:\")'))]")
        print('shared as:', share); assert share == ['https://mychessprep.com/', 'https://mychessprep.com/', 'https://mychessprep.com/og.png', 'mychessprep', True], share
        assert pg.evaluate('siteHome()') == 'https://mychessprep.com/', 'account emails link to the page\'s own address when it is a secure one (this test page is not), else to the site\'s'

        # ---- the service worker takes the page over and keeps a copy of it, on this first visit: the page had loaded
        # before the worker was there, so it is told what to keep (the page, the engine's two files)
        pg.wait_for_function("navigator.serviceWorker.controller !== null", timeout=15000)
        for _ in range(60):
            if pg.evaluate("""async () => { const c = await caches.open('pb1-pages'), k = await caches.open('pb1-kept'); return (await c.keys()).length > 0 && (await k.keys()).filter(r => r.url.includes('/engine/')).length === 2; }"""): break
            pg.wait_for_timeout(300)
        kept = pg.evaluate("""async () => { const out = {}; for (const k of await caches.keys()) out[k] = (await (await caches.open(k)).keys()).map(r => new URL(r.url).pathname); return out; }""")
        print('kept on the first visit:', kept)
        assert kept.get('pb1-pages') == ['/'] and sorted(x for x in kept.get('pb1-kept', []) if x.startswith('/engine/')) == ['/engine/stockfish-19-lite-single.js', '/engine/stockfish-19-lite-single.wasm'], kept
        same = pg.evaluate("caches.open('pb1-pages').then(c => c.match(location.origin + '/')).then(r => r.text()).then(t => [t.length, t.includes('<title>mychessprep</title>')])")
        assert same[1] and same[0] > 5e6, ('the kept copy is the whole page', same)
        scope = pg.evaluate("navigator.serviceWorker.getRegistration().then(r => new URL(r.scope).pathname)"); assert scope == '/', scope

        # ---- progress made, then the connection goes: the app opens again from the kept copy, the progress with it
        pg.evaluate("(() => { const now = Date.now(); Prog.d.lines['setup'] = {box: 2, seen: 2, clean: 2, last: now, due: now + DAY, v: VER['setup'] || 1}; Prog.saveLocal(); })()")
        ctx.set_offline(True)
        pg.reload(); pg.wait_for_timeout(1800)
        off = pg.evaluate("[!!document.querySelector('.tabs [aria-selected=\"true\"]'), typeof Prog !== 'undefined' && (Prog.rec('setup') || {}).box, document.querySelectorAll('#view svg').length > 0, navigator.onLine]")
        print('with no connection:', off); assert off == [True, 2, True, False], off
        pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(500); assert pg.locator('.today').count() == 1
        pg.screenshot(path=out + 'pwa_offline.png')
        ctx.set_offline(False)

        # ---- the engine's files are kept the first time it runs, and then come from the copy
        pg.goto(APP + '#line.fried-liver'); pg.reload(); pg.wait_for_timeout(1200)
        pg.keyboard.press('End'); pg.wait_for_timeout(200); pg.click('#cEng')
        pg.wait_for_function("EngineUI.r && EngineUI.r.d >= 6", timeout=60000)
        eng = pg.evaluate("caches.open('pb1-kept').then(c => c.keys()).then(ks => ks.map(r => new URL(r.url).pathname).filter(p => p.startsWith('/engine/')).sort())")
        print('engine kept:', eng); assert eng == ['/engine/stockfish-19-lite-single.js', '/engine/stockfish-19-lite-single.wasm'], eng
        ctx.set_offline(True); pg.reload(); pg.wait_for_timeout(1500)
        pg.keyboard.press('End'); pg.wait_for_timeout(200)
        if pg.locator('#cEng[aria-pressed="false"]').count(): pg.click('#cEng')
        pg.wait_for_function("EngineUI.r && EngineUI.r.d >= 6", timeout=60000); print('the engine runs with no connection')
        ctx.set_offline(False)

        # ---- a newer page: shown on the next opening, and the kept copy replaced
        idx = Path(site.dir) / 'index.html'; old = idx.read_text()
        idx.write_text(old.replace('<title>mychessprep</title>', '<title>mychessprep 2</title>', 1)); assert 'mychessprep 2' in idx.read_text()
        pg.goto(APP); pg.wait_for_timeout(1200); assert pg.title() == 'mychessprep 2', pg.title()
        pg.wait_for_timeout(800); ctx.set_offline(True); pg.reload(); pg.wait_for_timeout(1500)
        assert pg.title() == 'mychessprep 2', 'the kept copy is the newer page'
        ctx.set_offline(False); idx.write_text(old)

        # ---- the manifest is never held back by its kept copy (the app's name changed once): a new one is read at once,
        #      and the kept one answers with no connection. A picture: its kept copy now, the new one the next time
        name = "fetch('manifest.webmanifest', {cache: 'no-store'}).then(r => r.json()).then(j => j.name)"
        assert pg.evaluate(name) == 'mychessprep'
        mf = Path(site.dir) / 'manifest.webmanifest'; mold = mf.read_text(); mf.write_text(mold.replace('"mychessprep"', '"mychessprep 3"', 1))
        assert pg.evaluate(name) == 'mychessprep 3', 'a changed manifest is read from the network'
        ctx.set_offline(True); assert pg.evaluate(name) == 'mychessprep 3', 'and kept for when there is no connection'
        ctx.set_offline(False); mf.write_text(mold); assert pg.evaluate(name) == 'mychessprep'
        size = "fetch('icon-192.png', {cache: 'no-store'}).then(r => r.arrayBuffer()).then(b => b.byteLength)"
        ic = Path(site.dir) / 'icon-192.png'; iold = ic.read_bytes(); n0 = pg.evaluate(size); assert n0 == len(iold)
        ic.write_bytes(iold + b'\0' * 7); first = pg.evaluate(size); pg.wait_for_timeout(500); second = pg.evaluate(size)
        ctx.set_offline(True); third = pg.evaluate(size); ctx.set_offline(False); ic.write_bytes(iold)
        print('a changed picture:', n0, first, second, third); assert first == n0 and second == n0 + 7 and third == n0 + 7
        pg.evaluate(size); pg.wait_for_timeout(400)

        # ---- the player's data is never answered from a copy: a request to another host goes to the network
        seen = []
        ctx.route('https://api.chess.com/**', lambda r: (seen.append(r.request.url), r.fulfill(status=200, content_type='application/json', body=json.dumps({'n': len(seen)})))[-1])
        got = pg.evaluate("(async () => { const a = await (await fetch('https://api.chess.com/pub/player/x')).json(), b = await (await fetch('https://api.chess.com/pub/player/x')).json(); return [a.n, b.n]; })()")
        assert got == [1, 2] and len(seen) == 2, (got, seen)
        print('other hosts go to the network:', got)
        pg.close()

        # ---- Settings: Install as an app. Chromium hands the page its prompt: a button. On an iPhone: the two steps.
        d = b.new_context(viewport={'width': 1280, 'height': 900}); q = d.new_page(); hook(q, 'desktop'); q.goto(APP); q.wait_for_timeout(1000)
        q.click('#setBtn'); q.wait_for_timeout(300)
        row = ' '.join(q.inner_text('#installRow').split()); print('install row:', row); assert row.startswith('Install as an app')
        q.evaluate("(() => { const e = new Event('beforeinstallprompt'); e.prompt = () => { window._asked = 1; }; e.userChoice = Promise.resolve({outcome: 'accepted'}); dispatchEvent(e); })()"); q.wait_for_timeout(200)
        assert q.locator('#installRow [data-install]').count() == 1
        q.click('#installRow [data-install]'); q.wait_for_timeout(300); assert q.evaluate('window._asked') == 1 and q.locator('#installRow [data-install]').count() == 0
        q.close(); d.close()
        IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1'
        i = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, user_agent=IOS); q = i.new_page(); hook(q, 'iphone'); q.goto(APP); q.wait_for_timeout(1000)
        q.click('#setBtn'); q.wait_for_timeout(300); q.locator('#installRow').scroll_into_view_if_needed()
        row = ' '.join(q.inner_text('#installRow').split()); print('on an iPhone:', row)
        assert 'Share' in row and 'Add to Home Screen' in row and q.locator('#installRow .insteps li').count() == 2 and q.evaluate('document.documentElement.scrollWidth') <= 390
        q.screenshot(path=out + 'pwa_install_iphone.png')
        # inside the installed app there is nothing to install
        q.evaluate("Object.defineProperty(navigator, 'standalone', {value: true, configurable: true}); Settings.render()"); assert q.locator('#installRow').count() == 0
        q.close(); i.close()
        # the claude.ai copy has no manifest, and no row
        from assemble import HEAD_PLAIN
        plain = Path(site.dir) / 'plain.html'; body = (ROOT / 'data' / 'build' / 'playbook.html').read_text()
        plain.write_text(HEAD_PLAIN + body + '</body></html>')
        a = b.new_context(viewport={'width': 1280, 'height': 900}); q = a.new_page(); hook(q, 'artifact'); q.goto(APP + 'plain.html'); q.wait_for_timeout(1000)
        q.click('#setBtn'); q.wait_for_timeout(300); assert q.locator('#setPanel .setrow').count() > 3 and q.locator('#installRow').count() == 0
        q.close(); a.close()
        b.close()
finally:
    site.stop()
print('ERRORS:', errors)
assert not errors
print('pwa checks passed')
