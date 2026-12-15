"""Mathkit: zuerst das Fach wählen, dann läuft das Kit eingebettet im selben Fenster.

Start:  python -m mathkit   (oder: mathkit)
"""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel, QMainWindow,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from . import kits, theme
from .kits import KITS, Kit
from .theme import C, DISPLAY, MONO, TEXT, font


def label(text: str, f: QFont, color: str, wrap: bool = False) -> QLabel:
    lb = QLabel(text)
    lb.setFont(f)
    lb.setWordWrap(wrap)
    lb.setStyleSheet(f"color: {color}; background: transparent;")
    return lb


class KitCard(QFrame):
    """Fachkarte; Klick, Enter oder Leertaste öffnet das Kit."""

    chosen = Signal(object)

    def __init__(self, kit: Kit, index: int):
        super().__init__()
        self.kit = kit
        self.setObjectName("card")
        self.setFocusPolicy(Qt.StrongFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName(f"{kit.fach} öffnen")
        self.setMinimumSize(250, 230)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(12)

        top = QHBoxLayout()
        badge = label(kit.modul, font(MONO, 12), C["body"])
        badge.setObjectName("badge")
        badge.setStyleSheet("")             # Farbe kommt aus #badge in theme.STYLE
        top.addWidget(badge)
        top.addStretch()
        top.addWidget(label(f"{index}", font(MONO, 12), C["mute"]))
        lay.addLayout(top)
        lay.addSpacing(8)
        lay.addWidget(label(kit.fach, font(DISPLAY, 26, QFont.Bold, -0.5), C["ink"], wrap=True))
        lay.addWidget(label(kit.text, font(TEXT, 15), C["mute"], wrap=True))
        lay.addStretch()
        foot = QHBoxLayout()
        foot.addWidget(label(kit.wochen, font(TEXT, 13), C["mute"]))
        foot.addStretch()
        foot.addWidget(label("Öffnen →", font(TEXT, 14, QFont.DemiBold), C["primary"]))
        lay.addLayout(foot)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.chosen.emit(self.kit)
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.chosen.emit(self.kit)
        else:
            super().keyPressEvent(event)


class Home(QWidget):
    """Startseite: Orb, Titel, drei Fachkarten."""

    chosen = Signal(object)

    def __init__(self, orb_cls):
        super().__init__()
        self.setObjectName("home")
        self.setAttribute(Qt.WA_StyledBackground)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(48, 40, 48, 48)

        brand = QHBoxLayout()
        brand.setSpacing(10)
        self.orb = orb_cls(20, "breathing")
        brand.addWidget(self.orb)
        brand.addWidget(label("mathkit", font(DISPLAY, 18, QFont.Bold, -0.3), C["ink"]))
        brand.addStretch()
        brand.addWidget(label("HSLU · Semester 1", font(MONO, 12), C["mute"]))
        outer.addLayout(brand)
        outer.addStretch(2)

        outer.addWidget(label("Welches Fach?", font(DISPLAY, 56, QFont.Bold, -1.5), C["ink"]))
        outer.addSpacing(8)
        outer.addWidget(label("Jeder Schritt so, wie er auf dem Prüfungsblatt stünde. "
                              "Wähle ein Kit, mit der Maus oder mit 1, 2 und 3.",
                              font(TEXT, 17), C["body"], wrap=True))
        outer.addSpacing(32)

        row = QHBoxLayout()
        row.setSpacing(16)
        self.cards = []
        for i, kit in enumerate(KITS, 1):
            card = KitCard(kit, i)
            card.chosen.connect(self.chosen)
            row.addWidget(card)
            self.cards.append(card)
        outer.addLayout(row)
        outer.addStretch(3)


class Loading(QWidget):
    """Ladeanzeige mit dem Orb aus dmatkit."""

    def __init__(self, orb_cls):
        super().__init__()
        self.setObjectName("home")
        self.setAttribute(Qt.WA_StyledBackground)
        lay = QVBoxLayout(self)
        lay.addStretch()
        self.orb = orb_cls(64, "composing")
        lay.addWidget(self.orb, 0, Qt.AlignHCenter)
        lay.addSpacing(16)
        self.text = label("", font(TEXT, 15), C["mute"])
        self.text.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.text)
        lay.addStretch()


