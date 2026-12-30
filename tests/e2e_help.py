"""Help: the ? beside Settings and the account, and the sheet it opens (a search, the questions by subject, the keys the
boards answer to). On a phone with no room left in the corner, Settings opens it. Over local HTTP, the website's page."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []
site = Site(docs=True); URL = site.start()


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def notation(text):
    bad = [m for m in re.findall(r'\b[a-h][1-8]\b', text) if m not in ('f7', 'f2')]
    return bad + re.findall(r'\b[KQRBN]x?[a-h][1-8]\b|\bO-O\b', text)


OPEN = "!document.getElementById('helpSheet').hidden"
try:
  with sync_playwright() as p:
    b = launch(p)
    # ---- a wide screen: Help is a row of the sidebar's foot, after Settings
    ctx = b.new_context(viewport={'width': 1280, 'height': 860}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL + '#course'); pg.wait_for_timeout(1200); pg.evaluate("Coach.hush && Coach.hush()")
    rows = pg.evaluate("[...document.querySelectorAll('.corner > *')].filter(e => e.offsetParent).map(e => e.id)"); print('the sidebar foot:', rows)
    assert rows.index('helpBtn') == rows.index('setBtn') + 1 and pg.inner_text('#helpBtn').strip() == 'Help', rows
    pg.click('#helpBtn'); pg.wait_for_timeout(400)
    st = pg.evaluate(f"[{OPEN}, document.activeElement.id, [...document.querySelectorAll('#helpPanel .hsec')].map(s => s.dataset.hsec), document.querySelectorAll('#helpPanel .hq').length]"); print('open:', st)
    assert st[0] and st[1] == 'helpQ' and st[2] == ['start', 'board', 'learn', 'quizzes', 'endings', 'mini', 'progress', 'games', 'account', 'keys'] and st[3] >= 20, st
    text = pg.inner_text('#helpPanel'); assert not notation(text) and 'your book' in text.lower() and 'admin' not in text.lower() and 'Drill' not in text, notation(text)
    # a question opens to its answer: short lines, the arrows in their colours, the signs as the board draws them
    pg.click('#helpPanel .hq:has-text("What do the arrows mean?") > summary'); pg.wait_for_timeout(200)
    arr = pg.evaluate("[...document.querySelectorAll('#helpPanel .hq[open] li')].map(l => [l.innerText.split(':')[0].trim(), !!l.querySelector('.hsw')])"); print('the arrows:', arr)
    assert [a[0] for a in arr] == ['Green', 'Red', 'Purple', 'Blue', 'Orange'] and all(a[1] for a in arr), arr
    pg.click('#helpPanel .hq:has-text("What do the signs") > summary'); pg.wait_for_timeout(200)
    assert pg.locator('#helpPanel .hq[open] .mki').count() == 4, 'the four marks, drawn as on the board'
    # the search: every word must be there; the answers it finds stand open; nothing found says so
    pg.fill('#helpQ', 'streak'); pg.wait_for_timeout(200)
    found = pg.evaluate("[...document.querySelectorAll('#helpPanel .hq')].map(q => [q.querySelector('summary').innerText, q.open])"); print('streak:', found)
    assert found and all(f[1] for f in found) and any('streak' in f[0].lower() for f in found) and len(found) < 8, found
    pg.fill('#helpQ', 'flip board'); pg.wait_for_timeout(200)
    assert pg.locator('#helpPanel .hkeys').count() == 1 and 'Flip the board' in pg.inner_text('#helpPanel .hkeys'), 'the keys are searched too'
    pg.fill('#helpQ', 'zebra crossing'); pg.wait_for_timeout(200)
    assert pg.locator('#helpPanel .hq').count() == 0 and 'Nothing in the help mentions' in pg.inner_text('#helpPanel .hnone')
    pg.fill('#helpQ', ''); pg.wait_for_timeout(200); assert pg.locator('#helpPanel .hq').count() == st[3]
    pg.screenshot(path=out + 'h_open.png')
    # Escape closes it and gives the focus back; ? opens it from anywhere but a field; not while typing
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300); assert pg.evaluate(f"[{OPEN}, document.activeElement.id]") == [False, 'helpBtn']
    pg.keyboard.press('Shift+Slash'); pg.wait_for_timeout(300); assert pg.evaluate(OPEN), '? opens Help'
    pg.focus('#helpQ'); pg.keyboard.type('?'); pg.wait_for_timeout(100); assert pg.input_value('#helpQ') == '?' and pg.evaluate(OPEN), 'a ? typed in the search is a ?'
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # the boards' keys wait while it is open
    pg.evaluate("useSide('w'); openLine('setup', 3)"); pg.wait_for_timeout(400); i0 = pg.evaluate('S.i')
    pg.keyboard.press('Shift+Slash'); pg.wait_for_timeout(300); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    assert pg.evaluate('S.i') == i0, 'the lesson does not step behind Help'
    # Settings and Help: one sheet at a time
    pg.keyboard.press('Escape'); pg.click('#setBtn'); pg.wait_for_timeout(200); pg.keyboard.press('Shift+Slash'); pg.wait_for_timeout(300)
    assert pg.evaluate(f"[{OPEN}, document.getElementById('setSheet').hidden]") == [True, True]
    # the tour from Help
    pg.click('[data-helptour]'); pg.wait_for_timeout(600); assert pg.evaluate(f"[Tour.on, {OPEN}]") == [True, False]
    pg.evaluate("Tour.close()"); ctx.close()

    # ---- the header between a tablet and the sidebar: a ? on a tile beside the gear, with its tip
    c2 = b.new_context(viewport={'width': 1024, 'height': 768}); q = c2.new_page(); hook(q)
    q.goto(URL + '#course'); q.wait_for_timeout(1200)
    box = q.evaluate("(() => { const R = e => e.getBoundingClientRect(), h = R(document.getElementById('helpBtn')), g = R(document.getElementById('setBtn')); return [Math.round(h.width), Math.round(h.height), Math.round(h.left - g.right), Math.round(h.top - g.top)]; })()")
    print('the ? in the header:', box); assert box[0] == box[1] >= 40 and 0 <= box[2] <= 12 and box[3] == 0, box
    q.hover('#helpBtn'); q.wait_for_timeout(700)
    tip = q.evaluate("(() => { const t = document.getElementById('tipbox'); return t && t.classList.contains('on') ? t.innerText.replace(/\\s+/g, ' ').trim() : null; })()")
    assert tip and tip.startswith('Help') and tip.endswith('?'), tip
    c2.close()

    # ---- phones: a bottom sheet with no keys to press; on the smallest, with Sign in in the corner, Settings opens it
    for w in (390, 320):
        ph = b.new_context(viewport={'width': w, 'height': 760}, is_mobile=True, has_touch=True); t = ph.new_page(); hook(t)
        t.goto(URL + '#course'); t.wait_for_timeout(1200)
        t.evaluate("(() => { const a = document.getElementById('acctBtn'); a.hidden = false; a.classList.add('out'); a.textContent = 'Sign in'; fitBrand(); })()"); t.wait_for_timeout(200)
        off = t.evaluate("document.querySelector('header.top').classList.contains('helpoff')"); print(w, 'help off the corner:', off)
        if w == 390:
            assert not off; t.tap('#helpBtn')
        else:
            assert off and t.evaluate("getComputedStyle(document.getElementById('helpBtn')).display") == 'none'
            t.tap('#setBtn'); t.wait_for_timeout(300); assert t.locator('[data-sethelp]').count() == 1; t.tap('[data-sethelp]')
        t.wait_for_timeout(400)
        sh = t.evaluate(f"(() => {{ const r = document.getElementById('helpPanel').getBoundingClientRect(); return [{OPEN}, getComputedStyle(document.querySelector('#helpPanel .hkeys')).display, Math.round(r.left), Math.round(r.right), document.activeElement.className, document.getElementById('setSheet').hidden]; }})()")
        print(w, 'the sheet:', sh); assert sh[0] and sh[1] == 'none' and 0 <= sh[2] <= 16 and w - 16 <= sh[3] <= w and sh[4] == 'x' and sh[5], sh
        small = t.evaluate("[...document.querySelectorAll('#helpPanel button, #helpPanel summary, #helpPanel input')].filter(e => e.offsetParent).map(e => e.getBoundingClientRect()).filter(r => r.height < 40).length"); assert small == 0, small
        assert t.evaluate("document.getElementById('helpPanel').scrollWidth <= document.getElementById('helpPanel').clientWidth + 1"), 'nothing sideways'
        t.screenshot(path=out + f'h_phone_{w}.png')
        ph.close()
    print('errors', errors)
    assert not errors, errors
    b.close()
finally:
    site.stop()
print('help checks passed')
