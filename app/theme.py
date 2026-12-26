"""Modern dark design system shared by every control-panel surface.

Defines the palette once and applies it to every ttk widget family, so the
main panel, arrow settings and recognition review always look cohesive.
"""
from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk

# -- palette ------------------------------------------------------------------
BG = "#0d1117"              # window background
SURFACE = "#161b22"         # buttons and raised controls
SURFACE_ACTIVE = "#222a35"  # hovered or pressed controls
FIELD = "#090c10"           # text inputs, log and board backdrop
BORDER = "#2d3642"
TEXT = "#e6edf3"
MUTED = "#8b98a9"
ACCENT = "#81b64c"          # chess green for primary actions and suggestions
ACCENT_HOVER = "#93cc5b"
ACCENT_PRESSED = "#6da03f"
ON_ACCENT = "#0d1117"

LIGHT_SQ, DARK_SQ = "#ebecd0", "#779952"  # mini-board squares

SELECTED_OUTLINE = "#4f8cff"   # reviewed square the user picked
UNCERTAIN_OUTLINE = "#f0a63a"  # square the recognizer could not classify

INFO, WARNING = "#9da9b8", "#e3b341"
ERROR, SUCCESS = "#f47067", "#7cc56d"
LOG_COLORS = {"info": INFO, "warning": WARNING, "error": ERROR, "success": SUCCESS}

UI_FONT = "Segoe UI"
MONO_FONT = "Consolas"


