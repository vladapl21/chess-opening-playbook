"""The mark: a bishop between two pawns on a green tile, lit from the upper left.

One drawing, used by the page's header (assemble.py puts it in at <!--__MARK__-->, its colours the page's --lg-* tokens)
and by the icons and the shared-link picture (pipeline/make_icons.py, the same colours written out). It is drawn in a
48 by 48 box, back to front:

  the tile     a rounded square, lighter at the top than at the bottom, on a darker lip (the side of a button), with a
               sheen across its top;
  the pawns    one each side of the bishop, a shade darker than the tile: the rest of the board, in the background;
  the shadow   the bishop's, long and hard-edged, falling to the lower right;
  the bishop   in one piece, cream, its right side a shade darker, cut by its slit;
  the sparks   two or three four-pointed stars in gold, each on its own darker gold.

What the reading on app icons comes down to, and what this keeps to: one subject that fills the middle, no words, a
light-to-dark gradient from the top, shadows as hard-edged tints of the colour they fall on, and nothing that the
smallest size needs in order to be read (the tab's 16 and 32 drop the pawns and take the bishop larger: `detail=False`)."""
BISHOP = ('M24 6.2 C25.5 6.2 26.7 7.4 26.7 8.9 C26.7 9.9 26.2 10.7 25.4 11.2 C30.6 15.2 33 19.6 32.5 23.6 C32.1 26.6 30.1 28.7 27.2 29.6 '
          'L27.2 30.6 L29.6 30.6 C30.5 30.6 31.2 31.3 31.2 32.2 C31.2 33.1 30.5 33.8 29.6 33.8 L27.9 33.8 C28.6 36.8 31.4 38.4 33.2 40.4 '
          'L33.9 40.4 C34.9 40.4 35.6 41.2 35.6 42.1 C35.6 43.1 34.9 43.8 33.9 43.8 L14.1 43.8 C13.1 43.8 12.4 43.1 12.4 42.1 '
          'C12.4 41.2 13.1 40.4 14.1 40.4 L14.8 40.4 C16.6 38.4 19.4 36.8 20.1 33.8 L18.4 33.8 C17.5 33.8 16.8 33.1 16.8 32.2 '
          'C16.8 31.3 17.5 30.6 18.4 30.6 L20.8 30.6 L20.8 29.6 C17.9 28.7 15.9 26.6 15.5 23.6 C15 19.6 17.4 15.2 22.6 11.2 '
          'C21.8 10.7 21.3 9.9 21.3 8.9 C21.3 7.4 22.5 6.2 24 6.2 Z')
SLIT = 'M27.6 16.6 L23.2 23.4'
PAWN = ('M24 14 C26.6 14 28.6 16 28.6 18.6 C28.6 20.3 27.7 21.8 26.4 22.6 L26.4 23.2 L28 23.2 C28.8 23.2 29.4 23.8 29.4 24.6 C29.4 25.4 28.8 26 28 26 '
        'L26.9 26 C27.4 31 30.2 34.2 32.4 37 L33 37 C34 37 34.8 37.8 34.8 38.8 L34.8 40 L13.2 40 L13.2 38.8 C13.2 37.8 14 37 15 37 L15.6 37 '
        'C17.8 34.2 20.6 31 21.1 26 L20 26 C19.2 26 18.6 25.4 18.6 24.6 C18.6 23.8 19.2 23.2 20 23.2 L21.6 23.2 L21.6 22.6 C20.3 21.8 19.4 20.3 19.4 18.6 C19.4 16 21.4 14 24 14 Z')
TALL = (43.8 - 6.2) / 48      # the bishop's height as a share of the box
# the colours, by the names the page's tokens have (--lg-top and so on): the same in both themes, a mark keeps its own
COLORS = {'top': '#35CF98', 'bot': '#0E7C58', 'lip': '#075A3E', 'deep': '#06482F', 'cream': '#FFFBEF', 'shade': '#E7DCC2', 'gold': '#FFD23F', 'gold2': '#E39B12'}
RADIUS = 11.2 / 48            # the tile's corners, as a share of its side
LIP = 2.6


