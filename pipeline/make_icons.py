"""The app's icons, for the home screen and the browser tab (not part of the build: run it when the mark changes).

The mark is the header's (app/mark.py): a bishop between two pawns on a green board. The same drawing at every size, the browser
tab's included, so the tab, the header, the home screen and a shared link all show one thing. Written into docs/, where the website is served from:
  apple-touch-icon.png      180: iPhone and iPad home screens (square and opaque, the tile filling it: iOS rounds the corners itself)
  icon-192.png, icon-512.png     the manifest's: the tile as drawn, corners rounded, on its lip
  icon-maskable-512.png     the manifest's for Android's shaped icons: the tile filling it, everything on it inside the safe middle
  favicon.svg, favicon-32.png    the browser tab: the same tile
  og.png                    1200x630: the picture a link to the site shows where it is shared

python3 pipeline/make_icons.py   (needs Playwright's Chromium, like the tests)"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app')); sys.path.insert(0, str(ROOT / 'tests'))
from pieces import piece_svg_inner  # noqa: E402
from mark import logo, version  # noqa: E402
PAGE, INK = '#EDF1EC', '#12201A'
NAME = 'mychessprep.com'


def mark(size, tile=True, fit=1.0, u='i'):
    """The mark as an SVG of `size`: see app/mark.py for what the others say."""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 48 48">{logo(u=u, tile=tile, fit=fit)}</svg>'


def board(sq=64):
    """A small board after the Italian's first moves, for the shared-link picture."""
    rows = ['r1bqkbnr', 'pppp1ppp', '2n5', '4p3', '2B1P3', '5N2', 'PPPP1PPP', 'RNBQK2R']
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{8 * sq}" height="{8 * sq}" viewBox="0 0 360 360">'
    for r in range(8):
        f = 0
        for ch in rows[r]:
            n = int(ch) if ch.isdigit() else 1
            for _ in range(n):
                s += f'<rect x="{f * 45}" y="{r * 45}" width="45" height="45" fill="{"#E6ECE2" if (r + f) % 2 == 0 else "#84A390"}"/>'
                if not ch.isdigit(): s += f'<g transform="translate({f * 45} {r * 45})">{piece_svg_inner("w" if ch.isupper() else "b", ch.lower())}</g>'
                f += 1
    return s + '</svg>'


def main():
    out = ROOT / 'docs'
    (out / 'favicon.svg').write_text(mark(64))
    jobs = [('apple-touch-icon.png', 180, mark(180, tile=False, fit=.94)), ('icon-192.png', 192, mark(192)), ('icon-512.png', 512, mark(512)),
            ('icon-maskable-512.png', 512, mark(512, tile=False, fit=.76)), ('favicon-32.png', 32, mark(32))]
    og = f'''<div style="width:1200px;height:630px;background:{PAGE};display:flex;align-items:center;gap:64px;padding:0 72px;box-sizing:border-box;font-family:Barlow,'Segoe UI',sans-serif;color:{INK}">
      <div style="flex:none;border-radius:10px;overflow:hidden;box-shadow:0 0 0 2px #D0D9D2;line-height:0">{board(58)}</div>
      <div><div style="margin-bottom:30px;line-height:0">{mark(112, u='o')}</div>
        <div style="font:700 72px/1 Barlow,'Segoe UI',sans-serif;letter-spacing:-.03em;white-space:nowrap">{NAME}</div>
        <div style="font:500 31px/1.3 Barlow,'Segoe UI',sans-serif;color:#566960;margin-top:26px;max-width:520px">Chess openings built from your own games. No notation.</div></div></div>'''
    from e2e_white import CH
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CH, args=['--no-sandbox']) if CH else p.chromium.launch()
        for name, size, svg in jobs:
            pg = b.new_page(viewport={'width': size, 'height': size})
            pg.set_content(f'<body style="margin:0;background:transparent">{svg}</body>')
            pg.screenshot(path=str(out / name), omit_background=True, clip={'x': 0, 'y': 0, 'width': size, 'height': size}); pg.close()
            print(name, (out / name).stat().st_size)
        pg = b.new_page(viewport={'width': 1200, 'height': 630})
        fonts = Path('/home/claude/google/fonts/ofl')
        css = ''
        if fonts.exists():
            import base64
            for fam, f, w, st in (('Barlow', 'barlow/Barlow-Regular.ttf', 400, 'normal'), ('Barlow', 'barlow/Barlow-Bold.ttf', 700, 'normal'), ('Barlow', 'barlow/Barlow-Medium.ttf', 500, 'normal')):
                if (fonts / f).exists(): css += f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{st};src:url(data:font/ttf;base64,{base64.b64encode((fonts / f).read_bytes()).decode()})}}"
        pg.set_content(f'<style>{css}</style><body style="margin:0">{og}</body>'); pg.wait_for_timeout(400)
        pg.screenshot(path=str(out / 'og.png')); print('og.png', (out / 'og.png').stat().st_size)
        b.close()


    # the manifest's icons under the drawing's version, as the page's own links are (assemble.py)
    import re
    mf = out / 'manifest.webmanifest'
    mf.write_text(re.sub(r'(icon-(?:maskable-)?\d+\.png)(\?v=\w+)?"', lambda m: f'{m.group(1)}?v={version()}"', mf.read_text()))
    print('version', version())


if __name__ == '__main__':
    main()
