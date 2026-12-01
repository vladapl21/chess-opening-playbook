"""The mark: a bishop between two pawns on a green tile that is a chessboard, lit from the upper left.

One drawing, the same at every size: the page's header (assemble.py puts it in at <!--__MARK__-->, its colours the
page's --lg-* tokens), the icons, the browser tab's and the shared-link picture (pipeline/make_icons.py, the same
colours written out). It is drawn in a 48 by 48 box, back to front:

  the tile     a rounded square, lighter at the top than at the bottom, on a darker lip (the side of a button);
  the board    four squares by four, the light ones a tint of the tile: a board, and the only pattern on it;
  the pawns    one each side of the bishop, a shade darker than the tile: the rest of the pieces, in the background;
  the shadow   the bishop's, long and hard-edged, falling to the lower right;
  the bishop   in one piece, cream, its right side a shade darker, cut by its slit.

Two colours and no more: the tile's green in its shades, and the bishop's cream. An earlier drawing had gold stars
and a sheen across the top, and was sent back as too much; nothing here is decoration that is not chess."""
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
COLORS = {'top': '#2BBF8B', 'bot': '#0F7A57', 'lip': '#075A3E', 'deep': '#06482F', 'cream': '#FFFBEF', 'shade': '#E7DCC2'}
RADIUS = 11.2 / 48            # the tile's corners, as a share of its side
LIP = 2.6
BOARD = 4                     # squares a side


def tokens():
    """The colours as the page's custom properties."""
    return ';'.join(f'--lg-{k}:{v}' for k, v in COLORS.items())


def version():
    """A few letters that change when the drawing does: the icons' addresses carry them (favicon.svg?v=…), because a
    browser keeps a tab's icon for weeks under an address it has seen."""
    import hashlib
    return hashlib.md5(logo().encode()).hexdigest()[:6]


def squares(odd):
    """Every other square of the board: the light ones, or (odd) the others, which take their place under the pointer."""
    q = 48 / BOARD
    return ''.join(f'<rect x="{f * q:g}" y="{r * q:g}" width="{q:g}" height="{q:g}"/>' for r in range(BOARD) for f in range(BOARD) if (r + f) % 2 == odd)


def logo(u='m', tile=True, fit=1.0, css=False):
    """The mark, for a 48 by 48 box.

    u       a few letters that make its ids its own (two marks on one page must not share a gradient)
    tile    the rounded tile on its lip; False fills the whole box and leaves the corners to whoever cuts them (iOS, Android)
    fit     the size of the pieces on the tile, 1 for the tile as drawn (less, to stay inside Android's safe middle)
    css     colours as the page's tokens (var(--lg-top)); False writes them out"""
    c = (lambda n: f'var(--lg-{n})') if css else (lambda n: COLORS[n])
    fill = lambda n, more='': f'style="fill:{c(n)}{";" + more if more else ""}"'
    lip = LIP if tile else 0
    rx = 48 * RADIUS if tile else 0
    k = .86
    s = (f'<defs><linearGradient id="lg{u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:{c("top")}"/><stop offset="1" style="stop-color:{c("bot")}"/></linearGradient>'
         f'<clipPath id="lt{u}"><rect width="48" height="{48 - lip}" rx="{rx:.2f}"/></clipPath><clipPath id="lb{u}"><path d="{BISHOP}"/></clipPath></defs>')
    if tile: s += f'<rect width="48" height="48" rx="{rx:.2f}" {fill("lip")}/>'
    s += f'<g clip-path="url(#lt{u})"><rect width="48" height="48" fill="url(#lg{u})"/>'
    s += f'<g fill="#fff" opacity=".1"><g class="mq">{squares(0)}</g><g class="mq mq2" opacity="0">{squares(1)}</g></g>'
    s += f'<g transform="translate(24 {24 - lip / 2:.2f}) scale({fit}) translate(-24 {-(24 - lip / 2):.2f})">'
    for dx in (-14.5, 14.5): s += f'<g transform="translate({24 + dx} {31 - lip / 2:.2f}) scale(.56) translate(-24 -27)"><path d="{PAWN}" {fill("deep", "opacity:.42")}/></g>'
    s += f'<g transform="translate(24 {24 - lip / 2:.2f}) scale({k}) translate(-24 -25)">'
    s += f'<path d="M12.4 42 L35.6 42 L90 96.4 L90 72 L32 14 L20 30 Z" {fill("deep", "opacity:.24")}/>'
    s += (f'<g class="mb"><path d="{BISHOP}" {fill("cream")}/><g clip-path="url(#lb{u})"><path d="M27.5 0 C31 14 31 30 28.5 48 L48 48 L48 0 Z" {fill("shade")}/></g>'
          f'<path d="{SLIT}" fill="none" style="stroke:{c("bot")}" stroke-width="2.4" stroke-linecap="round"/></g></g>')
    return s + '</g></g>'
