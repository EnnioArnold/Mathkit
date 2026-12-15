"""Startseite: oranges Hero-Band mit grossem Partikel-Orb, darunter drei Fachkarten mit Motiv."""

from __future__ import annotations

import math
import time

from PySide6.QtCore import (QEasingCurve, QParallelAnimationGroup, QPointF, QPropertyAnimation,
                            QRectF, QSequentialAnimationGroup, Qt, QTimer, Signal)
from PySide6.QtGui import (QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen,
                           QRadialGradient)
from PySide6.QtWidgets import (QFrame, QGraphicsOpacityEffect,
                               QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget)

from .kits import KITS, Kit
from .theme import C, DISPLAY, MONO, TEXT, font


def label(text: str, f: QFont, color: str, wrap: bool = False) -> QLabel:
    lb = QLabel(text)
    lb.setFont(f)
    lb.setWordWrap(wrap)
    lb.setStyleSheet(f"color: {color}; background: transparent;")
    return lb


# ── Hero ─────────────────────────────────────────────────────────────────


class HeroOrb(QWidget):
    """Der Orb aus dmatkit, im 64er-Preset gerechnet und gross gezeichnet (helle Punkte auf Orange)."""

    def __init__(self, orb_mod, size: int = 300, zustand: str = "working"):
        super().__init__()
        self.orb, self.zustand = orb_mod, zustand
        self.setFixedSize(size, size)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._t0 = time.monotonic()
        self.timer = QTimer(self, interval=33, timeout=self.update)   # ~30 fps, nur sichtbar

    def showEvent(self, e):
        super().showEvent(e)
        self.timer.start()

    def hideEvent(self, e):
        super().hideEvent(e)
        self.timer.stop()

    def paintEvent(self, e):
        frame, speed, opts = self.orb.resolve(self.zustand, 64)
        t = (time.monotonic() - self._t0) * speed
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        k = self.width() / 64
        # weicher Schein hinter der Kugel
        glow = QRadialGradient(QPointF(self.width() / 2, self.height() / 2), self.width() / 2)
        glow.setColorAt(0.0, QColor(255, 236, 220, 110))
        glow.setColorAt(0.55, QColor(255, 200, 170, 40))
        glow.setColorAt(1.0, QColor(255, 200, 170, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(glow)
        p.drawEllipse(self.rect())
        p.scale(k, k)
        for d in frame(64, t, opts):
            w = min(1.0, max(0.0, d["w"]))
            p.setBrush(QColor(255, 255, 255, round(d["a"] * (0.35 + 0.65 * (1 - w)) * 255)))
            r = max(d["r"], 0.35)
            p.drawEllipse(QRectF(d["x"] - r, d["y"] - r, 2 * r, 2 * r))
        p.end()


class Hero(QWidget):
    """Oranges Band wie auf den Startseiten der Kits: Titel links, Orb rechts."""

    def __init__(self, orb_mod):
        super().__init__()
        self.setMinimumHeight(330)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        row = QHBoxLayout(self)
        row.setContentsMargins(48, 40, 32, 40)
        col = QVBoxLayout()
        col.setSpacing(14)
        col.addStretch()
        col.addWidget(label("HSLU · SEMESTER 1 · DREI KITS", font(MONO, 12, QFont.Normal, 1.2),
                            "rgba(255,255,255,0.82)"))
        col.addWidget(label("Mathe,\nSchritt für Schritt.", font(DISPLAY, 60, QFont.Bold, -1.8), "#ffffff"))
        col.addWidget(label("Jede Rechnung mit exaktem Rechenweg, Zeichnung und Regelnamen —\n"
                            "so, wie sie auf dem Prüfungsblatt stünde.",
                            font(TEXT, 16), "rgba(255,255,255,0.86)"))
        col.addStretch()
        row.addLayout(col, 1)
        row.addWidget(HeroOrb(orb_mod), 0, Qt.AlignVCenter)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0.0, QColor(C["primary"]))
        g.setColorAt(1.0, QColor("#ff6a3d"))
        path = QPainterPath()
        path.addRoundedRect(r, 24, 24)
        p.fillPath(path, g)
        # rosa Licht unten links, warmes Licht oben rechts
        for cx, cy, rad, col in ((0.1, 1.0, 0.55, QColor(244, 168, 160, 150)),
                                 (0.85, 0.15, 0.45, QColor(255, 140, 90, 120))):
            rg = QRadialGradient(QPointF(r.width() * cx, r.height() * cy), r.width() * rad)
            rg.setColorAt(0, col)
            rg.setColorAt(1, QColor(col.red(), col.green(), col.blue(), 0))
            p.fillPath(path, rg)
        p.end()


# ── Motive der Fachkarten ────────────────────────────────────────────────


def _motif_analysis(p: QPainter, r: QRectF, ink: QColor, accent: QColor):
    ox, oy, w, h = r.left() + 18, r.bottom() - 18, r.width() - 36, r.height() - 36
    p.setPen(QPen(QColor(ink.red(), ink.green(), ink.blue(), 60), 1))
    p.drawLine(QPointF(ox, oy), QPointF(ox + w, oy))
    p.drawLine(QPointF(ox, oy), QPointF(ox, oy - h))
    f = lambda x: 0.48 + 0.34 * math.sin(6.2 * x - 1.1) * (1.1 - 0.5 * x)   # noqa: E731
    path = QPainterPath(QPointF(ox, oy - f(0) * h))
    for i in range(1, 81):
        x = i / 80
        path.lineTo(ox + x * w, oy - f(x) * h)
    p.setPen(QPen(ink, 2))
    p.drawPath(path)
    x0, dx = 0.47, 1e-3
    m = (f(x0 + dx) - f(x0 - dx)) / (2 * dx)
    px, py = ox + x0 * w, oy - f(x0) * h
    p.setPen(QPen(accent, 2))
    span = 0.2
    p.drawLine(QPointF(px - span * w, py + m * span * h), QPointF(px + span * w, py - m * span * h))
    p.setBrush(accent)
    p.drawEllipse(QPointF(px, py), 4.5, 4.5)


def _motif_graph(p: QPainter, r: QRectF, ink: QColor, accent: QColor):
    pts = [(0.12, 0.6), (0.32, 0.22), (0.38, 0.8), (0.6, 0.45), (0.8, 0.18), (0.88, 0.75)]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 5), (1, 4)]
    path = [(0, 2), (2, 3), (3, 4)]
    P = [QPointF(r.left() + x * r.width(), r.top() + y * r.height()) for x, y in pts]
    for a, b in edges:
        hot = (a, b) in path
        p.setPen(QPen(accent if hot else QColor(ink.red(), ink.green(), ink.blue(), 110), 2.4 if hot else 1.4))
        p.drawLine(P[a], P[b])
    for i, q in enumerate(P):
        hot = any(i in e for e in path)
        p.setPen(QPen(accent if hot else ink, 1.6))
        p.setBrush(QColor(C["card"]))
        p.drawEllipse(q, 7, 7)


