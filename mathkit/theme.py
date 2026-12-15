"""Design-Tokens nach docs/DESIGN.md (Replicate-Look) und die Schriften aus dmatkit."""

from __future__ import annotations

from PySide6.QtGui import QFont, QFontDatabase

from .kits import KITS_DIR

C = {
    "canvas": "#f9f7f3",
    "bone": "#f3f0e8",
    "card": "#ffffff",
    "ink": "#202020",
    "body": "#3a3a3a",
    "charcoal": "#575757",
    "mute": "#646464",
    "hairline": "rgba(32,32,32,0.12)",
    "primary": "#ea2804",
    "primary_deep": "#c01f00",
}

DISPLAY, TEXT, MONO = "Bricolage Grotesque", "Geist", "JetBrains Mono"


def register_fonts() -> None:
    for path in sorted((KITS_DIR / "dmatkit" / "assets" / "fonts").glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(path))


def font(family: str, px: int, weight=QFont.Normal, spacing: float = 0.0) -> QFont:
    f = QFont(family)
    f.setPixelSize(px)
    f.setWeight(weight)
    if spacing:
        f.setLetterSpacing(QFont.AbsoluteSpacing, spacing)
    return f


STYLE = f"""
#home, #shell {{ background: {C['canvas']}; }}
#topbar {{ background: {C['bone']}; border-bottom: 1px solid {C['hairline']}; }}
#card {{ background: {C['card']}; border: 1px solid {C['hairline']}; border-radius: 10px; }}
#card:hover, #card:focus {{ border: 1px solid {C['ink']}; }}
#badge {{ background: {C['bone']}; color: {C['body']}; border-radius: 4px; padding: 3px 8px; }}
#back {{ background: {C['canvas']}; color: {C['ink']}; border: 1px solid {C['hairline']};
         border-radius: 16px; padding: 6px 14px; }}
#back:hover {{ border-color: {C['ink']}; }}
#back:focus {{ border-color: {C['primary']}; }}
"""
