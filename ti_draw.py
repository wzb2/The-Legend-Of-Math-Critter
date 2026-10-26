# ti_draw.py

import pygame
import math

# -------------------------
# CONFIG
# -------------------------

SCREEN_W = 320
SCREEN_H = 210

SCALE = 3

WINDOW_W = SCREEN_W * SCALE
WINDOW_H = SCREEN_H * SCALE

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


# -------------------------
# EXCEPTIONS
# -------------------------

class TIDrawQuit(Exception):
    pass

class tidrawException(Exception):
    pass


# -------------------------
# INIT
# -------------------------

pygame.init()

_window = pygame.display.set_mode((WINDOW_W, WINDOW_H))
pygame.display.set_caption("TI-84 Evo Draw")

_surface = pygame.Surface((SCREEN_W, SCREEN_H))

_current_color = BLACK
_pen_width = 1

_buffer_enabled = False
_buffer_surface = None

_font = pygame.font.SysFont(
    "Courier New",
    16,
    False,
    False
)

_surface.fill(WHITE)


# -------------------------
# INTERNAL
# -------------------------

def _process_events():
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            raise TIDrawQuit()

def _target():
    if _buffer_enabled:
        return _buffer_surface
    return _surface

def _clamp(v, lo, hi):
    return max(lo, min(hi, v))

def _present():

    scaled = pygame.transform.scale(
        _surface,
        (WINDOW_W, WINDOW_H)
    )

    _window.blit(scaled, (0, 0))
    pygame.display.flip()

def _update():
    _process_events()

def _clip_rect(x, y, w, h):

    x = int(x)
    y = int(y)
    w = int(w)
    h = int(h)

    if w <= 0 or h <= 0:
        return None

    return pygame.Rect(x, y, w, h)


# -------------------------
# COLOR
# -------------------------

def set_color(r, g, b):

    global _current_color

    _update()

    _current_color = (
        int(r),
        int(g),
        int(b)
    )


# -------------------------
# PEN
# -------------------------

def set_pen(width=1, style="solid"):

    global _pen_width

    _update()

    _pen_width = max(1, int(width))


# -------------------------
# SCREEN
# -------------------------

def clear():

    _update()

    _target().fill(WHITE)

    if not _buffer_enabled:
        _present()


def clear_rect(x, y, w, h):

    _update()

    rect = _clip_rect(x, y, w, h)

    if rect:
        pygame.draw.rect(
            _target(),
            WHITE,
            rect
        )

    if not _buffer_enabled:
        _present()


def get_screen_dim():

    _update()

    return [319, 209]


# -------------------------
# LINES
# -------------------------

def draw_line(x1, y1, x2, y2):

    _update()

    pygame.draw.line(
        _target(),
        _current_color,
        (int(x1), int(y1)),
        (int(x2), int(y2)),
        _pen_width
    )

    if not _buffer_enabled:
        _present()


# -------------------------
# RECTANGLES
# -------------------------

def draw_rect(x, y, w, h):

    _update()

    pygame.draw.rect(
        _target(),
        _current_color,
        pygame.Rect(
            int(x),
            int(y),
            int(w),
            int(h)
        ),
        _pen_width
    )

    if not _buffer_enabled:
        _present()


def fill_rect(x, y, w, h):

    _update()

    x = int(x)
    y = int(y)
    w = int(w)
    h = int(h)

    # TI behaviour:
    # width or height of exactly 1 is illegal

    if w == 1 or h == 1:
        raise tidrawException(
            "fill_rect width and height must not be 1"
        )

    # Nothing to draw

    if w <= 0 or h <= 0:
        return

    # TI fills INSIDE the box.
    #
    # Box:
    # (x,y) -> (x+w, y+h)
    #
    # Interior:
    # (x+1,y+1) -> (x+w-1,y+h-1)
    #
    # Thus:
    # width  = w-1
    # height = h-1

    inner_x = x + 1
    inner_y = y + 1

    inner_w = w - 1
    inner_h = h - 1

    if inner_w <= 0 or inner_h <= 0:
        return

    pygame.draw.rect(
        _target(),
        _current_color,
        pygame.Rect(
            inner_x,
            inner_y,
            inner_w,
            inner_h
        )
    )

    if not _buffer_enabled:
        _present()


