"""Original Platinum file actions drawn on a 16-pixel grid."""

import cairo


ALIASES = {
    "action-new": "document-new document-new-from-template gtk-new",
    "action-open": "document-open gtk-open",
    "action-print": "document-print gtk-print",
    "action-save": "document-save document-save-all gtk-save",
    "action-save-as": "document-save-as gtk-save-as",
    "action-copy": "edit-copy edit-duplicate gtk-copy",
    "action-cut": "edit-cut gtk-cut",
    "action-delete": "edit-clear-all edit-delete edit-remove gtk-delete",
    "action-find": "edit-find gtk-find system-search system-search-results",
    "action-paste": "edit-paste gtk-paste",
    "action-redo": "edit-redo go-next-view gtk-redo",
    "action-undo": "edit-undo go-previous-view gtk-undo",
    "action-folder-new": "folder-new",
}

INK = "#232433"
METAL = "#7b8091"
MIST = "#c1c5d2"
LIGHT = "#fbfaf4"
LAVENDER = "#a5a9dc"
SHADOW = "#656b9d"
GLEAM = "#e1e4fd"
GOLD = "#e9c56e"
BRICK = "#ae514c"


class Tile:
    def __init__(self, size, hidpi):
        self.image = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
        self.context = cairo.Context(self.image)
        self.hidpi = hidpi
        if not hidpi:
            self.context.set_antialias(cairo.ANTIALIAS_NONE)
        self.context.scale(size / 16, size / 16)

    def fill(self, color):
        components = bytes.fromhex(color.removeprefix("#"))
        self.context.set_source_rgb(*(value / 255 for value in components))
        self.context.fill()

    def box(self, x, y, width, height, color):
        self.context.rectangle(x, y, width, height)
        self.fill(color)

    def disk(self, x, y, radius, color):
        self.context.arc(x, y, radius, 0, 6.284)
        self.fill(color)

    def polygon(self, color, *points):
        self.context.move_to(*points[0])
        for point in points[1:]:
            self.context.line_to(*point)
        self.context.close_path()
        self.fill(color)

    def paper(self, x, y, width=9, height=10):
        self.polygon(INK, (x, y), (x+width-3, y), (x+width, y+3),
                     (x+width, y+height), (x, y+height))
        self.polygon(LIGHT, (x+1, y+1), (x+width-3, y+1), (x+width-1, y+3),
                     (x+width-1, y+height-1), (x+1, y+height-1))
        if self.hidpi:
            self.polygon(METAL, (x+width-4,y+.75), (x+width-4,y+4), (x+width-.7,y+4))
            self.polygon(GLEAM, (x+width-3.5,y+1.25), (x+width-3.5,y+3.5), (x+width-1.25,y+3.5))
            self.box(x+1,y+height-1.5,width-2,.5,MIST)
        else:
            self.box(x+width-4, y+2, 3, 2, MIST)

    def plus(self, x, y):
        self.box(x+1, y, 3, 5, INK)
        self.box(x, y+1, 5, 3, INK)
        self.box(x+2, y+1, 1, 3, GOLD)
        self.box(x+1, y+2, 3, 1, GOLD)


def document_new(tile):
    tile.paper(3, 2, 10, 12)
    tile.plus(10, 10)


def folder_new(tile):
    tile.polygon(INK, (1, 4), (2, 3), (7, 3), (9, 5), (14, 5),
                 (15, 6), (15, 13), (14, 14), (1, 14))
    tile.polygon(SHADOW, (2, 4), (7, 4), (9, 6), (14, 6), (14, 13), (2, 13))
    tile.box(2, 7, 11, 5, LAVENDER)
    tile.box(2, 6, 11, 1, GLEAM)
    tile.plus(10, 10)


def folder_open(tile):
    tile.polygon(INK, (1, 4), (2, 3), (7, 3), (9, 5), (13, 5), (13, 7),
                 (15, 7), (15, 9), (12, 14), (2, 14), (1, 13))
    tile.polygon(SHADOW, (2, 4), (7, 4), (9, 6), (12, 6), (12, 12), (2, 12))
    tile.polygon(LAVENDER, (4, 8), (14, 8), (14, 9), (11, 13), (2, 13))
    tile.box(4, 8, 9, 1, GLEAM)