def _motif_vectors(p: QPainter, r: QRectF, ink: QColor, accent: QColor):
    p.setPen(QPen(QColor(ink.red(), ink.green(), ink.blue(), 28), 1))
    step = 18
    x = r.left() + 9
    while x < r.right():
        p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
        x += step
    y = r.top() + 9
    while y < r.bottom():
        p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
        y += step
    o = QPointF(r.left() + r.width() * 0.22, r.bottom() - 20)
    a = QPointF(r.width() * 0.42, -r.height() * 0.18)
    b = QPointF(r.width() * 0.12, -r.height() * 0.52)

    def arrow(s: QPointF, v: QPointF, col: QColor, width: float, dashed=False):
        pen = QPen(col, width)
        if dashed:
            pen.setStyle(Qt.DashLine)
        p.setPen(pen)
        e = s + v
        p.drawLine(s, e)
        ang = math.atan2(v.y(), v.x())
        for da in (2.6, -2.6):
            p.drawLine(e, e + QPointF(9 * math.cos(ang + da), 9 * math.sin(ang + da)))

    faint = QColor(ink.red(), ink.green(), ink.blue(), 90)
    arrow(o + a, b, faint, 1.2, dashed=True)
    arrow(o + b, a, faint, 1.2, dashed=True)
    arrow(o, a, ink, 2)
    arrow(o, b, ink, 2)
    arrow(o, a + b, accent, 2.6)


MOTIFS = {"anakit": _motif_analysis, "dmatkit": _motif_graph, "lialkit": _motif_vectors}


class Motif(QWidget):
    def __init__(self, key: str):
        super().__init__()
        self.key, self.hot = key, False
        self.setFixedHeight(150)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        bg = QPainterPath()
        bg.addRoundedRect(r, 12, 12)
        p.fillPath(bg, QColor(C["bone"]))
        p.setClipPath(bg)
        accent = QColor(C["primary"] if self.hot else C["charcoal"])
        MOTIFS[self.key](p, r.adjusted(14, 14, -14, -14), QColor(C["ink"]), accent)
        p.end()


# ── Fachkarte ────────────────────────────────────────────────────────────


