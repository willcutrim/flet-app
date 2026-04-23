import flet as ft


LIGHT_THEME = {
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "background": "#E2E8F0",
    "surface": "#D8E1EA",
    "card": "#F1F5F9",
    "sidebar": "#D9E3EE",
    "border": "#94A3B8",
    "text_primary": "#0F172A",
    "text_secondary": "#334155",
    "text_muted": "#64748B",
    "success": "#16A34A",
    "warning": "#D97706",
    "error": "#DC2626",
    "on_primary": "#F8FAFC",
    "on_error": "#F8FAFC",
}

DARK_THEME = {
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "background": "#0F172A",
    "surface": "#111827",
    "card": "#1F2937",
    "sidebar": "#020617",
    "border": "#334155",
    "text_primary": "#F8FAFC",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    "success": "#22C55E",
    "warning": "#F59E0B",
    "error": "#EF4444",
    "on_primary": "#F8FAFC",
    "on_error": "#F8FAFC",
}

_active_theme_mode = "dark"
ACTIVE_THEME = DARK_THEME


def _sync_theme_constants():
    global PRIMARY_COLOR, PRIMARY_HOVER_COLOR
    global BACKGROUND_COLOR, SURFACE_COLOR, CARD_COLOR, SIDEBAR_COLOR, BORDER_COLOR
    global TEXT_PRIMARY_COLOR, TEXT_SECONDARY_COLOR, TEXT_MUTED_COLOR
    global SUCCESS_COLOR, WARNING_COLOR, ERROR_COLOR, ON_PRIMARY_COLOR, ON_ERROR_COLOR

    PRIMARY_COLOR = ACTIVE_THEME["primary"]
    PRIMARY_HOVER_COLOR = ACTIVE_THEME["primary_hover"]

    BACKGROUND_COLOR = ACTIVE_THEME["background"]
    SURFACE_COLOR = ACTIVE_THEME["surface"]
    CARD_COLOR = ACTIVE_THEME["card"]
    SIDEBAR_COLOR = ACTIVE_THEME["sidebar"]
    BORDER_COLOR = ACTIVE_THEME["border"]

    TEXT_PRIMARY_COLOR = ACTIVE_THEME["text_primary"]
    TEXT_SECONDARY_COLOR = ACTIVE_THEME["text_secondary"]
    TEXT_MUTED_COLOR = ACTIVE_THEME["text_muted"]

    SUCCESS_COLOR = ACTIVE_THEME["success"]
    WARNING_COLOR = ACTIVE_THEME["warning"]
    ERROR_COLOR = ACTIVE_THEME["error"]

    ON_PRIMARY_COLOR = ACTIVE_THEME["on_primary"]
    ON_ERROR_COLOR = ACTIVE_THEME["on_error"]


def set_theme_mode(mode: str):
    global ACTIVE_THEME, _active_theme_mode

    _active_theme_mode = "dark" if mode == "dark" else "light"
    ACTIVE_THEME = DARK_THEME if _active_theme_mode == "dark" else LIGHT_THEME
    _sync_theme_constants()


def get_theme_mode() -> str:
    return _active_theme_mode


def is_dark_theme() -> bool:
    return _active_theme_mode == "dark"


def theme_color(name: str) -> str:
    return ACTIVE_THEME[name]


def apply_page_theme(page: ft.Page):
    page.theme_mode = ft.ThemeMode.DARK if is_dark_theme() else ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=theme_color("primary"))
    page.dark_theme = ft.Theme(color_scheme_seed=theme_color("primary"))
    page.bgcolor = theme_color("background")


def toggle_page_theme(page: ft.Page) -> str:
    set_theme_mode("light" if is_dark_theme() else "dark")
    apply_page_theme(page)
    return get_theme_mode()

_sync_theme_constants()

SPACING_XS = 4
SPACING_SM = 8
SPACING_MD = 16
SPACING_LG = 24
SPACING_XL = 32

BORDER_RADIUS_SM = 6
BORDER_RADIUS_MD = 8
BORDER_RADIUS_LG = 12

SIDEBAR_WIDTH = 260
HEADER_HEIGHT = 72
DEFAULT_VIEWPORT_WIDTH = 1280
MOBILE_BREAKPOINT = 640
COMPACT_BREAKPOINT = 900
SIDEBAR_COLLAPSE_BREAKPOINT = 1120


def viewport_width(page: ft.Page | None) -> int:
    if page is None:
        return DEFAULT_VIEWPORT_WIDTH

    window = getattr(page, "window", None)
    window_width = getattr(window, "width", None)
    if window_width:
        return int(window_width)

    page_width = getattr(page, "width", None)
    if page_width:
        return int(page_width)

    return DEFAULT_VIEWPORT_WIDTH


def is_mobile_layout(page: ft.Page | None) -> bool:
    return viewport_width(page) < MOBILE_BREAKPOINT


def is_compact_layout(page: ft.Page | None) -> bool:
    return viewport_width(page) < COMPACT_BREAKPOINT


def is_sidebar_collapsed(page: ft.Page | None) -> bool:
    return viewport_width(page) < SIDEBAR_COLLAPSE_BREAKPOINT


def page_horizontal_padding(page: ft.Page | None) -> int:
    return SPACING_MD if is_mobile_layout(page) else SPACING_LG
