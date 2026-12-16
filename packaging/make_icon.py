"""Zeichnet das App-Icon: python packaging/make_icon.py → mathkit/assets/icon.{png,icns,ico}.

Parabel mit Tangente auf Häuschenpapier, darunter die HSLU-Buchstaben.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QByteArray, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPainterPath, QPen
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "mathkit" / "assets"

# Die vier Buchstaben aus dem offiziellen HSLU-Logo (Marke der Hochschule Luzern)
HSLU = (
        "M17.7,0.6v11.9H8.3V0.6H0v31h8.3v-12h9.4v12h8.3v-31H17.7z M39.7,32c7.2,0,11.5-3.7,11.5-9."
        "7c0-4.3-1.9-6.9-6.7-8.9 l-4.2-1.8c-2-0.9-2.7-1.5-2.7-2.6c0-1.4,1.4-2.3,3.5-2.3c3.3,0,6,1"
        ".6,6.8,1.6c0.2,0,0.4,0,0.6-0.2c0.2-0.1,0.3-0.3,0.3-0.5l1.9-5.3 c-3-1.6-6.4-2.4-9.8-2.4c-"
        "6.9,0-11.4,3.7-11.4,9.1c0,4.2,1.9,7,6.2,8.9l4.9,2.2c1.6,0.7,2.3,1.5,2.3,2.6c0,1.7-1.2,2."
        "5-3.7,2.5 c-3.8,0-7.1-1.7-7.8-1.7c-0.2,0-0.5,0.1-0.6,0.2c-0.2,0.1-0.3,0.3-0.4,0.5l-1.5,5"
        ".5C32.5,31.3,36.1,32,39.7,32z M75.2,31.5v-6 c0-0.8-0.3-1.1-1.1-1.1H63.6V0.6h-8.3v31H75.2"
        "z M89.8,32c8.6,0,12.9-4.5,12.9-13.6V0.6h-8.3v17.2c0,5.1-1.3,7-4.6,7s-4.6-1.9-4.6-7 V0.6h"
        "-8.3v17.9C76.8,27.5,81.1,32.1,89.8,32L89.8,32z"
)


def draw(n: int = 1024) -> QImage:
    img = QImage(n, n, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(n / 1024, n / 1024)

    def line(pts, color, width):
        path = QPainterPath(QPointF(*pts[0]))
        for pt in pts[1:]:
            path.lineTo(*pt)
        p.strokePath(path, QPen(QColor(color), width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))

    # macOS-Raster: Kachel 824 px mit 100 px Rand, Radius 185
    tile = QPainterPath()
    tile.addRoundedRect(QRectF(100, 100, 824, 824), 185, 185)
    p.fillPath(tile, QColor("#ffffff"))
    p.setClipPath(tile)

    for v in range(184, 920, 82):                                   # Häuschen
        line([(v, 100), (v, 924)], "#d5e2e7", 5)
        line([(100, v), (924, v)], "#d5e2e7", 5)
    line([(210, 610), (850, 610)], "#355e6f", 14)                   # Achsen
    line([(266, 150), (266, 650)], "#355e6f", 14)
    line([(x, 230 + 330 * ((x - 560) / 300) ** 2) for x in range(300, 830, 5)], "#111111", 26)
    line([(400, 230), (720, 230)], "#d9381e", 16)                   # Tangente
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#d9381e"))
    p.drawEllipse(QPointF(560, 230), 30, 30)

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 103 32.4"><path d="{HSLU}"/></svg>'
    QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(252, 700, 520, 520 * 32.4 / 103))
    p.end()
    return img


def main():
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    sys.path.insert(0, str(ROOT))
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
