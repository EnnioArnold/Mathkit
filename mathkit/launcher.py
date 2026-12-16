"""Mathkit: zuerst das Fach wählen, dann läuft das Kit eingebettet im selben Fenster.

Start:  python -m mathkit   (oder: mathkit)
"""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt, QTimer
from pathlib import Path

from PySide6.QtGui import QFont, QGuiApplication, QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel, QMainWindow,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from . import kits, settings, theme
from .home import Home
from .sidebar import Sidebar
from .kits import KITS, Kit
from .theme import C, DISPLAY, MONO, TEXT, font


def label(text: str, f: QFont, color: str, wrap: bool = False) -> QLabel:
    lb = QLabel(text)
    lb.setFont(f)
    lb.setWordWrap(wrap)
    lb.setStyleSheet(f"color: {color}; background: transparent;")
    return lb


class Loading(QWidget):
    """Ladeanzeige mit dem Orb aus dmatkit."""

    def __init__(self, orb_mod):
        super().__init__()
        self.setObjectName("home")
        self.setAttribute(Qt.WA_StyledBackground)
        lay = QVBoxLayout(self)
        lay.addStretch()
        self.orb = orb_mod.ThinkingOrb(64, "composing")
        lay.addWidget(self.orb, 0, Qt.AlignHCenter)
        lay.addSpacing(16)
        self.text = label("", font(TEXT, 15), C["mute"])
        self.text.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.text)
        lay.addStretch()


class KitPage(QWidget):
    """Kopfleiste mit »← Fächer«, links die Mathkit-Seitenleiste, rechts das Kit ohne eigene Leiste."""

    def __init__(self, kit: Kit, window: QMainWindow, back):
        super().__init__()
        self.kit, self.window_, self.back = kit, window, back
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(0)
        self.bar = None
        self._build_bar()

        # Brand, Hell/Dunkel und Einstellungen des Kits gehören hier nicht hin: Mathkit hat
        # die Kopfleiste und die Startseite. Die Kit-Leiste bleibt bestehen (das Kit markiert
        # dort die aktive Seite), wird aber nicht gezeigt.
        # Die Mindestbreite des Kits rechnet seine eigene Leiste mit ein; die zeigen wir nicht.
        window.setMinimumWidth(window.minimumWidth() - window.sidebar.width() - window.hairline.width())
        window.sidebar.hide()
        window.hairline.hide()
        window.setWindowFlags(Qt.Widget)    # QMainWindow als gewöhnliches Kind-Widget
        body = QHBoxLayout()
        body.setSpacing(0)
        self.sidebar = Sidebar(window, getattr(window, "show_help", None))
        body.addWidget(self.sidebar)
        body.addWidget(window, 1)
        self.lay.addLayout(body, 1)

    def _build_bar(self):
        bar = QFrame()
        bar.setObjectName("topbar")
        bar.setStyleSheet(theme.style())    # nur die Leiste, damit nichts ins Kit durchschlägt
        bar.setFixedHeight(48)
        row = QHBoxLayout(bar)
        row.setContentsMargins(16, 0, 16, 0)
        btn = QPushButton("← Fächer")
        btn.setObjectName("back")
        btn.setFont(font(TEXT, 13, QFont.DemiBold))
        btn.setFixedHeight(32)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setToolTip("Zurück zur Fächerwahl mit Hell/Dunkel und Einstellungen (Ctrl+0)")
        btn.clicked.connect(self.back)
        row.addWidget(btn)
        row.addSpacing(12)
        row.addWidget(label(self.kit.fach, font(DISPLAY, 16, QFont.Bold, -0.3), C["ink"]))
        row.addStretch()
        if self.bar is not None:
            self.lay.replaceWidget(self.bar, bar)
            self.bar.deleteLater()
        else:
            self.lay.addWidget(bar)
        self.bar = bar

    def sync(self):
        """Gespeicherte Einstellungen übernehmen (nur für das sichtbare Kit, s. kits.activate)."""
        settings.apply_to_window(self.window_)
        self.sidebar.restyle()
        self._build_bar()


class Shell(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mathkit")
        # Seitenleiste 264 + breitestes Kit (~1180): so passt jedes Fach ohne Querscrollen.
        screen = QGuiApplication.primaryScreen()
        free = screen.availableGeometry() if screen else None
        self.resize(min(1460, free.width()) if free else 1460, min(900, free.height()) if free else 900)
        self.setMinimumSize(900, 600)
        self.orb_mod = orb_mod = kits.load_orb()
        self.pages: dict[str, KitPage] = {}
        theme.set_dark(settings.get("dunkel"))

        self.stack = QStackedWidget()
        self.stack.setObjectName("shell")
        self.stack.setStyleSheet(theme.style())
        self.home = self._new_home()
        self.loading = Loading(orb_mod)
        self.stack.addWidget(self.home)
        self.stack.addWidget(self.loading)
        self.setCentralWidget(self.stack)

        for i, kit in enumerate(KITS, 1):
            sc = QShortcut(QKeySequence(str(i)), self)   # an der Shell: die Startseite wird beim Umschalten neu gebaut
            sc.activated.connect(lambda k=kit: self.stack.currentWidget() is self.home and self.open_kit(k))
        QShortcut(QKeySequence("Ctrl+0"), self, activated=self.go_home)
        QShortcut(QKeySequence("Ctrl+,"), self, activated=self.show_settings)
        QShortcut(QKeySequence("Ctrl+K"), self, activated=self.focus_search)

    def focus_search(self):
        page = self.stack.currentWidget()
        if isinstance(page, KitPage):           # auf der Startseite gibt es nichts zu suchen
            page.sidebar.focus_search()

    def _new_home(self) -> Home:
        home = Home(self.orb_mod)
        home.chosen.connect(self.open_kit)
        home.theme_changed.connect(lambda i: self.set_dark(bool(i)))
        home.settings_requested.connect(self.show_settings)
        return home

    def set_dark(self, dark: bool):
        settings.put("dunkel", dark)
        self.restyle()

    def show_settings(self):
        self.go_home()
        if settings.EinstellungenDialog(self).exec():
            self.restyle()

    def restyle(self):
        """Startseite in der gespeicherten Palette neu aufbauen; Kits folgen, sobald man sie öffnet."""
        if bool(C["dark"]) == settings.get("dunkel"):
            return
        theme.set_dark(settings.get("dunkel"))
        self.stack.setStyleSheet(theme.style())
        old, self.home = self.home, self._new_home()
        self.home._entered = True             # beim Umschalten nicht noch einmal einblenden
        self.stack.insertWidget(0, self.home)
        self.stack.setCurrentWidget(self.home)
        self.stack.removeWidget(old)
        old.deleteLater()
        seg = self.home.seg_theme
        seg.buttons[seg.value].setFocus()   # Fokus bleibt auf der gewählten Option
        self.loading.text.setStyleSheet(f"color: {C['mute']}; background: transparent;")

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
        self.pages[kit.key].sync()
        self.stack.setCurrentWidget(self.pages[kit.key])
        self.setWindowTitle(f"Mathkit · {kit.fach}")

    def closeEvent(self, event):
        for page in self.pages.values():
            page.window_.close()            # Kits beenden ihre Hintergrundläufe in closeEvent
        super().closeEvent(event)


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Mathkit")
    app.setWindowIcon(QIcon(str(Path(__file__).with_name("assets") / "icon.png")))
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
    shell.stack.setFocus()                  # keine Karte startet hervorgehoben
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
