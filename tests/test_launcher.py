"""Smoke-Test: Startseite baut, jedes Kit lädt eingebettet, Wechsel tauscht die App-Module."""

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from mathkit import kits, launcher, theme  # noqa: E402

app = QApplication.instance() or QApplication([])
theme.register_fonts()


def test_alle_kits_laden_und_wechseln():
    shell = launcher.Shell()
    assert shell.stack.currentWidget() is shell.home
    for kit in kits.KITS + kits.KITS:           # zweite Runde: Wechsel zwischen fertigen Kits
        shell._build(kit)
        page = shell.stack.currentWidget()
        assert page is shell.pages[kit.key]
        assert page.window_.__class__.__module__ == f"{kit.key}.app.{kit.key}_qt"
        seiten = sys.modules.get("seiten")
        if seiten is not None:                   # anakit hat kein seiten/
            assert all(Path(p).parent == kit.app_dir for p in seiten.__path__)
    assert shell.stack.count() == 2 + len(kits.KITS)   # Home, Laden, je ein Kit
    shell.go_home()
    assert shell.stack.currentWidget() is shell.home
    shell.close()
