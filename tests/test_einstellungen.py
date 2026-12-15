"""Seitenleiste, Hell/Dunkel auf der Startseite und gemeinsame Einstellungen."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from mathkit import kits, launcher, settings, theme  # noqa: E402
from mathkit.sidebar import matches, split_group, week_tag  # noqa: E402

app = QApplication.instance() or QApplication([])
theme.register_fonts()


def test_gruppentitel_zerlegen():
    assert split_group("SW 1–3 · Gauss & LR") == ("Gauss & LR", "SW 1–3")
    assert split_group("Logik · SW 2–4") == ("Logik", "SW 2–4")
    assert split_group("Üben") == ("Üben", "")


def test_wochen_und_suche():
    assert week_tag("SW 1–3") == "01–03" and week_tag("SW 11, 12") == "11·12" and week_tag("") == ""
    assert matches("zahl", "Zählen") and matches("gauss lr", "LR-Zerlegung", "Gauss & LR")
    assert not matches("eigen", "Rang", "Inverse & Determinante")


def test_suche_in_der_seitenleiste():
    shell = launcher.Shell()
    lial = next(k for k in kits.KITS if k.key == "lialkit")
    shell._build(lial)
    sb = shell.pages["lialkit"].sidebar
    sb.search.setText("eigen")
    assert sb.toc.isHidden() and [r.text_.text() for r in sb._hit_rows()] == ["Eigenwerte"]
    sb._open_first()                                    # Enter öffnet den ersten Treffer
    assert sb.current == "Eigenwerte" and sb.search.text() == "" and not sb.toc.isHidden()
    assert shell.pages["lialkit"].window_.nav_buttons["Eigenwerte"].isChecked()
    sb.search.setText("qqq")
    assert sb._hit_rows() == []                         # Leerzustand mit Vorschlag statt Treffern
    sb.search.clear()
    shell.close()


def test_einstellung_gilt_fuer_alle_kits():
    settings.put("dezimal", True)
    for org in ("mathkit", *settings.KIT_KEYS):
        assert QSettings(org, "app").value("dezimal", type=bool) is True
    assert settings.get("dezimal") is True
    settings.put("dezimal", False)


def test_appid_in_alle_dateien(tmp_path, monkeypatch):
    files = tuple(tmp_path / n for n in ("a", "b", "c"))
    monkeypatch.setattr(settings, "APPID_FILES", files)
    settings.save_appid("ABC-123")
    assert all(f.read_text() == "ABC-123" for f in files) and settings.load_appid() == "ABC-123"
    settings.save_appid("")
    assert not any(f.exists() for f in files) and settings.load_appid() == ""


def test_seitenleiste_und_dunkelmodus():
    settings.put("dunkel", False)
    shell = launcher.Shell()
    for kit in kits.KITS:
        shell._build(kit)
        page = shell.pages[kit.key]
        assert page.window_.sidebar.isHidden()              # Kit-Leiste samt Hell/Dunkel verborgen
        nav = page.sidebar.mod.NAV
        ziel = nav[-1][1][-1][0]                            # letzter Eintrag, z. B. »Aufgaben«
        page.sidebar.entries[ziel].click()
        assert page.window_.nav_buttons[ziel].isChecked()
        assert page.sidebar.current == ziel and page.sidebar.entries[ziel].property("active")
        # Navigiert das Kit selbst, folgt die Leiste.
        start = nav[0][1][0][0]
        page.window_.navigate(start)
        assert page.sidebar.current == start

    shell.go_home()
    shell.home.theme_changed.emit(1)                        # Startseite: Dunkel
    assert theme.C["dark"] and settings.get("dunkel")
    assert shell.home.seg_theme.value == 1
    for kit in kits.KITS:
        shell._show(kit)
        assert page_dark(shell, kit)
    shell.go_home()
    shell.home.theme_changed.emit(0)
    shell._show(kits.KITS[0])
    assert not page_dark(shell, kits.KITS[0])
    shell.close()


def page_dark(shell, kit) -> bool:
    return bool(shell.pages[kit.key].sidebar.mod.T["dark"])


def test_dialog_speichert(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "APPID_FILES", (tmp_path / "id",))
    d = settings.EinstellungenDialog()
    d.seg_fmt.set_value(1)
    d.drop_q.setCurrentText("Scharf")
    d.cb_partikel.setChecked(False)
    d.field.setText("XYZ-1")
    d.accept()
    assert settings.get("dezimal") is True and settings.get("anim_qualitaet") == "Scharf"
    assert settings.get("partikel") is False and settings.load_appid() == "XYZ-1"
    assert QSettings("lialkit", "app").value("anim_qualitaet") == "Scharf"
