"""Die drei Kits: Verzeichnis, Metadaten und das Laden ihrer Qt-Fenster in einen Prozess.

dmatkit und lialkit legen ihre App-Module (orb, partikel, seiten, start, …) als
Top-Level-Module auf sys.path. Im selben Prozess würden sie sich überschreiben.
Darum merkt sich `activate` pro Kit, welche dieser Module ihm gehören, und setzt
sie beim Wechsel zurück in sys.modules. Die Kit-Repos bleiben unverändert.
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

# Im PyInstaller-Bundle liegen die Kits unter sys._MEIPASS/kits.
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
KITS_DIR = ROOT / "kits"

# Top-Level-Namen, die mehr als ein Kit aus seinem app/-Ordner importiert.
SHARED = ("orb", "partikel", "seiten", "start", "rechner")


@dataclass(frozen=True)
class Kit:
    key: str          # Paketname, zugleich Ordner unter kits/
    fach: str
    modul: str
    wochen: str
    text: str

    @property
    def app_dir(self) -> Path:
        return KITS_DIR / self.key / "app"


KITS = (
    Kit("anakit", "Analysis", "ANA-G", "SW 1–13",
        "Grenzwerte, Ableiten, Kurvendiskussion, Integrale und Numerik."),
    Kit("dmatkit", "Diskrete Mathematik", "DMAT-ALGO", "SW 1–12",
        "Logik, Beweise, Induktion, Zähltechniken, Relationen und Graphen."),
    Kit("lialkit", "Lineare Algebra", "LIAL", "SW 1–12",
        "Gauss, Determinanten, Abbildungen, Regression, Eigenwerte und SVD."),
)

_owned: dict[str, dict[str, ModuleType]] = {}   # Kit -> seine SHARED-Module
_loaded: dict[str, ModuleType] = {}             # Kit -> sein *_qt-Modul
_active: str | None = None


def _is_shared(name: str) -> bool:
    return any(name == s or name.startswith(s + ".") for s in SHARED)


def _take_shared() -> dict[str, ModuleType]:
    return {n: sys.modules.pop(n) for n in [n for n in sys.modules if _is_shared(n)]}


def activate(kit: Kit) -> ModuleType:
    """Macht `kit` zum aktiven Kit und gibt sein Qt-Modul zurück (importiert beim ersten Mal)."""
    if str(KITS_DIR) not in sys.path:
        sys.path.insert(0, str(KITS_DIR))
    global _active
    # Das bisher aktive Kit nimmt seine Module mit (auch die erst später nachgeladenen);
    # Importe in Funktionen (`from seiten.x import …`) finden so die Module des sichtbaren Kits.
    taken = _take_shared()
    if _active is not None:
        _owned[_active].update(taken)
    # Nur der eigene app/-Ordner bleibt auf sys.path: lialkits `seiten` ist ein
    # Namespace-Paket und verlöre sonst gegen dmatkits reguläres `seiten`.
    dirs = {str(k.app_dir) for k in KITS}
    sys.path[:] = [p for p in sys.path if p not in dirs]
    sys.path.insert(0, str(kit.app_dir))
    _active = kit.key
    if kit.key in _loaded:
        sys.modules.update(_owned[kit.key])
        return _loaded[kit.key]
    mod = importlib.import_module(f"{kit.key}.app.{kit.key}_qt")
    _owned[kit.key] = {n: m for n, m in sys.modules.items() if _is_shared(n)}
    _loaded[kit.key] = mod
    return mod


def create_window(kit: Kit):
    """Baut das Hauptfenster eines Kits wie dessen create_app/main, nur ohne eigene QApplication."""
    mod = activate(kit)
    design = getattr(mod, "ds", None) or getattr(mod, "D", None)
    if design is not None and hasattr(design, "register_qt_fonts"):
        design.register_qt_fonts()
    mod.FONTS = mod.Fonts()
    if hasattr(mod, "setup_math_sizes"):
        mod.setup_math_sizes()
    window = mod.MainWindow()
    if hasattr(mod, "_prewarm_matplotlib"):
        threading.Thread(target=mod._prewarm_matplotlib, daemon=True).start()
    return window


def load_orb_class():
    """ThinkingOrb aus dmatkit/app/orb.py, unter eigenem Namen geladen (kollidiert nicht mit `orb`)."""
    spec = importlib.util.spec_from_file_location("mathkit_orb", KITS_DIR / "dmatkit" / "app" / "orb.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ThinkingOrb
