# Mathkit aus dem Quelltext installieren (Windows): Kits, venv, alle Libraries.
#   irm https://raw.githubusercontent.com/EnnioArnold/Mathkit/main/install.ps1 | iex
# manimgx für die Filme kommt standardmässig mit (Python 3.13+); $env:MATHKIT_ANIM = "0" lässt es weg.
$ErrorActionPreference = "Stop"

$Dir = if ($env:MATHKIT_DIR) { $env:MATHKIT_DIR } else { Join-Path $HOME "Mathkit" }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "git fehlt (https://git-scm.com/download/win)" }
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw "Python 3.10+ fehlt (https://www.python.org/downloads/)" }
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))"
if ($LASTEXITCODE -ne 0) { throw "Python 3.10+ nötig" }

if (Test-Path (Join-Path $Dir ".git")) {
    git -C $Dir pull --ff-only
    git -C $Dir submodule update --init --recursive
} else {
    git clone --recurse-submodules https://github.com/EnnioArnold/Mathkit.git $Dir
}

py -3 -m venv (Join-Path $Dir ".venv")
$Py = Join-Path $Dir ".venv\Scripts\python.exe"
& $Py -m pip install --upgrade pip -q
# [anim] bringt manimgx für die Filme mit; MATHKIT_ANIM=0 lässt es weg.
$Target = if ($env:MATHKIT_ANIM -eq "0") { $Dir } else { "$Dir[anim]" }
& $Py -m pip install -q -e $Target

Write-Host ""
Write-Host "Fertig. Starten mit:  $Dir\.venv\Scripts\mathkit.exe"
