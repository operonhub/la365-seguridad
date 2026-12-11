"""Genera el brochure de L&A 365 en PDF (A4, 6 páginas) a partir de brochure.html.

    python brochure/make_brochure.py            # brochure-la365.pdf
    python brochure/make_brochure.py --preview  # además, una imagen PNG por página en brochure/preview/

Pasos:
1. Arma los dos QR (WhatsApp y web) como SVG con `segno` y los inserta en la plantilla.
2. Imprime la página con Edge/Chrome sin ventana (--print-to-pdf). El tamaño A4 y los márgenes
   salen del @page del HTML, y los enlaces (teléfono, mail, QR) quedan clickeables en el PDF.
3. Con --preview, convierte cada página del PDF a PNG con PyMuPDF para revisarla.

Necesita: pip install segno (y pymupdf para --preview).
Los datos de contacto se editan en brochure.html; el número de WhatsApp, acá abajo.
"""
from pathlib import Path
from urllib.parse import quote
import os, shutil, subprocess, sys, tempfile, time

import segno

WA_NUMBER = "5491128464110"
# Mensaje corto a propósito: cuanto más largo, más denso el QR y más difícil de escanear impreso.
WA_TEXT = "Hola, vi el brochure. Quiero pedir una evaluación."
WEB_URL = "https://la365seguridad.com"

here = Path(__file__).parent
out_pdf = here / "brochure-la365.pdf"


def browser():
    for c in [os.environ.get("CHROME", ""),
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "chromium"]:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("No encontré Edge ni Chrome: definí la variable CHROME con la ruta del navegador.")


def qr_svg(data):
    # Módulos oscuros sobre el fondo hueso de la tarjeta; sin borde porque el padding lo da el CSS.
    return segno.make(data, error="m").svg_inline(dark="#0b0b0c", light=None, border=0, omitsize=True)


wa_url = f"https://wa.me/{WA_NUMBER}?text={quote(WA_TEXT)}"
html = (here / "brochure.html").read_text(encoding="utf-8")
html = html.replace("{{QR_WA}}", qr_svg(wa_url)).replace("{{QR_WEB}}", qr_svg(WEB_URL)).replace("{{WA_URL}}", wa_url)
page = here / "_render.html"
page.write_text(html, encoding="utf-8")

# En Windows, msedge.exe puede devolver el control antes de terminar de escribir el archivo:
# perfil temporal propio y se espera a que el PDF exista y deje de crecer.
prof = tempfile.mkdtemp(prefix="la365-pdf-")
out_pdf.unlink(missing_ok=True)
subprocess.run([browser(), "--headless=new", f"--user-data-dir={prof}", "--disable-gpu",
                "--no-pdf-header-footer", "--virtual-time-budget=8000", "--run-all-compositor-stages-before-draw",
                f"--print-to-pdf={out_pdf}", page.resolve().as_uri()], check=True, capture_output=True)
last, t0 = -1, time.time()
while time.time() - t0 < 60:
    size = out_pdf.stat().st_size if out_pdf.exists() else -1
    if size > 0 and size == last:
        break
    last = size
    time.sleep(.8)
else:
    sys.exit("No se generó el PDF.")
page.unlink()
shutil.rmtree(prof, ignore_errors=True)

if "--preview" in sys.argv:
    import fitz
    prev = here / "preview"
    prev.mkdir(exist_ok=True)
    doc = fitz.open(out_pdf)
    for i, pg in enumerate(doc, 1):
        pg.get_pixmap(dpi=110).save(prev / f"pagina-{i}.png")
    print(f"{doc.page_count} páginas · vistas previas en {prev}")

print(f"PDF listo: {out_pdf} ({out_pdf.stat().st_size / 1024:.0f} KB)")
