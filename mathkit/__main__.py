"""python -m mathkit  — öffnet die Fächerwahl.

Im gebündelten Programm gibt es kein separates python: Die Kits rendern Filme mit
`sys.executable -m manimgx render …`, und das landet hier. Diese Aufrufe leiten wir an
das Modul weiter, statt das Fenster ein zweites Mal zu öffnen.
"""
import os
import sys

if getattr(sys, "frozen", False) and sys.argv[1:2] == ["-m"] and len(sys.argv) > 2:
    import runpy
    # PyInstaller wertet PYTHONPATH nicht aus; die Kits setzen ihn für die Szenen-Skripte.
    sys.path[:0] = [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p]
    sys.path.insert(0, os.getcwd())
    module, sys.argv = sys.argv[2], [sys.argv[2]] + sys.argv[3:]
    runpy.run_module(module, run_name="__main__", alter_sys=True)
    sys.exit(0)

from mathkit.launcher import main

main()
