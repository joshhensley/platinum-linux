"""Original paper icons for common document MIME types."""
import cairo

ALIASES = {
    'mime-paper-blank': 'application-x-zerosize',
    'mime-paper-generic': 'application-octet-stream application-x-generic',
    'mime-paper-text': (
        'gtk-file text-plain text-x-generic text-log text-markdown text-vtt text-x-log '
        'application-json application-toml application-yaml'
    ),
    'mime-paper-image': (
        'image-x-generic media-image image-avif image-bmp image-gif image-heic image-heif '
        'image-jpeg image-png image-svg+xml image-tiff image-webp image-x-xpixmap'
    ),
    'mime-paper-audio': (
        'audio-x-generic media-audio audio-aac audio-flac audio-mpeg audio-mp4 audio-x-wav '
        'audio-x-vorbis+ogg application-ogg'
    ),
    'mime-paper-archive': (
        'package-x-generic application-gzip application-x-7z-compressed '
        'application-x-archive application-x-bzip-compressed-tar application-x-bzip2 '
        'application-x-bzip2-compressed-tar application-x-compressed-tar application-vnd.rar '
        'application-x-rar-compressed '
        'application-x-tar application-x-xz application-x-xz-compressed-tar application-zip'
    ),
    'mime-paper-link': 'application-x-ms-shortcut application-x-mswinurl application-x-nautilus-link',
    'mime-paper-video': (
        'video-x-generic media-video video-mp4 video-mpeg video-ogg video-quicktime '
        'video-webm video-x-flv video-x-matroska video-x-msvideo'
    ),
    'mime-paper-unknown': 'unknown',
}

# Badges are legible without color. Keep each row aligned to the paper grid,
# including the narrow gaps between text lines or chain links.
BADGES = {
    'blank': (),
    'generic': (
        '.......', '.......', '.......', 'K..K..K', '.......', '.......', '.......',
    ),
    'text': (
        'KKKKKKK', '.......', 'KKKKKK.', '.......', 'KKKKKKK', '.......', 'KKKK...',
    ),
    'image': (
        'KKKKKKK', 'KSSSYSK', 'KSSSSSK', 'KGSGLSK', 'KGGLLGK', 'KGGGGGK', 'KKKKKKK',
    ),
    'audio': (
        '...VVV.', '...V..V', '...V..V', '...V...', '.VVV...', 'VVVV...', '.VV....',
    ),
    'archive': (
        '...B...', '..YBY..', '...B...', '..YBY..', '...B...', '..BBB..', '..B.B..',
    ),
    'link': (
        '...VVVV', '...V.VV', '....V.V', '...V...', 'V.V....', 'VV.V...', 'VVVV...',
    ),
    'video': (
        'VVVVVVV', 'VVWVVVV', 'VVWWVVV', 'VVWWWVV', 'VVWWVVV', 'VVWVVVV', 'VVVVVVV',
    ),
    'unknown': (
        '.VVVVV.', 'VV...VV', '....VV.', '...VV..', '...V...', '.......', '...V...',
    ),
}

PALETTE = {
    'edge': '#3e3d51', 'paper': '#fbfaf6', 'bevel': '#fffefa',
    'shade': '#d9d7e2', 'fold': '#d3d0ec',
    'K': '#545265', 'S': '#96c6dd', 'Y': '#e8af52', 'G': '#427557',
    'L': '#78a56c', 'V': '#4e437f', 'B': '#7d532d', 'W': '#fbfaf6',
}


def draw(drawing, size):
    """Rasterize the badge and folded-paper silhouette on the target pixel grid."""
    badge = BADGES[drawing.removeprefix('mime-paper-')]
    image = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    painter = cairo.Context(image)

    def fill(key, left, top, width, height):
        color = PALETTE[key].removeprefix('#')
        rgb = [int(color[i:i+2], 16) / 255 for i in (0, 2, 4)]
        painter.set_source_rgb(*rgb)
        painter.rectangle(left, top, width, height)
        painter.fill()

    # Map the 16-unit design grid onto whole target pixels.
    edges = [round(i * size / 16) for i in range(17)]

    def box(key, x, y, width, height):
        fill(key, edges[x], edges[y], edges[x+width] - edges[x], edges[y+height] - edges[y])

    # The staircase cut gives the fold a firm outline at 16 px.
    for y in range(1, 15):
        right = min(14, 10 + y)
        box('edge', 2, y, right - 2, 1)
        if 1 < y < 14:
            box('paper', 3, y, right - 4, 1)
    box('bevel', 3, 2, 6, 1)
    box('bevel', 3, 3, 1, 10)
    box('shade', 3, 13, 10, 1)
    box('shade', 12, 6, 1, 7)
    box('shade', 9, 2, 1, 4)
    box('fold', 10, 3, 1, 2)
    box('fold', 11, 4, 1, 1)
    box('shade', 10, 5, 3, 1)

    for y, row in enumerate(badge, 6):
        for x, tone in enumerate(row, 4):
            if tone != '.':
                box(tone, x, y, 1, 1)
    return image