# -------------------------
# CIRCLES
# -------------------------

def draw_circle(x, y, r):

    _update()

    pygame.draw.circle(
        _target(),
        _current_color,
        (int(x), int(y)),
        int(r),
        _pen_width
    )

    if not _buffer_enabled:
        _present()


def fill_circle(x, y, r):

    _update()

    pygame.draw.circle(
        _target(),
        _current_color,
        (int(x), int(y + 1)),
        int(r)
    )

    if not _buffer_enabled:
        _present()


# -------------------------
# POLYGONS
# -------------------------

def draw_poly(xs, ys):

    _update()

    pts = list(zip(xs, ys))

    if len(pts) >= 2:

        pygame.draw.polygon(
            _target(),
            _current_color,
            pts,
            _pen_width
        )

    if not _buffer_enabled:
        _present()


def fill_poly(xs, ys):

    _update()

    pts = list(zip(xs, ys))

    if len(pts) >= 3:

        pygame.draw.polygon(
            _target(),
            _current_color,
            pts
        )

    if not _buffer_enabled:
        _present()


# -------------------------
# TEXT
# -------------------------

def draw_text(x, y, text):

    _update()

    text = str(text)

    # TI-84:
    # x = left edge
    # text occupies y-17 through y-3

    surf = _font.render(
        text,
        True,
        _current_color
    )

    # force exactly 10 pixels per character

    target_width = len(text) * 10

    surf = pygame.transform.scale(
        surf,
        (
            target_width,
            15
        )
    )

    # TI anchor behavior

    draw_y = int(y) - 17

    _target().blit(
        surf,
        (
            int(x),
            draw_y
        )
    )

    if not _buffer_enabled:
        _present()


# -------------------------
# POINT MARKERS
# -------------------------

def plot_xy(x, y, shape=1):

    _update()

    x = int(x)
    y = int(y)

    # TODO:
    # Replace with exact TI marker patterns.

    if shape == 1:

        pygame.draw.circle(
            _target(),
            _current_color,
            (x, y),
            2
        )

    elif shape == 2:

        pygame.draw.line(
            _target(),
            _current_color,
            (x - 3, y),
            (x + 3, y)
        )

    elif shape == 3:

        pygame.draw.line(
            _target(),
            _current_color,
            (x, y - 3),
            (x, y + 3)
        )

    elif shape == 4:

        pygame.draw.line(
            _target(),
            _current_color,
            (x - 3, y),
            (x + 3, y)
        )

        pygame.draw.line(
            _target(),
            _current_color,
            (x, y - 3),
            (x, y + 3)
        )

    else:
        pygame.draw.circle(
            _target(),
            _current_color,
            (x, y),
            2
        )

    if not _buffer_enabled:
        _present()


# -------------------------
# BUFFERING
# -------------------------

# def use_buffer():
# 
#     global _buffer_enabled
#     global _buffer_surface
# 
#     _update()
# 
#     _buffer_enabled = True
# 
#     _buffer_surface = _surface.copy()
# 
# 
# def paint_buffer():
# 
#     global _buffer_enabled
# 
#     _update()
# 
#     if _buffer_surface is not None:
# 
#         _surface.blit(
#             _buffer_surface,
#             (0, 0)
#         )
# 
#     _buffer_enabled = False
# 
#     _present()


# -------------------------
# WINDOW
# -------------------------

def set_window(*args, **kwargs):

    raise NotImplementedError(
        "set_window() is not implemented in this emulator"
    )


# -------------------------
# SHOW_DRAW
# -------------------------

def show_draw():

    _present()

    while True:

        _process_events()

        keys = pygame.key.get_pressed()

        if keys[pygame.K_BACKSPACE]:
            return

        pygame.time.wait(10)