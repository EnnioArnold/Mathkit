# PyInstaller-Spec für Mathkit (macOS .app und Windows-Ordner).
#   pyinstaller packaging/mathkit.spec --noconfirm
#
# Die Kits kommen als Quelltext nach <bundle>/kits, nicht ins PYZ: Sie legen gleichnamige
# Top-Level-Module (orb, seiten, …) an, die mathkit/kits.py pro Kit über sys.path tauscht.
# Weil PyInstaller sie so nicht analysiert, sammeln wir ihre Importe hier selbst ein.
import re
import sys
from importlib.util import find_spec
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).parent
KITS = ROOT / "kits"
LOCAL = {"dmatkit", "anakit", "lialkit", "dmatkit_qt", "anakit_qt", "lialkit_qt"}


def kit_imports():
    """Alle Module, die der Kit-Code importiert und die hier installiert sind."""
    local = LOCAL | {p.stem for p in KITS.glob("*/app/**/*.py")} | {p.name for p in KITS.glob("*/app/*/")}
    local |= {p.stem for p in KITS.glob("*/*.py")} | {p.name for p in KITS.glob("*/*/")}
    names = set()
    for py in KITS.glob("*/**/*.py"):
        for line in py.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", line)
            if not m:
                continue
            for name in (m.group(1),) if m.group(1) else m.group(2).split(","):
                name = name.strip().split(" ")[0]
                if name and not name.startswith(".") and name.split(".")[0] not in local:
                    names.add(name)
    found = set()
    for n in sorted(names):
        try:
            if find_spec(n) is not None:
                found.add(n)
        except (ImportError, ValueError):
            pass                            # optionale Pakete (manimgx, IPython) fehlen im Build
    return sorted(found)


hidden = kit_imports() + [
    "matplotlib.backends.backend_qtagg",
    "mpl_toolkits.mplot3d",
]

datas = [
    (str(src), str(Path("kits") / src.relative_to(KITS).parent))
    for src in KITS.glob("*/**/*")
    if src.is_file()
    and not any(part in {".git", "tests", "docs", "__pycache__"} for part in src.relative_to(KITS).parts)
    and src.suffix not in {".ipynb", ".pyc"}
]

datas.append((str(ROOT / "mathkit" / "assets" / "icon.png"), "mathkit/assets"))
datas += [(str(f), "mathkit/assets/fonts") for f in (ROOT / "mathkit" / "assets" / "fonts").iterdir()]
ICON = ROOT / "mathkit" / "assets" / ("icon.icns" if sys.platform == "darwin" else "icon.ico")

# manimgx rendert die Filme in einem Unterprozess (Mathkit -m manimgx, siehe __main__.py)
# und braucht seine Shader, Schriften und die Engine-Bibliothek: ganz mitnehmen.
binaries = []
if find_spec("manimgx") is not None:
    m_datas, m_bins, m_hidden = collect_all("manimgx")
    datas += m_datas
    binaries += m_bins
    hidden += m_hidden

a = Analysis(
    [str(ROOT / "mathkit" / "__main__.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hidden,
    excludes=sorted(LOCAL | {"orb", "partikel", "seiten", "start", "rechner", "tkinter"}),
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="Mathkit",
    console=False,
    icon=str(ICON),
    argv_emulation=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="Mathkit")

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="Mathkit.app",
        icon=str(ICON),
        bundle_identifier="ch.hslu.mathkit",
        info_plist={"NSHighResolutionCapable": True, "CFBundleShortVersionString": "0.1.0"},
    )
