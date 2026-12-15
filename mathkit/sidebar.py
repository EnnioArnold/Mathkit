"""Einheitliche Seitenleiste für die eingebetteten Kits.

Sie liest das NAV des Kits ([(Gruppe, [(Eintrag, Ziel)])]) und ruft window.navigate(Eintrag).
Gruppen tragen ein Thema und die Semesterwochen; sie klappen auf und zu, offen ist nur die
Gruppe der aktuellen Seite (und was man selbst aufklappt). Gruppen mit einem einzigen Eintrag
sind direkt ein Eintrag. Welche Seite aktiv ist, meldet das Kit über seine (versteckten)
nav_buttons — so bleibt die Leiste richtig, auch wenn das Kit selbst navigiert.
"""

from __future__ import annotations

import re
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                               QVBoxLayout, QWidget)

from .theme import TEXT, MONO, font

WIDTH = 256
_WEEK = re.compile(r"^SW\s")


def split_group(group: str) -> tuple[str, str]:
    """»SW 1–3 · Gauss & LR« / »Logik · SW 2–4« → (Thema, Wochen)."""
    parts = [p.strip() for p in group.split("·")]
    weeks = [p for p in parts if _WEEK.match(p)]
    topic = " · ".join(p for p in parts if not _WEEK.match(p))
    return topic or (weeks[0] if weeks else group), (weeks[0] if weeks else "")


class _Entry(QPushButton):
    def __init__(self, text: str, weeks: str = "", indent: bool = True):
        super().__init__()
        self.setObjectName("navitem")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(34)
        self.setAccessibleName(text)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(30 if indent else 12, 0, 10, 0)
        self.text_ = QLabel(text)
        self.text_.setFont(font(TEXT, 14))
        self.text_.setWordWrap(True)
        self.text_.setAttribute(Qt.WA_TransparentForMouseEvents)
        lay.addWidget(self.text_, 1)
        self.weeks = None
        if weeks:
            self.weeks = QLabel(weeks.replace("SW ", "").replace(", ", "·"))
            self.weeks.setObjectName("weeks")
            self.weeks.setFont(font(MONO, 11))
            self.weeks.setAttribute(Qt.WA_TransparentForMouseEvents)
            lay.addWidget(self.weeks)


class _Group(QWidget):
    def __init__(self, sidebar: "Sidebar", topic: str, weeks: str, entries):
        super().__init__()
        self.sidebar = sidebar
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(1)
        self.head = QPushButton()
        self.head.setObjectName("navgroup")
        self.head.setCursor(Qt.PointingHandCursor)
        self.head.setMinimumHeight(36)
        self.head.setAccessibleName(f"{topic}, Semesterwochen {weeks}" if weeks else topic)
        h = QHBoxLayout(self.head)
        h.setContentsMargins(12, 0, 10, 0)
        h.setSpacing(8)
        self.chev = QLabel("›")
        self.chev.setObjectName("chev")
        self.chev.setFixedWidth(10)
        self.chev.setFont(font(TEXT, 16, QFont.DemiBold))
        title = QLabel(topic)
        title.setObjectName("grouptitle")
        title.setFont(font(TEXT, 14, QFont.DemiBold))
        title.setWordWrap(True)                 # lange Themen umbrechen statt abschneiden
        for w in (self.chev, title):
            w.setAttribute(Qt.WA_TransparentForMouseEvents)
        h.addWidget(self.chev)
        h.addWidget(title, 1)
        if weeks:
            wk = QLabel(weeks.replace("SW ", "").replace(", ", "·"))
            wk.setObjectName("weeks")
            wk.setFont(font(MONO, 11))
            wk.setAttribute(Qt.WA_TransparentForMouseEvents)
            h.addSpacing(2)
            h.addWidget(wk)
        self.head.clicked.connect(lambda: self.set_open(not self.open_))
        lay.addWidget(self.head)
        self.body = QWidget()
        b = QVBoxLayout(self.body)
        b.setContentsMargins(0, 0, 0, 4)
        b.setSpacing(1)
        self.names = []
        for name, _target in entries:
            e = sidebar._entry(name)
            b.addWidget(e)
            self.names.append(name)
        lay.addWidget(self.body)
        self.open_ = True
        self.set_open(False)

    def set_open(self, on: bool):
        self.open_ = on
        self.body.setVisible(on)
        self.chev.setText("⌄" if on else "›")
        self.head.setProperty("open", on)
        self.head.style().unpolish(self.head)
        self.head.style().polish(self.head)


