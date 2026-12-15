"""Seitenleiste der eingebetteten Kits — gebaut wie das Inhaltsverzeichnis eines Skripts.

Links eine feste Spalte mit den Semesterwochen (Monospace, »02–04«), daneben das Thema.
Themen mit mehreren Seiten klappen auf; offen ist das Thema der aktuellen Seite. Oben eine
Suche (⌘K / Ctrl+K): Treffer erscheinen flach mit ihrem Thema, Enter öffnet den ersten.

Die Leiste liest das NAV des Kits ([(Gruppe, [(Eintrag, Ziel)])]) und ruft window.navigate.
Welche Seite aktiv ist, meldet das Kit über seine (versteckten) nav_buttons — so bleibt die
Leiste richtig, auch wenn das Kit selbst navigiert. Farben kommen aus dem T des Kits, damit
die Leiste Hell/Dunkel folgt.
"""

from __future__ import annotations

import re
import sys
import unicodedata

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea,
                               QVBoxLayout, QWidget)

from .theme import MONO, SMALL, font

WIDTH = 264
NUM_W = 52                      # Spalte für die Wochen
_WEEK = re.compile(r"^SW\s")


def split_group(group: str) -> tuple[str, str]:
    """»SW 1–3 · Gauss & LR« / »Logik · SW 2–4« → (Thema, Wochen)."""
    parts = [p.strip() for p in group.split("·")]
    weeks = [p for p in parts if _WEEK.match(p)]
    topic = " · ".join(p for p in parts if not _WEEK.match(p))
    return topic or (weeks[0] if weeks else group), (weeks[0] if weeks else "")


def week_tag(weeks: str) -> str:
    """»SW 1–3« → »01–03«, »SW 11, 12« → »11·12«: liest sich wie Kapitelnummern."""
    if not weeks:
        return ""
    body = weeks.replace("SW", "").strip()
    return re.sub(r"\d+", lambda m: f"{int(m.group()):02d}", body).replace(", ", "·").replace(" ", "")


def _norm(text: str) -> str:
    """Für die Suche: ohne Akzente und Umlautpunkte, klein (»Zählen« findet man mit »zahl«)."""
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c)).casefold()


def matches(query: str, *fields: str) -> bool:
    hay = _norm(" ".join(fields))
    return all(tok in hay for tok in _norm(query).split())


def _search_icon(color: str, size: int = 16) -> QIcon:
    pm = QPixmap(size * 2, size * 2)
    pm.setDevicePixelRatio(2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(color), 1.6, Qt.SolidLine, Qt.RoundCap))
    p.drawEllipse(QRectF(2.5, 2.5, 8.5, 8.5))
    p.drawLine(QPointF(10, 10), QPointF(13.5, 13.5))
    p.end()
    return QIcon(pm)


class _Row(QPushButton):
    """Eine Zeile: Wochenspalte | Text (+ Unterzeile) | Auf/Zu-Zeichen."""

    def __init__(self, text: str, tag: str = "", sub: str = "", kind: str = "entry"):
        super().__init__()
        self.setObjectName(kind)                    # entry | group | hit
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName(f"{text} ({sub})" if sub else text)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 0, 10, 0)
        lay.setSpacing(0)
        self.tag = QLabel(tag)
        self.tag.setFixedWidth(NUM_W)
        self.tag.setFont(font(MONO, 11))
        col = QVBoxLayout()
        col.setSpacing(1)
        col.setContentsMargins(0, 7, 0, 7)            # Luft, falls ein Titel umbricht
        self.text_ = QLabel(text)
        self.text_.setWordWrap(True)
        # Replicate: Betonung über die Schrift, nicht über das Gewicht. Themen tragen die
        # Display-Stimme (Bricolage SemiBold), Seiten den 12pt-Schnitt.
        self.text_.setFont(font(SMALL, 14, QFont.DemiBold) if kind == "group" else font(SMALL, 14))
        col.addWidget(self.text_)
        self.sub = None
        if sub:
            self.sub = QLabel(sub)
            self.sub.setFont(font(SMALL, 12))
            col.addWidget(self.sub)
        self.chev = QLabel("")
        self.chev.setFixedWidth(14)
        self.chev.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.chev.setFont(font(MONO, 13))
        for w in (self.tag, self.text_, self.chev, self.sub):
            if w is not None:
                w.setAttribute(Qt.WA_TransparentForMouseEvents)
        lay.addWidget(self.tag)
        lay.addLayout(col, 1)
        lay.addWidget(self.chev)
        # QPushButton wächst nicht mit umbrechendem Text: Zeilen selbst zählen.
        room = WIDTH - 24 - 2 - 8 - 10 - NUM_W - 14 - 4
        fm = QFontMetrics(self.text_.font())
        lines = 1 + (fm.horizontalAdvance(text) > room)
        extra = QFontMetrics(self.sub.font()).lineSpacing() + 1 if self.sub else 0
        self.setMinimumHeight(max(34, lines * fm.lineSpacing() + extra + 14))


