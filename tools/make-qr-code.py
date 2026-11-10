"""
Erzeugt den reinen QR-Code der Seite als Einzeldatei (ohne Poster, ohne Beiwerk):

    assets/qr-code.png   984 x 984 px, schwarz auf weiss, mit Ruhezone
    assets/qr-code.svg   Vektor, verlustfrei skalierbar (Druck, Roll-up, Word, Illustrator)

Die Ruhezone (4 Module) ist im Bild enthalten und muss beim Einsetzen frei bleiben.
Fehlerkorrektur Stufe Q (25 %). Die Modulgroesse ist ganzzahlig (24 px), das fertige
Bild darf nicht mit krummem Faktor skaliert werden. Der SVG-Code skaliert beliebig.

Benoetigt: pip install qrcode pillow
Aufruf:    python tools/make-qr-code.py
"""

from pathlib import Path

import qrcode
from PIL import Image

URL = "https://lethe-bremen.github.io/LED.11IGN.A60/"

ROOT = Path(__file__).resolve().parent.parent
PNG = ROOT / "assets" / "qr-code.png"
SVG = ROOT / "assets" / "qr-code.svg"

BOX = 24       # Pixel pro Modul im PNG
BORDER = 4     # Ruhezone in Modulen (Norm)

qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=BORDER, box_size=BOX)
qr.add_data(URL)
qr.make(fit=True)

# PNG: reines Schwarz/Weiss ohne Glaettung
img = qr.make_image(fill_color="black", back_color="white").convert("L")
img.save(PNG, optimize=True)

# SVG: eine einzige Pfadfolge, waagerechte Modulreihen zusammengefasst
matrix = qr.get_matrix()          # enthaelt die Ruhezone
n = len(matrix)
runs = []
for y, row in enumerate(matrix):
    x = 0
    while x < n:
        if row[x]:
            start = x
            while x < n and row[x]:
                x += 1
            runs.append(f"M{start} {y}h{x - start}v1h-{x - start}z")
        else:
            x += 1
SVG.write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" width="{n * 10}" height="{n * 10}" '
    f'shape-rendering="crispEdges">\n'
    f'<title>QR code: {URL}</title>\n'
    f'<rect width="{n}" height="{n}" fill="#fff"/>\n'
    f'<path fill="#000" d="{"".join(runs)}"/>\n'
    f"</svg>\n",
    encoding="utf-8",
)

print(f"{qr.modules_count} Module (Version {qr.version}) + {BORDER} Ruhezone = {n} x {n}")
print(f"{PNG}  ({Image.open(PNG).size[0]} px, {PNG.stat().st_size / 1024:.0f} KB)")
print(f"{SVG}  ({SVG.stat().st_size / 1024:.1f} KB)")