class KitCard(QFrame):
    """Fachkarte; Klick, Enter oder Leertaste öffnet das Kit."""

    chosen = Signal(object)

    def __init__(self, kit: Kit, index: int):
        super().__init__()
        self.kit = kit
        self.setObjectName("card")
        self.setFocusPolicy(Qt.StrongFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName(f"{kit.fach} öffnen, Taste {index}")
        self.setMinimumWidth(260)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 20)
        lay.setSpacing(0)

        self.motif = Motif(kit.key)
        lay.addWidget(self.motif)
        lay.addSpacing(18)

        body = QVBoxLayout()
        body.setContentsMargins(10, 0, 10, 0)
        body.setSpacing(8)
        top = QHBoxLayout()
        badge = QLabel(kit.modul)
        badge.setObjectName("badge")
        badge.setFont(font(MONO, 12))
        top.addWidget(badge)
        top.addStretch()
        key = QLabel(str(index))
        key.setObjectName("keycap")
        key.setFont(font(MONO, 12))
        key.setAlignment(Qt.AlignCenter)
        key.setFixedSize(24, 24)
        key.setToolTip(f"Taste {index}")
        top.addWidget(key)
        body.addLayout(top)
        body.addSpacing(4)
        body.addWidget(label(kit.fach, font(DISPLAY, 26, QFont.Bold, -0.6), C["ink"], wrap=True))
        body.addWidget(label(kit.text, font(TEXT, 15), C["mute"], wrap=True))
        body.addSpacing(10)
        foot = QHBoxLayout()
        foot.addWidget(label(kit.wochen, font(MONO, 12), C["mute"]))
        foot.addStretch()
        self.go = QLabel("→")
        self.go.setObjectName("go")
        self.go.setFont(font(TEXT, 17, QFont.DemiBold))
        self.go.setAlignment(Qt.AlignCenter)
        self.go.setFixedSize(40, 40)
        foot.addWidget(self.go)
        body.addLayout(foot)
        lay.addLayout(body)
        lay.addStretch()


    def _hot(self, on: bool):
        self.motif.hot = on
        self.motif.update()
        self.setProperty("hot", on)
        for w in (self, self.go):
            w.style().unpolish(w)
            w.style().polish(w)

    def enterEvent(self, e):
        self._hot(True)
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._hot(self.hasFocus())
        super().leaveEvent(e)

    def focusInEvent(self, e):
        self._hot(True)
        super().focusInEvent(e)

    def focusOutEvent(self, e):
        self._hot(self.underMouse())
        super().focusOutEvent(e)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.chosen.emit(self.kit)
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.chosen.emit(self.kit)
        else:
            super().keyPressEvent(event)


STYLE = f"""
#home {{ background: {C['canvas']}; }}
#card {{ background: {C['card']}; border: 1px solid {C['hairline']}; border-radius: 18px; }}
#card[hot="true"] {{ border: 1px solid {C['ink']}; background: #fffdfa; }}
#badge {{ background: {C['bone']}; color: {C['body']}; border-radius: 6px; padding: 4px 9px; }}
#keycap {{ color: {C['mute']}; border: 1px solid {C['hairline']}; border-bottom-width: 2px;
           border-radius: 6px; background: {C['canvas']}; }}
#go {{ color: {C['ink']}; background: {C['bone']}; border-radius: 20px; }}
#card[hot="true"] #go {{ color: #ffffff; background: {C['primary']}; }}
"""


class Home(QWidget):
    """Startseite: Marke, Hero, Fachkarten."""

    chosen = Signal(object)

    def __init__(self, orb_mod):
        super().__init__()
        self.setObjectName("home")
        self.setAttribute(Qt.WA_StyledBackground)
        self.setStyleSheet(STYLE)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(40, 28, 40, 36)
        outer.setSpacing(0)

        brand = QHBoxLayout()
        brand.setSpacing(10)
        self.orb = orb_mod.ThinkingOrb(20, "breathing")
        brand.addWidget(self.orb)
        brand.addWidget(label("mathkit", font(DISPLAY, 19, QFont.Bold, -0.4), C["ink"]))
        brand.addStretch()
        brand.addWidget(label("Fach wählen  ·  1  2  3", font(MONO, 12), C["mute"]))
        outer.addLayout(brand)
        outer.addSpacing(22)

        self.hero = Hero(orb_mod)
        outer.addWidget(self.hero)
        outer.addSpacing(28)

        head = QHBoxLayout()
        head.addWidget(label("Fächer", font(DISPLAY, 28, QFont.Bold, -0.6), C["ink"]))
        head.addStretch()
        head.addWidget(label("Zurück zur Wahl jederzeit mit Ctrl+0", font(TEXT, 13), C["mute"]),
                       0, Qt.AlignBottom)
        outer.addLayout(head)
        outer.addSpacing(16)

        row = QHBoxLayout()
        row.setSpacing(18)
        self.cards = []
        for i, kit in enumerate(KITS, 1):
            card = KitCard(kit, i)
            card.chosen.connect(self.chosen)
            row.addWidget(card)
            self.cards.append(card)
        outer.addLayout(row, 1)
        self._entered = False

    def showEvent(self, e):
        super().showEvent(e)
        if not self._entered:               # Karten einmal gestaffelt einblenden (350 ms, 70 ms Versatz)
            self._entered = True
            self._intro = QParallelAnimationGroup(self)
            for i, card in enumerate(self.cards):
                card.setGraphicsEffect(eff := QGraphicsOpacityEffect(card, opacity=0.0))
                seq = QSequentialAnimationGroup(self._intro)
                seq.addPause(120 + 70 * i)
                seq.addAnimation(QPropertyAnimation(eff, b"opacity", self, startValue=0.0, endValue=1.0,
                                                    duration=350, easingCurve=QEasingCurve.OutCubic))
                self._intro.addAnimation(seq)
            self._intro.finished.connect(lambda: [c.setGraphicsEffect(None) for c in self.cards])
            self._intro.start()
