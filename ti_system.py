# ti_system.py
#
# TI-84 Evo compatibility layer
# Designed for use alongside the custom ti_draw.py
#
# Requires:
#   pygame
#
# Optional:
#   ti_draw.TIDrawQuit

import pygame
import time
import json
import os

# --------------------------------------------------
# INITIALIZATION
# --------------------------------------------------

pygame.init()

LIST_FILE = "ti_lists.json"

# --------------------------------------------------
# SHELL EMULATION
# --------------------------------------------------

_shell_lines = [""] * 26

ESCAPE_KEY = pygame.K_ESCAPE

# --------------------------------------------------
# KEY MAP
# --------------------------------------------------
#
# These are desktop equivalents.
# They are NOT guaranteed to match
# actual calculator keycodes.
#

KEYMAP = {

    # --------------------
    # ARROWS
    # --------------------

    pygame.K_UP: 25,
    pygame.K_DOWN: 34,
    pygame.K_LEFT: 24,
    pygame.K_RIGHT: 26,

    pygame.K_w: 25,
    pygame.K_s: 34,
    pygame.K_a: 24,
    pygame.K_d: 26,

    # --------------------
    # SPECIAL
    # --------------------

    pygame.K_RETURN: 105,      # ENTER
    pygame.K_BACKSPACE: 45,    # CLEAR
    pygame.K_ESCAPE: 45,       # CLEAR

    pygame.K_DELETE: 23,       # DEL

    # Desktop mapping for 2nd
    pygame.K_TAB: 21,

    # --------------------
    # NUMBER KEYS
    # --------------------

    pygame.K_1: 92,
    pygame.K_2: 93,
    pygame.K_3: 94,

    pygame.K_4: 82,
    pygame.K_5: 83,
    pygame.K_6: 84,

    pygame.K_7: 72,
    pygame.K_8: 73,
    pygame.K_9: 74,
}


# --------------------------------------------------
# INTERNAL
# --------------------------------------------------

_escape_pressed = False
_pressed_key = 0
_key_consumed = True

pygame.key.set_repeat()

def _process_events():
    global _escape_pressed
    global _pressed_key
    global _key_consumed

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        elif event.type == pygame.KEYDOWN:

            code = KEYMAP.get(event.key)

            if code is not None:

                if code == 45:  # CLEAR
                    _escape_pressed = True

                # only register if no key currently held
                if _pressed_key == 0:
                    _pressed_key = code
                    _key_consumed = False

        elif event.type == pygame.KEYUP:

            code = KEYMAP.get(event.key)

            if code == _pressed_key:
                _pressed_key = 0
                _key_consumed = True


# --------------------------------------------------
# TIME
# --------------------------------------------------

def sleep(seconds):
    """
    TI-compatible sleep().
    """

    end = time.time() + float(seconds)

    while time.time() < end:
        _process_events()
        pygame.time.wait(10)


def wait(seconds):
    """
    Alias for sleep().
    """

    sleep(seconds)


# --------------------------------------------------
# ESCAPE
# --------------------------------------------------

def escape():
    """
    Returns True if ESC has been pressed.
    Similar to calculator CLEAR detection.
    """

    global _escape_pressed

    _process_events()

    if _escape_pressed:
        _escape_pressed = False
        return True

    return False


# --------------------------------------------------
# KEY INPUT
# --------------------------------------------------

def get_key(wait_for_key):

    global _key_consumed

    if wait_for_key:

        while True:

            _process_events()

            if _pressed_key != 0:
                code = _pressed_key

                while _pressed_key != 0:
                    _process_events()
                    pygame.time.wait(1)

                return code

            pygame.time.wait(1)

    else:

        _process_events()

        if _pressed_key and not _key_consumed:
            _key_consumed = True
            return _pressed_key

        return 0


def wait_key():
    """
    Block until key pressed.
    """

    while True:

        _process_events()

        event = pygame.event.wait()

        if event.type == pygame.KEYDOWN:

            return KEYMAP.get(
                event.key,
                event.key
            )


# --------------------------------------------------
# TEXT SHELL
# --------------------------------------------------

def disp_clr(row=None):
    """
    Clear shell text.

    disp_clr()
        clears everything

    disp_clr(row)
        clears one row
    """

    global _shell_lines

    if row is None:

        _shell_lines = [""] * 26

        print("\n" * 50)

        return

    row -= 1

    if 0 <= row < len(_shell_lines):
        _shell_lines[row] = ""


def disp_at(row, text):
    """
    Write text at row.

    TI rows start at 1.
    """

    text = str(text)

    row -= 1

    if not (0 <= row < len(_shell_lines)):
        return

    _shell_lines[row] = text

    print(f"[{row+1:02}] {text}")


def disp_wait():
    print("\nPress BACKSPACE (CLEAR) to continue.")

    while True:

        if escape():
            disp_clr()
            return

        pygame.time.wait(25)


# --------------------------------------------------
# LIST STORAGE
# --------------------------------------------------

def _load_lists():

    if not os.path.exists(LIST_FILE):
        return {}

    try:

        with open(
            LIST_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except Exception:
        return {}


def _save_lists(data):

    with open(
        LIST_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=2
        )


def store_list(name, values):
    """
    Save Python list.

    Example:
        store_list("L1",[1,2,3])
    """

    name = str(name)

    data = _load_lists()

    data[name] = list(values)

    _save_lists(data)


def recall_list(name):
    """
    Read stored list.
    """

    name = str(name)

    data = _load_lists()

    return data.get(name, []).copy()


# --------------------------------------------------
# REGRESSION EQUATION
# --------------------------------------------------

def recall_RegEQ():
    """
    Stub implementation.

    True TI implementation returnsgression equation.

    Desktop emulator cannot access
    calculator memory.
    """

    raise NotImplementedError(
        "recall_RegEQ() is not implemented "
        "for the desktop emulator."
    )


# --------------------------------------------------
# HELPER
# --------------------------------------------------

def running():
    """
    Utility function that isn't on TI.

    Returns:
        False if ESC pressed
        True otherwise

    Useful for desktop game loops.
    """

    return not escape()