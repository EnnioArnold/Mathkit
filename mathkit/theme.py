"""Design-Tokens nach docs/DESIGN.md (Replicate-Look) und die Schriften aus dmatkit."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QFont, QFontDatabase

from .kits import KITS_DIR

LIGHT = {
    "canvas": "#f9f7f3",
    "bone": "#f3f0e8",
    "card": "#ffffff",
    "card_hot": "#fffdfa",
    "ink": "#202020",
    "body": "#3a3a3a",
    "charcoal": "#575757",
    "mute": "#646464",
    "hairline": "rgba(32,32,32,0.12)",
    "primary": "#ea2804",
    "primary_deep": "#c01f00",
    "on_primary": "#ffffff",
    "dark": False,
}
# Dunkel wie die Kits (APP_DARK): Fläche schwarz, Karten #202020, Text fast weiss.
DARK = {
    "canvas": "#000000",
    "bone": "#161616",
    "card": "#202020",
    "card_hot": "#262626",
    "ink": "#fcfcfc",
    "body": "#d6d6d6",
    "charcoal": "#bbbbbb",
    "mute": "#a3a3a3",
    "hairline": "rgba(255,255,255,0.16)",
    "primary": "#ea2804",
    "primary_deep": "#ff6a3d",
    "on_primary": "#ffffff",
    "dark": True,
}
C = dict(LIGHT)       # aktive Palette; set_dark tauscht den Inhalt, nicht das Objekt


def set_dark(dark: bool) -> None:
    C.clear()
    C.update(DARK if dark else LIGHT)


DISPLAY, TEXT, MONO = "Bricolage Grotesque", "Geist", "JetBrains Mono"
# Bricolage im 12pt-Schnitt: für kleine Grössen gezeichnet (Seitenleiste, Suche). Ersetzt dort
# basier-square aus dem Replicate-Design; Geist/Inter nennt es nur als Notlösung.
SMALL = "Bricolage Grotesque 12pt"
ASSETS = Path(__file__).with_name("assets")


def register_fonts() -> None:
    for folder in (KITS_DIR / "dmatkit" / "assets" / "fonts", ASSETS / "fonts"):
        for path in sorted(folder.glob("*.ttf")):
            QFontDatabase.addApplicationFont(str(path))


def font(family: str, px: int, weight=QFont.Normal, spacing: float = 0.0) -> QFont:
    f = QFont(family)
    f.setPixelSize(px)
    f.setWeight(weight)
    if spacing:
        f.setLetterSpacing(QFont.AbsoluteSpacing, spacing)
    return f


def style() -> str:
    """Stylesheet für Shell, Kopfleiste und die gemeinsamen Bedienelemente (aktuelle Palette)."""
    return f"""
#home, #shell {{ background: {C['canvas']}; }}
#topbar {{ background: {C['bone']}; border-bottom: 1px solid {C['hairline']}; }}
#back, #ghost {{ background: {C['canvas']}; color: {C['ink']}; border: 1px solid {C['hairline']};
         border-radius: 16px; padding: 6px 14px; }}
#back:hover, #ghost:hover {{ border-color: {C['ink']}; }}
#back:focus, #ghost:focus {{ border-color: {C['primary']}; }}
#segment {{ background: {C['bone']}; border: 1px solid {C['hairline']}; border-radius: 16px; }}
#segment QPushButton {{ background: transparent; color: {C['mute']}; border: 2px solid transparent;
                        border-radius: 13px; padding: 2px 12px; }}
#segment QPushButton:hover {{ color: {C['ink']}; }}
#segment QPushButton:checked {{ background: {C['primary']}; color: {C['on_primary']}; }}
#segment QPushButton:focus {{ border: 2px solid {C['ink']}; }}
"""