def copy(tile):
    tile.paper(2, 2, 9, 10)
    tile.paper(5, 5, 9, 10)
    tile.box(7, 10, 5, 1, METAL)
    tile.box(7, 12, 4, 1, METAL)


def paste(tile):
    tile.box(3, 3, 10, 12, INK)
    tile.box(4, 4, 8, 10, SHADOW)
    tile.box(5, 5, 6, 8, LIGHT)
    tile.box(6, 1, 4, 2, INK)
    tile.box(5, 3, 6, 3, INK)
    tile.box(6, 3, 4, 2, MIST)
    tile.box(6, 8, 4, 1, METAL)
    tile.box(6, 10, 3, 1, METAL)
    if tile.hidpi:
        tile.disk(8, 2.25, .6, MIST)
        tile.box(6, 3, 4, .5, LIGHT)
        tile.box(5, 6, 6, .5, MIST)


def cut(tile):
    if tile.hidpi:
        for _ in range(2):
            tile.polygon(INK, (1.6,1), (4,1.8), (12,10.25), (10.3,11.7), (2,4))
            tile.polygon(MIST, (2.55,2.25), (3.65,2.65), (10,9.6), (3,3.65))
            tile.disk(11.35,11.9,3.15,INK)
            tile.disk(11.35,11.9,2.35,BRICK)
            tile.disk(11.35,11.9,1.55,INK)
            tile.disk(11.35,11.9,1.05,LIGHT)
            tile.context.translate(16,0)
            tile.context.scale(-1,1)
        tile.disk(8,7.55,1.3,INK)
        tile.disk(8,7.55,.6,GOLD)
        return
    tile.polygon(INK, (3, 2), (5, 2), (12, 8), (13, 10),
                 (10, 13), (7, 10), (7, 8), (3, 4))
    tile.polygon(INK, (13, 2), (13, 4), (8, 9), (9, 11),
                 (5, 15), (1, 12), (4, 8), (6, 8), (11, 2))
    tile.polygon(MIST, (4, 3), (5, 3), (11, 8), (10, 9), (8, 8))
    tile.polygon(LIGHT, (12, 3), (12, 4), (7, 9), (6, 8), (11, 3))
    for x, y in ((4, 10), (10, 9)):
        tile.box(x, y, 4, 4, INK)
        tile.box(x+1, y+1, 2, 2, BRICK)
    tile.box(7, 7, 1, 1, INK)


def delete(tile):
    tile.paper(2, 2, 10, 12)
    tile.polygon(INK, (7, 8), (9, 8), (11, 10), (13, 8), (15, 8),
                 (15, 10), (13, 12), (15, 14), (15, 15), (13, 15),
                 (11, 14), (9, 15), (7, 15), (7, 13), (9, 12), (7, 10))
    if tile.hidpi:
        for _ in range(2):
            tile.polygon(BRICK, (8.2,9.3), (9.3,8.5), (14.4,13.5), (13.4,14.5))
            tile.context.translate(22.6,0)
            tile.context.scale(-1,1)
        return
    for i in range(5):
        tile.box(9+i, 10+i, 1, 1, BRICK)
        tile.box(13-i, 10+i, 1, 1, BRICK)


def find(tile):
    if tile.hidpi:
        tile.polygon(INK, (8.6,11.1), (11.2,8.5), (15.5,12.8), (13,15.4))
        tile.polygon(METAL, (10.4,11), (11.3,10.1), (14,12.85), (13.1,13.75))
        tile.disk(6.7,6.6,5.8,INK)
        tile.disk(6.7,6.6,4.7,SHADOW)
        tile.disk(6.4,6.25,4.25,LAVENDER)
        tile.disk(5.2,5,1.75,GLEAM)
        tile.disk(4.65,4.5,.85,LIGHT)
        return
    tile.polygon(INK, (4, 2), (10, 2), (12, 4), (12, 9), (15, 12),
                 (15, 14), (13, 15), (9, 11), (4, 11), (2, 9), (2, 4))
    tile.polygon(LAVENDER, (4, 3), (10, 3), (11, 4), (11, 9),
                 (9, 10), (4, 10), (3, 9), (3, 4))
    tile.box(5, 5, 4, 3, GLEAM)
    tile.box(5, 5, 2, 1, LIGHT)
    tile.polygon(METAL, (11, 11), (14, 13), (13, 14), (10, 12))


