"""The mark: a bishop in one piece, cut by its slit, on a rounded square of the accent green.

One drawing, used by the page's header (assemble.py puts it in at <!--__MARK__-->, in the theme's own colours) and by
the icons and the shared-link picture (pipeline/make_icons.py, in fixed colours). It is drawn in a 48 by 48 box: the
bishop stands from 6.2 to 43.8, a little under four fifths of the side."""
BISHOP = ('M24 6.2 C25.5 6.2 26.7 7.4 26.7 8.9 C26.7 9.9 26.2 10.7 25.4 11.2 C30.6 15.2 33 19.6 32.5 23.6 C32.1 26.6 30.1 28.7 27.2 29.6 '
          'L27.2 30.6 L29.6 30.6 C30.5 30.6 31.2 31.3 31.2 32.2 C31.2 33.1 30.5 33.8 29.6 33.8 L27.9 33.8 C28.6 36.8 31.4 38.4 33.2 40.4 '
          'L33.9 40.4 C34.9 40.4 35.6 41.2 35.6 42.1 C35.6 43.1 34.9 43.8 33.9 43.8 L14.1 43.8 C13.1 43.8 12.4 43.1 12.4 42.1 '
          'C12.4 41.2 13.1 40.4 14.1 40.4 L14.8 40.4 C16.6 38.4 19.4 36.8 20.1 33.8 L18.4 33.8 C17.5 33.8 16.8 33.1 16.8 32.2 '
          'C16.8 31.3 17.5 30.6 18.4 30.6 L20.8 30.6 L20.8 29.6 C17.9 28.7 15.9 26.6 15.5 23.6 C15 19.6 17.4 15.2 22.6 11.2 '
          'C21.8 10.7 21.3 9.9 21.3 8.9 C21.3 7.4 22.5 6.2 24 6.2 Z')
SLIT = 'M27.6 16.6 L23.2 23.4'
TALL = (43.8 - 6.2) / 48      # the bishop's height as a share of the box


def inner(fg, bg):
    """The bishop and its slit, for a 48 by 48 box: `fg` the bishop, `bg` what shows through the slit."""
    return f'<path d="{BISHOP}" fill="{fg}"/><path d="{SLIT}" fill="none" stroke="{bg}" stroke-width="2.4" stroke-linecap="round"/>'
