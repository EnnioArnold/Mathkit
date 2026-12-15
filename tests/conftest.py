"""Tests dürfen die echten Einstellungen nicht anfassen.

QSettings(org, app) schreibt immer ins native Format (macOS: ~/Library/Preferences), auch in
den Kits. Deshalb ersetzen wir QSettings, bevor irgendein Modul es importiert, durch eine
Variante, die (org, app) in INI-Dateien in einem Temp-Ordner umleitet.
"""

import tempfile

import PySide6.QtCore as QtCore

_Real = QtCore.QSettings
_Real.setPath(_Real.IniFormat, _Real.UserScope, tempfile.mkdtemp(prefix="mathkit-test-"))


class _TempSettings(_Real):
    def __init__(self, *args, **kwargs):
        if len(args) == 2 and all(isinstance(a, str) for a in args) and not kwargs:
            super().__init__(_Real.IniFormat, _Real.UserScope, *args)
        else:
            super().__init__(*args, **kwargs)


QtCore.QSettings = _TempSettings