def save(tile):
    tile.polygon(INK, (2, 2), (12, 2), (14, 4), (14, 14), (2, 14))
    tile.polygon(LAVENDER, (3, 3), (12, 3), (13, 4), (13, 13), (3, 13))
    tile.box(5, 3, 6, 4, SHADOW)
    tile.box(8, 3, 2, 3, MIST)
    tile.box(4, 8, 8, 5, INK)
    tile.box(5, 9, 6, 4, LIGHT)
    if tile.hidpi:
        tile.box(5, 3, 6, .5, GLEAM)
        tile.box(3, 4, .5, 8, GLEAM)
        tile.box(6, 10, 4, .5, METAL)
        tile.box(6, 11.5, 3, .5, METAL)


def save_as(tile):
    save(tile)
    tile.polygon(INK, (8, 14), (9, 11), (13, 7), (15, 7), (15, 10), (11, 14))
    tile.polygon(GOLD, (10, 11), (13, 8), (14, 9), (11, 12))


def print_document(tile):
    tile.paper(5, 1, 7, 9)
    tile.polygon(INK, (2, 6), (14, 6), (15, 8), (15, 12), (1, 12), (1, 8))
    tile.box(2, 8, 12, 3, MIST)
    tile.box(2, 8, 12, 1, LIGHT)
    tile.box(11, 9, 2, 1, SHADOW)
    tile.box(4, 10, 7, 5, INK)
    tile.box(5, 11, 5, 3, LIGHT)
    tile.box(6, 12, 3, 1, METAL)


def curved_arrow(tile):
    if tile.hidpi:
        for color, inset in ((INK,0), (LAVENDER,1)):
            tile.context.move_to(1+1.5*inset,7)
            tile.context.line_to(7-inset,1.5+2.2*inset)
            tile.context.line_to(7-inset,5+inset)
            tile.context.curve_to(13.2,5+inset,15-inset,7.4,15-inset,13-inset)
            tile.context.line_to(11+inset,13-inset)
            tile.context.curve_to(11+inset,10,10,9-inset,7-inset,9-inset)
            tile.context.line_to(7-inset,12.5-2.2*inset)
            tile.fill(color)
        return
    tile.polygon(INK, (1, 7), (6, 2), (7, 2), (7, 5), (11, 5), (14, 7),
                 (15, 10), (15, 13), (11, 13), (11, 10), (9, 9), (7, 9),
                 (7, 12), (6, 12))
    tile.polygon(SHADOW, (2, 7), (6, 3), (6, 6), (11, 6), (13, 7),
                 (14, 10), (14, 12), (12, 12), (12, 10), (10, 8), (6, 8), (6, 11))
    tile.box(5, 6, 6, 1, LAVENDER)


DRAWINGS = {
    "action-new": document_new,
    "action-open": folder_open,
    "action-print": print_document,
    "action-save": save,
    "action-save-as": save_as,
    "action-copy": copy,
    "action-cut": cut,
    "action-delete": delete,
    "action-find": find,
    "action-paste": paste,
    "action-undo": curved_arrow,
    "action-folder-new": folder_new,
}


def draw(drawing, size, *, hidpi=False):
    tile = Tile(size, hidpi)
    if drawing == "action-redo":
        # Reflect the raster so diagonal edge tie-breaking stays symmetric.
        original = draw("action-undo", size, hidpi=hidpi)
        tile.context.identity_matrix()
        tile.context.translate(size, 0)
        tile.context.scale(-1, 1)
        tile.context.set_source_surface(original, 0, 0)
        tile.context.get_source().set_filter(cairo.FILTER_NEAREST)
        tile.context.paint()
    else:
        DRAWINGS[drawing](tile)
    return tile.image