def draw_hidpi(drawing, size):
    """Render the fold and badge at physical resolution on the original paper grid."""
    kind = drawing.removeprefix('mime-paper-')
    if kind not in BADGES:
        raise KeyError(drawing)
    image = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(image)
    scale = size / 32
    ctx.scale(scale, scale)

    def paint(key):
        ctx.set_source_rgb(*(v / 255 for v in bytes.fromhex(PALETTE[key][1:])))
        ctx.fill()

    def rect(key, left, top, right, bottom):
        # Snap straight edges, including 24px artwork at odd scale factors.
        x, y, r, b = (round(n*scale)/scale for n in (left, top, right, bottom))
        ctx.rectangle(x, y, r-x, b-y)
        paint(key)

    def polygon(key, *points):
        for x, y in points:
            ctx.line_to(x, y)
        ctx.close_path()
        paint(key)

    def dot(key, x, y, radius):
        ctx.arc(x, y, radius, 0, 6.284)
        paint(key)

    # Keep the paper's outer bounds, with a continuous diagonal, bevel and
    # narrow shadow under the turned corner. The badge occupies x=8..22, y=12..26.
    polygon('edge', (4, 2), (20, 2), (28, 10), (28, 30), (4, 30))
    rect('paper', 5, 3, 19, 29)
    rect('paper', 19, 11, 27, 29)
    rect('bevel', 5, 3, 19, 4)
    rect('bevel', 5, 4, 6, 28)
    rect('shade', 5, 28, 27, 29)
    rect('shade', 26, 11, 27, 28)
    rect('shade', 18, 3, 19, 12)
    rect('shade', 19, 11, 26, 12)
    polygon('fold', (20, 3.5), (26.5, 10), (20, 10))
    polygon('bevel', (20, 3.5), (26.5, 10), (25, 10), (20, 5))

    if kind == 'generic':
        for x in (10, 15, 20):
            dot('K', x, 19, 1.35)
    elif kind == 'text':
        for y, end in ((13, 22), (16, 19), (19, 22), (22, 20), (25, 16)):
            rect('K', 8, y, end, y+1)
    elif kind == 'image':
        rect('K', 8, 13, 22, 25)
        rect('S', 9, 14, 21, 24)
        dot('Y', 17.5, 16.5, 1.8)
        polygon('L', (9, 22), (13, 17), (19, 24), (9, 24))
        polygon('G', (9, 24), (17, 18), (21, 21), (21, 24))
    elif kind == 'audio':
        ctx.move_to(14, 12)
        ctx.line_to(16, 12)
        ctx.curve_to(17, 15, 23, 15, 19, 21)
        ctx.curve_to(19.5, 18, 17.5, 17, 16, 17)
        ctx.line_to(16, 22)
        ctx.curve_to(16, 26, 9, 27, 9, 23)
        ctx.curve_to(9, 21, 12, 20, 14, 20)
        paint('V')
    elif kind == 'archive':
        rect('B', 13, 12, 17, 21)
        for y in range(12, 20, 2):
            x = 11 if y % 4 == 0 else 15
            rect('B', x, y, x+4, y+2)
            rect('Y', x+1, y, x+4, y+1)
        rect('B', 11, 20, 19, 26)
        rect('Y', 12, 20, 18, 25)
        rect('B', 13, 22, 17, 25)
        rect('paper', 14, 23, 16, 24)
    elif kind == 'link':
        for x, y, direction in ((8, 26, 1), (22, 12, -1)):
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(direction, direction)
            polygon('V', (0, 0), (0, -7), (2, -7), (2, -3.5), (6.25, -7.75),
                    (7.75, -6.25), (3.5, -2), (7, -2), (7, 0))
            ctx.restore()
    elif kind == 'video':
        rect('V', 8, 13, 22, 25)
        for x in (9, 19):
            for y in range(14, 25, 3):
                rect('W', x, y, x+2, y+1)
        polygon('W', (13, 15.5), (18, 19), (13, 22.5))
    elif kind == 'unknown':
        ctx.move_to(10, 16)
        ctx.curve_to(10, 10.7, 20, 10.7, 20, 16)
        ctx.curve_to(20, 19.5, 16.3, 19, 16.3, 21.8)
        ctx.line_to(13.7, 21.8)
        ctx.curve_to(13.7, 17.5, 17.4, 18, 17.4, 16)
        ctx.curve_to(17.4, 13.5, 12.6, 13.5, 12.6, 16)
        paint('V')
        dot('V', 15, 24.5, 1.4)
    return image
