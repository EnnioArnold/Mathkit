"""Einstellungen für alle drei Fächer an einer Stelle (Startseite).

Die Kits lesen ihre Werte aus QSettings(<kit>, "app") unter denselben Schlüsseln und die
Wolfram-AppID aus je einer Datei im Benutzerordner. Mathkit schreibt in alle drei, damit
jedes Kit — auch eines, das erst später geladen wird — dieselben Einstellungen sieht.
"""

from __future__ import annotations

import os
import webbrowser
from pathlib import Path

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFrame, QHBoxLayout, QLabel,
                               QLineEdit, QPushButton, QVBoxLayout, QWidget)

from . import theme
from .kits import KITS
from .theme import C, DISPLAY, TEXT, font

KIT_KEYS = tuple(k.key for k in KITS)
#: Gespeichert pro Kit; dmatkit und lialkit kennen alle, anakit die ersten vier.
DEFAULTS = {"dunkel": False, "dezimal": False, "anim_qualitaet": "Normal", "anim_auto": False,
            "partikel": True, "ruhig": False}
QUALITAET = ("Normal", "Scharf")          # die Stufen, die alle drei Kits kennen
HOME = Path.home()
APPID_FILES = (HOME / ".dmatkit_wolfram_appid", HOME / ".anakit_wolfram_appid",
               HOME / ".gauss_wolfram_appid")      # dmatkit, anakit, lialkit


def get(key: str):
    """Wert aus Mathkits eigenem Speicher; fällt auf das erste Kit zurück, das ihn kennt."""
    default = DEFAULTS[key]
    for org in ("mathkit", *KIT_KEYS):
        s = QSettings(org, "app")
        if s.contains(key):
            return s.value(key, default, type=type(default))
    return default


def put(key: str, value) -> None:
    for org in ("mathkit", *KIT_KEYS):
        QSettings(org, "app").setValue(key, value)


def load_appid() -> str:
    for path in APPID_FILES:
        try:
            value = path.read_text(encoding="utf-8").strip()
        except OSError:
            continue
        if value:
            return value
    return ""


def save_appid(key: str) -> None:
    for path in APPID_FILES:
        if key:
            path.write_text(key, encoding="utf-8")
            try:
                path.chmod(0o600)
            except OSError:
                pass
        else:
            path.unlink(missing_ok=True)


def apply_to_window(window) -> None:
    """Gespeicherte Werte auf ein schon geladenes Kit-Fenster anwenden."""
    import sys
    mod = sys.modules.get(type(window).__module__)
    T = getattr(mod, "T", {})
    if bool(T.get("dark")) != get("dunkel"):
        window.set_theme(int(get("dunkel")))
    partikel = getattr(mod, "PARTIKEL", None)
    if partikel is not None:
        partikel.an, partikel.ruhig = get("partikel"), get("ruhig")
    if hasattr(window, "apply_settings"):
        window.apply_settings()


# ── Bedienelemente ───────────────────────────────────────────────────────


def label(text: str, f: QFont, color: str, wrap: bool = False) -> QLabel:
    lb = QLabel(text)
    lb.setFont(f)
    lb.setWordWrap(wrap)
    lb.setStyleSheet(f"color: {color}; background: transparent;")
    return lb


class Segmented(QFrame):
    """Zwei bis drei Knöpfe, genau einer aktiv (z. B. Hell | Dunkel)."""

    changed = Signal(int)

    def __init__(self, options, index: int = 0):
        super().__init__()
        self.setObjectName("segment")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.setSpacing(0)
        self.buttons = []
        for i, text in enumerate(options):
            b = QPushButton(text)
            b.setCheckable(True)
            b.setAutoExclusive(True)
            b.setFont(font(TEXT, 13, QFont.Medium))
            b.setFixedHeight(28)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, i=i: self.changed.emit(i))
            lay.addWidget(b)
            self.buttons.append(b)
        self.set_value(index)

    @property
    def value(self) -> int:
        return next(i for i, b in enumerate(self.buttons) if b.isChecked())

    def set_value(self, index: int) -> None:
        self.buttons[index].setChecked(True)


class EinstellungenDialog(QDialog):
    """Darstellung, Rechnen, Animation, Effekte und Wolfram|Alpha für alle Fächer."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Einstellungen")
        self.setMinimumWidth(520)
        self.setStyleSheet(theme.style() + f"""
QDialog {{ background: {C['canvas']}; }}
QLineEdit, QComboBox {{ background: {C['card']}; color: {C['ink']}; border: 1px solid {C['hairline']};
                        border-radius: 8px; padding: 6px 10px; }}
QLineEdit:focus, QComboBox:focus {{ border-color: {C['primary']}; }}
QComboBox QAbstractItemView {{ background: {C['card']}; color: {C['ink']}; }}
QCheckBox {{ color: {C['ink']}; spacing: 8px; }}
#primary {{ background: {C['primary']}; color: {C['on_primary']}; border: none; border-radius: 16px;
            padding: 6px 18px; }}