class KitPage(QWidget):
    """Kopfleiste mit »← Fächer« über dem eingebetteten Kit-Fenster."""

    def __init__(self, kit: Kit, window: QMainWindow, back):
        super().__init__()
        self.window_ = window
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        bar = QFrame()
        bar.setObjectName("topbar")
        bar.setStyleSheet(theme.STYLE)      # nur die Leiste, damit nichts ins Kit durchschlägt
        bar.setFixedHeight(48)
        row = QHBoxLayout(bar)
        row.setContentsMargins(16, 0, 16, 0)
        btn = QPushButton("← Fächer")
        btn.setObjectName("back")
        btn.setFont(font(TEXT, 13, QFont.DemiBold))
        btn.setFixedHeight(32)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setToolTip("Zurück zur Fächerwahl (Ctrl+0)")
        btn.clicked.connect(back)
        row.addWidget(btn)
        row.addSpacing(12)
        row.addWidget(label(kit.fach, font(DISPLAY, 16, QFont.Bold, -0.3), C["ink"]))
        row.addWidget(label(kit.modul, font(MONO, 12), C["mute"]))
        row.addStretch()
        lay.addWidget(bar)

        window.setWindowFlags(Qt.Widget)    # QMainWindow als gewöhnliches Kind-Widget
        lay.addWidget(window, 1)


class Shell(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mathkit")
        self.resize(1280, 860)
        self.setMinimumSize(900, 600)
        orb_cls = kits.load_orb_class()
        self.pages: dict[str, KitPage] = {}

        self.stack = QStackedWidget()
        self.stack.setObjectName("shell")
        self.stack.setStyleSheet(theme.STYLE)
        self.home = Home(orb_cls)
        self.home.chosen.connect(self.open_kit)
        self.loading = Loading(orb_cls)
        self.stack.addWidget(self.home)
        self.stack.addWidget(self.loading)
        self.setCentralWidget(self.stack)

        for i, kit in enumerate(KITS, 1):
            sc = QShortcut(QKeySequence(str(i)), self.home)
            sc.activated.connect(lambda k=kit: self.stack.currentWidget() is self.home and self.open_kit(k))
        QShortcut(QKeySequence("Ctrl+0"), self, activated=self.go_home)

    def go_home(self):
        self.stack.setCurrentWidget(self.home)
        self.setWindowTitle("Mathkit")

    def open_kit(self, kit: Kit):
        if kit.key in self.pages:
            self._show(kit)
            return
        self.loading.text.setText(f"{kit.fach} wird geladen …")
        self.stack.setCurrentWidget(self.loading)
        # shortcut: der Import läuft im GUI-Thread, der Orb steht dabei kurz still;
        # ein Thread-Import lohnt erst, wenn das Laden spürbar länger als 1–2 s dauert.
        QTimer.singleShot(80, lambda: self._build(kit))

    def _build(self, kit: Kit):
        if kit.key in self.pages:           # Doppelklick während des Ladens
            self._show(kit)
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            page = KitPage(kit, kits.create_window(kit), self.go_home)
        except Exception as exc:            # Kit defekt: Meldung zeigen statt abstürzen
            self.loading.text.setText(f"{kit.fach} liess sich nicht laden:\n{exc}")
            QTimer.singleShot(4000, self.go_home)
            raise
        finally:
            QApplication.restoreOverrideCursor()
        self.pages[kit.key] = page
        self.stack.addWidget(page)
        self._show(kit)

    def _show(self, kit: Kit):
        kits.activate(kit)                  # Module des sichtbaren Kits in sys.modules
        self.stack.setCurrentWidget(self.pages[kit.key])
        self.setWindowTitle(f"Mathkit · {kit.fach}")

    def closeEvent(self, event):
        for page in self.pages.values():
            page.window_.close()            # Kits beenden ihre Hintergrundläufe in closeEvent
        super().closeEvent(event)


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Mathkit")
    theme.register_fonts()
    shell = Shell()
    if "--selftest" in sys.argv:            # für CI und das fertige Bundle: jedes Kit einmal laden
        for kit in KITS:
            shell._build(kit)
        if sys.stdout:                      # im Windows-Bundle ohne Konsole ist stdout None
            print("selftest ok:", ", ".join(shell.pages))
        shell.close()
        return
    shell.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