class Sidebar(QFrame):
    def __init__(self, window, help_slot=None):
        super().__init__()
        self.setObjectName("mksidebar")
        self.setFixedWidth(WIDTH)
        self.window_ = window
        self.mod = sys.modules[type(window).__module__]
        self.entries: dict[str, _Row] = {}
        self.index: list[tuple[str, str, str]] = []          # (Eintrag, Thema, Wochen) für die Suche
        self.groups: list[dict] = []
        self.current = ""

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 14, 12, 12)
        outer.setSpacing(0)

        # ── Suche
        self.search = QLineEdit()
        self.search.setObjectName("navsearch")
        hint = "⌘K" if sys.platform == "darwin" else "Ctrl+K"
        self.search.setPlaceholderText(f"Thema suchen   {hint}")
        self.search.setFont(font(SMALL, 14))
        self.search.setFixedHeight(34)
        self.search.setClearButtonEnabled(True)
        self.search.setAccessibleName("Themen durchsuchen")
        self.search.textChanged.connect(self._filter)
        self.search.returnPressed.connect(self._open_first)
        self.search.installEventFilter(self)
        self._icon_action = self.search.addAction(QIcon(), QLineEdit.LeadingPosition)
        outer.addWidget(self.search)
        outer.addSpacing(14)

        # Kopfzeile wie in einer Tabelle: links die Woche, daneben das Thema.
        self.colhead = QWidget()
        ch = QHBoxLayout(self.colhead)
        ch.setContentsMargins(9, 0, 10, 6)
        ch.setSpacing(0)
        self.col_week = QLabel("Woche")
        self.col_week.setFixedWidth(NUM_W)
        self.col_topic = QLabel("Thema")
        for lb in (self.col_week, self.col_topic):
            lb.setFont(font(SMALL, 13))
        ch.addWidget(self.col_week)
        ch.addWidget(self.col_topic, 1)
        outer.addWidget(self.colhead)
        self.colrule = QFrame()
        self.colrule.setFixedHeight(1)
        outer.addWidget(self.colrule)
        outer.addSpacing(8)

        scroll = QScrollArea()
        scroll.setObjectName("navscroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        host = QWidget()
        host.setObjectName("navhost")
        scroll.setWidget(host)
        self.list_ = QVBoxLayout(host)
        self.list_.setContentsMargins(0, 0, 2, 0)
        self.list_.setSpacing(2)

        # ── Inhaltsverzeichnis
        self.toc = QWidget()
        toc = QVBoxLayout(self.toc)
        toc.setContentsMargins(0, 0, 0, 0)
        toc.setSpacing(2)
        for group, items in self.mod.NAV:
            topic, weeks = split_group(group) if group else ("", "")
            tag = week_tag(weeks)
            if not group or len(items) == 1:          # Start, »Üben«, Thema mit nur einer Seite
                name = items[0][0]
                toc.addWidget(self._entry(name, tag))
                self.index.append((name, topic, weeks))
                if not group:
                    toc.addSpacing(8)
                continue
            head = _Row(topic, tag, kind="group")
            if weeks:
                head.setAccessibleName(f"{topic}, Semesterwochen {weeks.replace('SW ', '')}")
            body = QWidget()
            b = QVBoxLayout(body)
            b.setContentsMargins(0, 0, 0, 4)
            b.setSpacing(2)
            names = []
            for name, _target in items:
                b.addWidget(self._entry(name, ""))
                self.index.append((name, topic, weeks))
                names.append(name)
            g = {"head": head, "body": body, "names": names, "open": True}
            head.clicked.connect(lambda _=False, g=g: self._set_open(g, not g["open"]))
            self.groups.append(g)
            toc.addWidget(head)
            toc.addWidget(body)
            self._set_open(g, False)
        self.list_.addWidget(self.toc)

        # ── Suchtreffer (statt des Verzeichnisses, solange gesucht wird)
        self.hits = QWidget()
        self.hits_lay = QVBoxLayout(self.hits)
        self.hits_lay.setContentsMargins(0, 0, 0, 0)
        self.hits_lay.setSpacing(2)
        self.hits.hide()
        self.list_.addWidget(self.hits)
        self.list_.addStretch(1)
        outer.addWidget(scroll, 1)

        if help_slot is not None:
            outer.addSpacing(8)
            hb = QPushButton("Hilfe && Tastenkürzel")
            hb.setObjectName("navfoot")
            hb.setFont(font(SMALL, 13))
            hb.setCursor(Qt.PointingHandCursor)
            hb.setFixedHeight(32)
            hb.clicked.connect(help_slot)
            outer.addWidget(hb)

        for name, b in getattr(window, "nav_buttons", {}).items():
            b.toggled.connect(lambda on, n=name: on and self.mark(n))
        self.current = next((n for n, b in getattr(window, "nav_buttons", {}).items() if b.isChecked()), "")
        self.restyle()

    # ── Aufbau

    def _entry(self, name: str, tag: str) -> _Row:
        e = _Row(name, tag)
        e.clicked.connect(lambda _=False, n=name: self.go(n))
        self.entries[name] = e
        return e

    def _set_open(self, g: dict, on: bool):
        g["open"] = on
        g["body"].setVisible(on)
        g["head"].chev.setText("−" if on else "+")
        g["head"].setAccessibleDescription("aufgeklappt" if on else "zugeklappt")

    # ── Navigation

    def go(self, name: str):
        self.window_.navigate(name)
        self.mark(name)

    def mark(self, name: str):
        self.current = name
        T = self.mod.T
        for n, e in self.entries.items():
            on = n == name
            e.setProperty("active", on)
            e.style().unpolish(e)
            e.style().polish(e)
            # Farben direkt an den Labels: Qt-Stylesheets erreichen Kinder eines Zustands nicht sicher.
            e.text_.setStyleSheet(f"color: {T['text'] if on else T['sec']}; background: transparent;")
            e.tag.setStyleSheet(f"color: {T['blue'] if on else T['ter']}; background: transparent;")
        for g in self.groups:
            active = name in g["names"]
            if active and not g["open"]:
                self._set_open(g, True)
            g["head"].tag.setStyleSheet(f"color: {T['blue'] if active else T['ter']}; background: transparent;")

    # ── Suche

    def focus_search(self):
        self.search.setFocus()
        self.search.selectAll()

    def _hit_rows(self) -> list[_Row]:
        return [w for i in range(self.hits_lay.count())
                if isinstance(w := self.hits_lay.itemAt(i).widget(), _Row)]

    def _filter(self, query: str):
        while self.hits_lay.count():
            w = self.hits_lay.takeAt(0).widget()
            if w is not None:
                w.hide()                        # sofort weg, gelöscht wird später
                w.deleteLater()
        query = query.strip()
        self.toc.setVisible(not query)
        self.hits.setVisible(bool(query))
        if not query:
            return
        T = self.mod.T
        found = [(n, t, w) for n, t, w in self.index if matches(query, n, t, w)]
        for name, topic, weeks in found:
            sub = topic if topic and topic != name else ""      # die Woche steht schon vorne
            h = _Row(name, week_tag(weeks), sub, kind="hit")
            h.clicked.connect(lambda _=False, n=name: self._open(n))
            h.text_.setStyleSheet(f"color: {T['text']}; background: transparent;")
            h.tag.setStyleSheet(f"color: {T['ter']}; background: transparent;")
            if h.sub is not None:
                h.sub.setStyleSheet(f"color: {T['ter']}; background: transparent;")
            self.hits_lay.addWidget(h)
        if not found:
            themen = list(dict.fromkeys(t or n for n, t, _ in self.index[1:]))   # ohne »Start«, ohne Doppel
            ideen = " oder ".join(f"»{t}«" for t in themen[:2])
            empty = QLabel(f"Nichts zu »{query}«. Versuch es mit einem Thema wie {ideen}.")
            empty.setWordWrap(True)
            empty.setFont(font(SMALL, 13))
            empty.setContentsMargins(8, 6, 8, 6)
            empty.setStyleSheet(f"color: {T['ter']}; background: transparent;")
            self.hits_lay.addWidget(empty)

    def _open(self, name: str):
        self.search.clear()
        self.go(name)

    def _open_first(self):
        rows = self._hit_rows()
        if rows:
            rows[0].click()

    def eventFilter(self, obj, event):
        if obj is self.search and event.type() == QEvent.KeyPress:
            if event.key() == Qt.Key_Escape:
                self.search.clear()
                self.search.clearFocus()
                return True
            if event.key() == Qt.Key_Down and self._hit_rows():
                self._hit_rows()[0].setFocus()
                return True
        return super().eventFilter(obj, event)

    # ── Farben

    def restyle(self):
        T = self.mod.T
        dark = bool(T.get("dark"))
        bg = T.get("fill2", T["nav"]) if dark else T["fill"]       # leicht getönt: tritt zurück
        hover = "rgba(255,255,255,0.06)" if dark else "rgba(32,32,32,0.05)"
        self._icon_action.setIcon(_search_icon(T["ter"]))
        self.setStyleSheet(f"""
#mksidebar, #navhost, #navscroll {{ background: {bg}; }}
QPushButton#entry, QPushButton#group, QPushButton#hit, QPushButton#navfoot {{
    background: transparent; border: 1px solid transparent; border-radius: 8px; text-align: left; }}
QPushButton#entry:hover, QPushButton#group:hover, QPushButton#hit:hover, QPushButton#navfoot:hover {{
    background: {hover}; }}
QPushButton#entry[active="true"] {{ background: {T['card']}; border-color: {T['line']}; }}
QPushButton#entry:focus, QPushButton#group:focus, QPushButton#hit:focus, QPushButton#navfoot:focus {{
    border: 1px solid {T['blue']}; }}
QPushButton#navfoot {{ color: {T['ter']}; padding-left: 8px; }}
QPushButton#group QLabel {{ color: {T['text']}; background: transparent; }}
#navsearch {{ background: {T['card']}; color: {T['text']}; border: 1px solid {T['line']};
             border-radius: 8px; padding: 0 8px 0 2px; selection-background-color: {T['blue']}; }}
#navsearch:focus {{ border-color: {T['blue']}; }}
QScrollBar:vertical {{ width: 6px; background: transparent; }}
QScrollBar::handle:vertical {{ background: {T['line']}; border-radius: 3px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
""")
        for lb in (self.col_week, self.col_topic):
            lb.setStyleSheet(f"color: {T['ter']}; background: transparent;")
        self.colrule.setStyleSheet(f"background: {T['line']};")
        for g in self.groups:
            g["head"].chev.setStyleSheet(f"color: {T['ter']}; background: transparent;")
        self.mark(self.current)
        self._filter(self.search.text())