#primary:hover {{ background: {C['primary_deep']}; }}
#primary:focus {{ border: 2px solid {C['ink']}; }}
""")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 22)
        lay.setSpacing(8)
        lay.addWidget(label("Einstellungen", font(DISPLAY, 26, QFont.Bold, -0.5), C["ink"]))
        lay.addWidget(label("Gelten für Analysis, Lineare Algebra und Diskrete Mathematik.",
                            font(TEXT, 13), C["mute"]))

        def section(title: str):
            lay.addSpacing(14)
            lay.addWidget(label(title, font(TEXT, 14, QFont.DemiBold), C["ink"]))

        def row(text: str, widget: QWidget):
            r = QHBoxLayout()
            r.addWidget(label(text, font(TEXT, 14), C["body"]))
            r.addStretch()
            r.addWidget(widget)
            lay.addLayout(r)

        def check(text: str, on: bool) -> QCheckBox:
            cb = QCheckBox(text)
            cb.setFont(font(TEXT, 14))
            cb.setChecked(on)
            lay.addWidget(cb)
            return cb

        section("Darstellung")
        self.seg_theme = Segmented(["Hell", "Dunkel"], int(get("dunkel")))
        row("Farbschema", self.seg_theme)

        section("Rechnen")
        self.seg_fmt = Segmented(["Exakt", "Dezimal"], int(get("dezimal")))
        row("Zahlenformat", self.seg_fmt)

        section("Animation")
        self.drop_q = QComboBox()
        self.drop_q.addItems(QUALITAET)
        self.drop_q.setCurrentText(get("anim_qualitaet") if get("anim_qualitaet") in QUALITAET else "Normal")
        self.drop_q.setFont(font(TEXT, 13))
        self.drop_q.setFixedWidth(150)
        row("Standardqualität", self.drop_q)
        self.cb_auto = check("Animation nach »Rechnen« gleich rendern", get("anim_auto"))

        section("Effekte")
        self.cb_partikel = check("Partikel-Effekte (Funken, Staub)", get("partikel"))
        self.cb_ruhig = check("Bewegung reduzieren", get("ruhig"))

        section("Wolfram|Alpha")
        lay.addWidget(label("Mit einer kostenlosen AppID prüfen die Fächer Rechnungen gegen Wolfram. "
                            "Sie bleibt in deinem Benutzerordner.", font(TEXT, 12), C["mute"], wrap=True))
        r = QHBoxLayout()
        self.field = QLineEdit(load_appid())
        self.field.setEchoMode(QLineEdit.Password)
        self.field.setPlaceholderText("z. B. ABCDEF-GHIJKLMNOP")
        self.field.setFont(font(TEXT, 13))
        self.field.setAccessibleName("Wolfram AppID")
        r.addWidget(self.field, 1)
        self.btn_show = self._button("Zeigen", self._zeigen)
        r.addWidget(self.btn_show)
        r.addWidget(self._button("AppID holen",
                                 lambda: webbrowser.open("https://developer.wolframalpha.com/access")))
        lay.addLayout(r)
        if os.environ.get("WOLFRAM_APPID", "").strip():
            lay.addWidget(label("Die Umgebungsvariable WOLFRAM_APPID ist gesetzt und hat Vorrang.",
                                font(TEXT, 12), C["mute"], wrap=True))

        lay.addSpacing(18)
        r = QHBoxLayout()
        r.addStretch()
        r.addWidget(self._button("Abbrechen", self.reject))
        ok = self._button("Speichern", self.accept)
        ok.setObjectName("primary")
        ok.setDefault(True)
        r.addWidget(ok)
        lay.addLayout(r)
        self.accepted.connect(self._save)

    def _button(self, text: str, slot) -> QPushButton:
        b = QPushButton(text)
        b.setObjectName("ghost")
        b.setFont(font(TEXT, 13, QFont.DemiBold))
        b.setFixedHeight(32)
        b.setCursor(Qt.PointingHandCursor)
        b.clicked.connect(slot)
        return b

    def _zeigen(self):
        hidden = self.field.echoMode() == QLineEdit.Password
        self.field.setEchoMode(QLineEdit.Normal if hidden else QLineEdit.Password)
        self.btn_show.setText("Verbergen" if hidden else "Zeigen")

    def _save(self):
        put("dunkel", bool(self.seg_theme.value))
        put("dezimal", bool(self.seg_fmt.value))
        put("anim_qualitaet", self.drop_q.currentText())
        put("anim_auto", self.cb_auto.isChecked())
        put("partikel", self.cb_partikel.isChecked())
        put("ruhig", self.cb_ruhig.isChecked())
        key = self.field.text().strip()
        if key != load_appid():
            save_appid(key)
