# mathkit

Ein Fenster für die drei Mathe-Kits aus dem ersten HSLU-Semester. Zuerst
wählst du das Fach, dann läuft das Kit eingebettet im selben Fenster.
Über »← Fächer« (oder Ctrl+0) kommst du zurück.

Links führt eine Seitenleiste wie ein Inhaltsverzeichnis durch das Fach: vorne die
Semesterwochen, daneben die Themen; offen ist das Thema der aktuellen Seite. Die Suche
oben (Ctrl+K, auf dem Mac ⌘K) findet Seiten und Themen, Enter öffnet den ersten Treffer. Hell/Dunkel und die Einstellungen
(Zahlenformat, Animation, Effekte, Wolfram-AppID; Ctrl+,) liegen auf der Startseite und
gelten für alle drei Fächer.

| Fach | Kit |
|---|---|
| Analysis | [Analysiskit](https://github.com/EnnioArnold/Analysiskit) (`anakit`) |
| Diskrete Mathematik | [Dmatkit](https://github.com/EnnioArnold/Dmatkit) (`dmatkit`) |
| Lineare Algebra | [Lialkit](https://github.com/EnnioArnold/Lialkit) (`lialkit`) |

![Fächerwahl](docs/startseite.png)

## Herunterladen

Unter [Releases](https://github.com/EnnioArnold/Mathkit/releases) liegt das
fertige Programm. Python, alle drei Kits und alle Libraries sind schon drin.

- **macOS (Apple Silicon):** `Mathkit-macOS.dmg` öffnen und Mathkit auf den
  Ordner »Programme« daneben ziehen. Die App ist nicht signiert: Beim ersten
  Start einen Rechtsklick auf Mathkit machen und »Öffnen« wählen.
- **Windows:** `Mathkit-Setup.exe` doppelklicken und durchklicken. Admin-Rechte
  braucht es nicht. Danach steht Mathkit im Startmenü, auf Wunsch auch auf dem
  Desktop, und lässt sich über »Apps« wieder deinstallieren. SmartScreen fragt
  beim ersten Start nach: »Weitere Informationen«, dann »Trotzdem ausführen«.
  Ohne Installation geht es auch: `Mathkit-Windows.zip` entpacken und
  `Mathkit\Mathkit.exe` starten.

Die Animationen (manimgx) sind im Download enthalten.

## Aus dem Quelltext installieren

Nötig sind git und Python 3.10 oder neuer. Das Skript klont Mathkit mit den
drei Kits nach `~/Mathkit`, legt ein venv an und installiert alle Libraries.

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/EnnioArnold/Mathkit/main/install.sh | bash
~/Mathkit/.venv/bin/mathkit
```

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/EnnioArnold/Mathkit/main/install.ps1 | iex
~\Mathkit\.venv\Scripts\mathkit.exe
```

manimgx für die Animationen wird mitinstalliert (Python 3.13+). Mit
`MATHKIT_ANIM=0` (PowerShell: `$env:MATHKIT_ANIM = "0"`) bleibt es weg.

Von Hand geht es so:

```bash
git clone --recurse-submodules https://github.com/EnnioArnold/Mathkit.git
cd Mathkit
python3 -m venv .venv && .venv/bin/pip install -e .
.venv/bin/python -m mathkit
```

## Kits aktualisieren

Die Kits sind Git-Submodule unter `kits/`. Die neuesten Stände holst du so:

```bash
git submodule update --remote
git commit -am "chore: update kits"
```

## Aufbau

```
mathkit/launcher.py   Fächerwahl, Ladeanzeige (Orb aus dmatkit), Kit-Seite mit Kopfleiste
mathkit/kits.py       Kit-Liste; lädt die Kit-Fenster in einen Prozess
mathkit/home.py       Startseite mit Hell/Dunkel und Einstellungen
mathkit/sidebar.py    einheitliche Seitenleiste aus dem NAV des Kits
mathkit/settings.py   gemeinsame Einstellungen, schreibt in alle drei Kits
mathkit/theme.py      Design-Tokens hell/dunkel (siehe docs/DESIGN.md)
kits/                 anakit, dmatkit, lialkit als Submodule
packaging/            PyInstaller-Spec für .app und .exe
.github/workflows/    Tests, Bundles für macOS und Windows, Release bei Tag v*
```

dmatkit und lialkit importieren gleichnamige App-Module (`orb`, `seiten`, …).
`kits.activate` merkt sich pro Kit, welche Module ihm gehören, und setzt sie
beim Wechsel zurück in `sys.modules`. Die Kit-Repos bleiben dadurch unverändert.

## Release bauen

```bash
git tag v0.1.0 && git push origin v0.1.0
```

Der Workflow baut auf macOS und Windows, startet jedes Bundle mit
`--selftest` (lädt alle drei Kits) und hängt `.dmg` und `.zip` ans Release.

Lokal geht der Build so:

```bash
pip install -e ".[build]"
pyinstaller packaging/mathkit.spec --noconfirm
dist/Mathkit.app/Contents/MacOS/Mathkit --selftest
```

## Design

Der Look folgt dem [Replicate DESIGN.md](https://getdesign.md/replicate/design-md):
Creme-Flächen, Tinte, Orange nur als Akzent. Statt der kommerziellen Schriften
kommen die freien aus dmatkit zum Einsatz. Details stehen in [docs/DESIGN.md](docs/DESIGN.md).
