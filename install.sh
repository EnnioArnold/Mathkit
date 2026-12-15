#!/usr/bin/env bash
# Mathkit aus dem Quelltext installieren (macOS/Linux): Kits, venv, alle Libraries.
#   curl -fsSL https://raw.githubusercontent.com/EnnioArnold/Mathkit/main/install.sh | bash
# manimgx für die Filme kommt standardmässig mit (Python 3.13+); MATHKIT_ANIM=0 lässt es weg.
set -euo pipefail

DIR="${MATHKIT_DIR:-$HOME/Mathkit}"
command -v git >/dev/null || { echo "git fehlt"; exit 1; }
PY="$(command -v python3.13 || command -v python3 || true)"
[ -n "$PY" ] || { echo "Python 3.10+ fehlt (https://www.python.org/downloads/)"; exit 1; }
"$PY" -c 'import sys; sys.exit(sys.version_info < (3, 10))' || { echo "Python 3.10+ nötig"; exit 1; }

if [ -d "$DIR/.git" ]; then
  git -C "$DIR" pull --ff-only
  git -C "$DIR" submodule update --init --recursive
else
  git clone --recurse-submodules https://github.com/EnnioArnold/Mathkit.git "$DIR"
fi

"$PY" -m venv "$DIR/.venv"
"$DIR/.venv/bin/python" -m pip install --upgrade pip -q
# [anim] bringt manimgx für die Filme mit; MATHKIT_ANIM=0 lässt es weg.
EXTRA="[anim]"; [ "${MATHKIT_ANIM:-1}" = 0 ] && EXTRA=""
"$DIR/.venv/bin/python" -m pip install -q -e "$DIR$EXTRA"

echo
echo "Fertig. Starten mit:  $DIR/.venv/bin/mathkit"
