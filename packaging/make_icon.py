"""Zeichnet das App-Icon: python packaging/make_icon.py → mathkit/assets/icon.{png,icns,ico}.

Orange Kachel (Replicate-Akzent) mit hellem Orb, darin ein Integralzeichen;
drei Punkte auf der Umlaufbahn stehen für die drei Fächer.
"""
import math
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QFont, QGuiApplication, QImage, QLinearGradient, QPainter,
                           QPainterPath, QPen, QRadialGradient)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "mathkit" / "assets"


def draw(n: int = 1024) -> QImage:
    img = QImage(n, n, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    s = n / 1024
    # macOS-Raster: Kachel 824 px mit 100 px Rand, Radius ~185
    tile = QRectF(100 * s, 100 * s, 824 * s, 824 * s)
    path = QPainterPath()
    path.addRoundedRect(tile, 185 * s, 185 * s)
    bg = QLinearGradient(tile.topLeft(), tile.bottomRight())
    bg.setColorAt(0, QColor("#ff6a2b"))
    bg.setColorAt(1, QColor("#c01f00"))
    p.fillPath(path, bg)
    p.setClipPath(path)

    c = QPointF(512 * s, 512 * s)
    # Umlaufbahn (Ellipse, gekippt) mit drei Punkten
    p.save()
    p.translate(c)
    p.rotate(-24)
    orbit = QRectF(-330 * s, -120 * s, 660 * s, 240 * s)
    p.setPen(QPen(QColor(255, 255, 255, 120), 10 * s))
    p.setBrush(Qt.NoBrush)
    p.drawEllipse(orbit)
    def on_orbit(deg):          # Punkt auf der Bahn, Winkel wie bei drawArc (gegen den Uhrzeiger)
        r = math.radians(deg)
        return QPointF(330 * s * math.cos(r), -120 * s * math.sin(r))

    def dot(pt):
        p.setPen(QPen(QColor("#c01f00"), 6 * s))
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(pt, 30 * s, 30 * s)

    dot(on_orbit(150))          # hinter der Kugel
    p.restore()

    # Orb: cremefarbene Kugel mit Licht oben links
    R = 240 * s
    g = QRadialGradient(c + QPointF(-80 * s, -90 * s), R * 1.35)
    g.setColorAt(0, QColor("#ffffff"))
    g.setColorAt(0.55, QColor("#f9f7f3"))
    g.setColorAt(1, QColor("#e3dccd"))
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawEllipse(c, R, R)

    # Vorderer Bogen der Bahn über der Kugel, damit sie sie umrundet
    p.save()
    p.translate(c)
    p.rotate(-24)
    p.setPen(QPen(QColor(255, 255, 255, 230), 10 * s))
    p.drawArc(orbit, 180 * 16, 180 * 16)
    dot(on_orbit(295))          # vor der Kugel
    dot(on_orbit(335))
    p.restore()

    # Integralzeichen in der Kugel
    f = QFont("Bricolage Grotesque")
    f.setPixelSize(int(400 * s))
    f.setWeight(QFont.Bold)
    p.setFont(f)
    p.setPen(QColor("#ea2804"))
    p.drawText(QRectF(c.x() - R, c.y() - R - 18 * s, 2 * R, 2 * R), Qt.AlignCenter, "∫")
    p.end()
    return img


def main():
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    sys.path.insert(0, str(ROOT))
    from PySide6.QtGui import QFontDatabase
    for ttf in (ROOT / "kits" / "dmatkit" / "assets" / "fonts").glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(ttf))
    OUT.mkdir(parents=True, exist_ok=True)
    img = draw()
    img.save(str(OUT / "icon.png"))
    from PIL import Image
    Image.open(OUT / "icon.png").save(OUT / "icon.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    if sys.platform == "darwin":
        with tempfile.TemporaryDirectory() as tmp:
            iset = Path(tmp) / "icon.iconset"
            iset.mkdir()
            for size in (16, 32, 128, 256, 512):
                for k, suf in ((1, ""), (2, "@2x")):
                    draw(size * k).save(str(iset / f"icon_{size}x{size}{suf}.png"))
            subprocess.run(["iconutil", "-c", "icns", str(iset), "-o", str(OUT / "icon.icns")], check=True)
    del app


if __name__ == "__main__":
    main()