def apply_theme(root: tk.Misc) -> None:
    """Style every ttk widget family dark and give the window matching chrome."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")  # fully recolourable base theme
    except tk.TclError:
        pass

    root.option_add("*TCombobox*Listbox.background", FIELD)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", SURFACE_ACTIVE)
    root.option_add("*TCombobox*Listbox.selectForeground", TEXT)
    root.option_add("*TCombobox*Listbox.font", (UI_FONT, 10))
    root.option_add("*TCombobox*Listbox.relief", "flat")
    root.option_add("*TCombobox*Listbox.borderWidth", 0)

    style.configure(".",
                    background=BG, foreground=TEXT, fieldbackground=FIELD,
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                    troughcolor=FIELD, arrowcolor=MUTED, focuscolor=BG,
                    insertcolor=TEXT, selectbackground=SURFACE_ACTIVE,
                    selectforeground=TEXT, font=(UI_FONT, 10))

    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=TEXT)
    style.configure("Title.TLabel", font=(UI_FONT, 15, "bold"))
    style.configure("Subtitle.TLabel", foreground=MUTED, font=(UI_FONT, 9))
    style.configure("Meta.TLabel", foreground=MUTED, font=(UI_FONT, 9))
    style.configure("TSeparator", background=BORDER)

    style.configure("TButton", background=SURFACE, foreground=TEXT,
                    padding=(12, 5), relief="flat",
                    bordercolor=BORDER, lightcolor=SURFACE, darkcolor=SURFACE)
    style.map("TButton",
              background=[("disabled", BG), ("pressed", SURFACE_ACTIVE),
                          ("active", SURFACE_ACTIVE)],
              foreground=[("disabled", MUTED)],
              lightcolor=[("pressed", SURFACE_ACTIVE), ("active", SURFACE_ACTIVE)],
              darkcolor=[("pressed", SURFACE_ACTIVE), ("active", SURFACE_ACTIVE)])

    style.configure("Accent.TButton", background=ACCENT, foreground=ON_ACCENT,
                    font=(UI_FONT, 10, "bold"), bordercolor=ACCENT,
                    lightcolor=ACCENT, darkcolor=ACCENT, padding=(12, 5))
    style.map("Accent.TButton",
              background=[("disabled", ACCENT_PRESSED), ("pressed", ACCENT_PRESSED),
                          ("active", ACCENT_HOVER)],
              foreground=[("disabled", ON_ACCENT)],
              lightcolor=[("pressed", ACCENT_PRESSED), ("active", ACCENT_HOVER)],
              darkcolor=[("pressed", ACCENT_PRESSED), ("active", ACCENT_HOVER)])

    style.configure("TCheckbutton", background=BG, foreground=TEXT, padding=2)
    style.map("TCheckbutton",
              background=[("active", BG)],
              indicatorbackground=[("selected", ACCENT), ("pressed", ACCENT),
                                   ("!selected", FIELD)],
              indicatorforeground=[("selected", ON_ACCENT), ("!selected", MUTED)],
              upperbordercolor=[("!selected", BORDER), ("selected", ACCENT_PRESSED)],
              lowerbordercolor=[("!selected", BORDER), ("selected", ACCENT_PRESSED)])

    style.configure("TCombobox", fieldbackground=FIELD, background=FIELD,
                    foreground=TEXT, padding=4, bordercolor=BORDER,
                    lightcolor=BORDER, darkcolor=BORDER)
    style.map("TCombobox",
              fieldbackground=[("readonly", FIELD), ("disabled", BG)],
              background=[("disabled", BG)],
              foreground=[("disabled", MUTED)],
              bordercolor=[("focus", ACCENT), ("disabled", BORDER)])

    style.configure("TEntry", fieldbackground=FIELD, foreground=TEXT,
                    padding=(8, 4), bordercolor=BORDER, lightcolor=BORDER,
                    darkcolor=BORDER)
    style.map("TEntry",
              fieldbackground=[("readonly", FIELD), ("disabled", BG)],
              foreground=[("readonly", TEXT), ("disabled", MUTED)],
              bordercolor=[("focus", ACCENT), ("disabled", BORDER)])

    style.configure("TScale", background=ACCENT, troughcolor=FIELD,
                    bordercolor=BG, lightcolor=ACCENT, darkcolor=ACCENT)
    style.map("TScale", background=[("active", ACCENT_HOVER), ("disabled", BORDER)])

    style.configure("TScrollbar", background=SURFACE, troughcolor=BG,
                    bordercolor=BG, arrowcolor=MUTED, relief="flat")
    style.map("TScrollbar",
              background=[("active", SURFACE_ACTIVE), ("pressed", SURFACE_ACTIVE)],
              arrowcolor=[("active", TEXT)])

    style.configure("TLabelframe", background=BG, bordercolor=BORDER,
                    borderwidth=1, relief="solid")
    style.configure("TLabelframe.Label", background=BG, foreground=MUTED,
                    font=(UI_FONT, 9, "bold"))

    root.configure(background=BG)
    # The real window frame only exists once the toplevel is mapped; clearing
    # WS_CAPTION earlier is silently lost when Tk creates the frame at map
    # time. Re-clearing on every map also survives hide/show cycles.
    if root.winfo_ismapped():
        _frameless_window(root)
    else:
        root.bind("<Map>", lambda _event: _frameless_window(root), add="+")


def start_window_drag(window: tk.Misc) -> bool:
    """Hand dragging to the OS modal move loop for smooth native movement.

    Returns False where that is unavailable, so the caller can fall back to
    its own Tk-side dragging.
    """
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        user32 = ctypes.windll.user32
        hwnd = user32.GetParent(window.winfo_id())
        if not hwnd:
            return False
        # Tk's child window holds the mouse capture; the native move loop
        # only tracks the cursor correctly once it is released.
        user32.ReleaseCapture()
        user32.SendMessageW(hwnd, 0x0112, 0xF012, 0)  # WM_SYSCOMMAND, SC_MOVE|HTCAPTION
        return True
    except Exception:
        return False


def _frameless_window(window: tk.Misc) -> None:
    """Remove the native title bar; the panel draws its own header.

    Only WS_CAPTION is cleared — the resize frame, taskbar button, minimize
    and Win+arrow snapping keep working, unlike overrideredirect windows.
    """
    if sys.platform != "win32":
        return
    try:
        import ctypes
        user = ctypes.windll.user32
        hwnd = user.GetParent(window.winfo_id())
        if not hwnd:
            return
        GWL_STYLE = -16
        WS_CAPTION = 0x00C00000
        style = user.GetWindowLongW(hwnd, GWL_STYLE)
        user.SetWindowLongW(hwnd, GWL_STYLE, style & ~WS_CAPTION)
        # FRAMECHANGED | NOSIZE | NOMOVE | NOZORDER | NOACTIVATE
        user.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x0020 | 0x0001 | 0x0002
                          | 0x0004 | 0x0010)
        preference = ctypes.c_int(2)  # DWMWCP_ROUND — rounded like modern apps
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 33, ctypes.byref(preference), ctypes.sizeof(preference))
    except Exception:
        pass  # The panel stays fully usable with a native title bar.