class Sidebar(QFrame):
    def __init__(self, window, help_slot=None):
        super().__init__()
        self.setObjectName("mksidebar")
        self.setFixedWidth(WIDTH)
        self.window_ = window
        self.mod = sys.modules[type(window).__module__]
        self.entries: dict[str, _Entry] = {}
        self.current = ""
        self.groups: list[_Group] = []

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 14, 8, 12)
        outer.setSpacing(0)
        scroll = QScrollArea()
        scroll.setObjectName("navscroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        host = QWidget()
        host.setObjectName("navhost")
        scroll.setWidget(host)
        lay = QVBoxLayout(host)
        lay.setContentsMargins(0, 0, 4, 0)
        lay.setSpacing(2)
        for group, items in self.mod.NAV:
            topic, weeks = split_group(group) if group else ("", "")
            if not group or len(items) == 1:      # Start, »Üben« oder ein Thema mit einer Seite
                name = items[0][0]
                lay.addWidget(self._entry(name, weeks, indent=False))
                if not group:
                    lay.addSpacing(6)
                continue
            g = _Group(self, topic, weeks, items)
            self.groups.append(g)
            lay.addWidget(g)
        lay.addStretch(1)
        outer.addWidget(scroll, 1)
        if help_slot is not None:
            outer.addSpacing(8)
            hb = QPushButton("Hilfe && Tastenkürzel")
            hb.setObjectName("navfoot")
            hb.setFont(font(TEXT, 13))
            hb.setCursor(Qt.PointingHandCursor)
            hb.setFixedHeight(32)
            hb.clicked.connect(help_slot)
            outer.addWidget(hb)

        # Das Kit markiert die aktive Seite an seinen eigenen Knöpfen; wir hören mit.
        for name, b in getattr(window, "nav_buttons", {}).items():
            b.toggled.connect(lambda on, n=name: on and self.mark(n))
        current = next((n for n, b in getattr(window, "nav_buttons", {}).items() if b.isChecked()), None)
        if current:
            self.mark(current)
        self.restyle()

    def _entry(self, name: str, weeks: str = "", indent: bool = True) -> _Entry:
        e = _Entry(name, weeks, indent)
        e.clicked.connect(lambda _=False, n=name: self.go(n))
        self.entries[name] = e
        return e

    def go(self, name: str):
        self.window_.navigate(name)
        self.mark(name)

    def mark(self, name: str):
        self.current = name
        T = self.mod.T
        for n, e in self.entries.items():
            on = n == name
            e.setChecked(on)
            e.text_.setFont(font(TEXT, 14, QFont.DemiBold if on else QFont.Normal))
            # Farbe direkt am Label: Qt-Stylesheets kennen :checked am Elternknopf nicht zuverlässig.
            e.text_.setStyleSheet(f"color: {T.get('blue') if on else T['sec']}; background: transparent;")
        for g in self.groups:
            if name in g.names and not g.open_:
                g.set_open(True)

    def restyle(self):
        """Farben aus dem Kit (T), damit die Leiste Hell/Dunkel des Kits folgt."""
        T = self.mod.T
        accent = T.get("blue", "#ea2804")
        self.setStyleSheet(f"""
#mksidebar, #navhost, #navscroll {{ background: {T['nav']}; }}
#mksidebar {{ border-right: 1px solid {T['line']}; }}
QPushButton#navgroup, QPushButton#navitem, QPushButton#navfoot {{
    background: transparent; border: 2px solid transparent; border-radius: 8px; text-align: left; }}
QPushButton#navgroup:hover, QPushButton#navitem:hover, QPushButton#navfoot:hover {{ background: {T['fill']}; }}
QPushButton#navgroup:focus, QPushButton#navitem:focus, QPushButton#navfoot:focus {{ border-color: {accent}; }}
QPushButton#navitem:checked {{ background: {T['card']}; border-left: 3px solid {accent}; }}
QPushButton#navfoot {{ color: {T['sec']}; padding-left: 10px; }}
#grouptitle {{ color: {T['text']}; background: transparent; }}
#chev {{ color: {T['ter']}; background: transparent; }}
#weeks {{ color: {T['ter']}; background: transparent; }}
QScrollBar:vertical {{ width: 6px; background: transparent; }}
QScrollBar::handle:vertical {{ background: {T['line']}; border-radius: 3px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
""")
        self.mark(self.current)