def tokens():
    """The colours as the page's custom properties."""
    return ';'.join(f'--lg-{k}:{v}' for k, v in COLORS.items())


def spark(cx, cy, r, k=.34):
    """A four-pointed star around (cx, cy), `r` from the middle to a point."""
    a, b = r * k * .5, r * k
    return (f'M{cx:.2f} {cy - r:.2f} C{cx + a:.2f} {cy - b:.2f} {cx + b:.2f} {cy - a:.2f} {cx + r:.2f} {cy:.2f} C{cx + b:.2f} {cy + a:.2f} {cx + a:.2f} {cy + b:.2f} {cx:.2f} {cy + r:.2f} '
            f'C{cx - a:.2f} {cy + b:.2f} {cx - b:.2f} {cy + a:.2f} {cx - r:.2f} {cy:.2f} C{cx - b:.2f} {cy - a:.2f} {cx - a:.2f} {cy - b:.2f} {cx:.2f} {cy - r:.2f} Z')


def logo(u='m', tile=True, fit=1.0, detail=True, css=False):
    """The mark, for a 48 by 48 box.

    u       a few letters that make its ids its own (two marks on one page must not share a gradient)
    tile    the rounded tile on its lip; False fills the whole box and leaves the corners to whoever cuts them (iOS, Android)
    fit     the size of everything on the tile, 1 for the tile as drawn (less, to stay inside Android's safe middle)
    detail  the pawns and the third spark; False for the smallest sizes, where the bishop is drawn larger alone
    css     colours as the page's tokens (var(--lg-top)); False writes them out"""
    c = (lambda n: f'var(--lg-{n})') if css else (lambda n: COLORS[n])
    fill = lambda n, more='': f'style="fill:{c(n)}{";" + more if more else ""}"'
    lip = LIP if tile else 0
    rx = 48 * RADIUS if tile else 0
    k = .86 if detail else 1.0
    s = (f'<defs><linearGradient id="lg{u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:{c("top")}"/><stop offset="1" style="stop-color:{c("bot")}"/></linearGradient>'
         f'<clipPath id="lt{u}"><rect width="48" height="{48 - lip}" rx="{rx:.2f}"/></clipPath><clipPath id="lb{u}"><path d="{BISHOP}"/></clipPath></defs>')
    if tile: s += f'<rect width="48" height="48" rx="{rx:.2f}" {fill("lip")}/>'
    s += f'<g clip-path="url(#lt{u})"><rect width="48" height="48" fill="url(#lg{u})"/><path d="M0 0 H48 V9 C34 15 14 15 0 21 Z" fill="#fff" opacity=".13"/>'
    s += f'<g transform="translate(24 {24 - lip / 2:.2f}) scale({fit}) translate(-24 {-(24 - lip / 2):.2f})">'
    if detail:
        for dx in (-14.5, 14.5): s += f'<g transform="translate({24 + dx} {31 - lip / 2:.2f}) scale(.56) translate(-24 -27)"><path d="{PAWN}" {fill("deep", "opacity:.42")}/></g>'
    s += f'<g transform="translate(24 {24 - lip / 2:.2f}) scale({k}) translate(-24 -25)">'
    s += f'<path d="M12.4 42 L35.6 42 L90 96.4 L90 72 L32 14 L20 30 Z" {fill("deep", "opacity:.30")}/>'
    s += (f'<g class="mb"><path d="{BISHOP}" {fill("cream")}/><g clip-path="url(#lb{u})"><path d="M27.5 0 C31 14 31 30 28.5 48 L48 48 L48 0 Z" {fill("shade")}/></g>'
          f'<path d="{SLIT}" fill="none" style="stroke:{c("bot")}" stroke-width="2.4" stroke-linecap="round"/></g></g>')
    for i, (x, y, r) in enumerate(((38.2, 11.4, 4.6), (9.6, 17.6, 2.6), (41.2, 22.5, 1.9)) if detail else ((39.4, 10.6, 5.2), (8.6, 16.4, 3.2))):
        s += f'<g class="ms ms{i}"><path d="{spark(x + .5, y + .7, r)}" {fill("gold2")}/><path d="{spark(x, y, r)}" {fill("gold")}/></g>'
    return s + '</g></g>'
