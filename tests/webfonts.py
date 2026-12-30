"""The app's two typefaces from a local copy, for a test that measures type (Google Fonts is not reachable from the
test environment, so a page falls back on a system font unless FONTS_DIR points at the `ofl` folder of a google/fonts
checkout: barlow and barlowcondensed). use(ctx) serves them to a browser context; True when it did."""
import os
from pathlib import Path
FONTS_DIR = os.environ.get('FONTS_DIR')
FACES = [('Barlow', 'normal', 400, 'barlow', 'Barlow-Regular.ttf'), ('Barlow', 'normal', 500, 'barlow', 'Barlow-Medium.ttf'), ('Barlow', 'normal', 600, 'barlow', 'Barlow-SemiBold.ttf'), ('Barlow', 'normal', 700, 'barlow', 'Barlow-Bold.ttf'),
         ('Barlow Condensed', 'normal', 500, 'barlowcondensed', 'BarlowCondensed-Medium.ttf'), ('Barlow Condensed', 'normal', 600, 'barlowcondensed', 'BarlowCondensed-SemiBold.ttf'), ('Barlow Condensed', 'normal', 700, 'barlowcondensed', 'BarlowCondensed-Bold.ttf')]
CSS = '\n'.join(f'@font-face{{font-family:"{fam}";font-style:{st};font-weight:{wt};src:url(https://fonts.gstatic.com/local/{f}) format("truetype")}}' for fam, st, wt, _, f in FACES)
def have(): return bool(FONTS_DIR) and all((Path(FONTS_DIR) / d / f).exists() for _, _, _, d, f in FACES)
def use(ctx):
    if not have(): return False
    where = {f: d for _, _, _, d, f in FACES}
    def font(route):
        name = route.request.url.rsplit('/', 1)[1]
        if name in where: route.fulfill(status=200, content_type='font/ttf', body=(Path(FONTS_DIR) / where[name] / name).read_bytes())
        else: route.abort()
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=CSS))
    ctx.route('https://fonts.gstatic.com/**', font)
    return True
