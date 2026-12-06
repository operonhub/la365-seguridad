"""Genera las versiones del logo para el kit de marca (carpeta brand/logos/).

- logo-color.svg / .png        el escudo dorado original
- logo-negro / blanco / dorado  versiones de un solo color (para fondos planos, sellos, bordados, grabados)
- logo-horizontal-*.png         escudo + nombre, para fondo oscuro y claro

Las versiones de un color se arman con una máscara sobre las mismas formas del logo original:
borde lleno → canal calado → cara llena → letras, águila y placa caladas.
Uso: python brand/make_logos.py   (necesita Edge o Chrome para los PNG)
"""
from pathlib import Path
import re, subprocess, sys, shutil, os

here = Path(__file__).parent
root = here.parent
out = here / "logos"
out.mkdir(exist_ok=True)
src = (root / "assets" / "logo-la365.svg").read_text(encoding="utf-8")

paths = re.findall(r'<path[^>]*?d="([^"]+)"', src)
SHIELD, LA, SP, EAGLE, PLATE, DIGITS = paths[1], paths[9], paths[10], paths[11], paths[13], paths[15]
RIVETS = re.findall(r'<g transform="translate\(([\d.]+) ([\d.]+)\)"><circle r="13"', src)
T = lambda sc, ty: f'translate(370 {ty}) scale({sc}) translate(-370 -372)'

def mono(color, name):
    rivets = "".join(f'<circle cx="{x}" cy="{y}" r="6.5" fill="#000"/>' for x, y in RIVETS)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="24 -6 692 752" role="img" aria-label="L&amp;A 365 Seguridad Privada">
<title>L&amp;A 365 Seguridad Privada</title>
<defs>
<clipPath id="eagleCut"><rect x="0" y="0" width="740" height="556"/></clipPath>
<mask id="m" maskUnits="userSpaceOnUse" x="0" y="-20" width="760" height="790">
<path d="{SHIELD}" fill="#fff"/>
<path d="{SHIELD}" transform="{T(.9, 380)}" fill="#000"/>
<path d="{SHIELD}" transform="{T(.84, 386)}" fill="#fff"/>
{rivets}
<path d="{LA}" fill="#000"/><path d="{SP}" fill="#000"/>
<g clip-path="url(#eagleCut)"><path d="{EAGLE}" fill="#000" fill-rule="evenodd"/></g>
<path d="{PLATE}" fill="#000"/>
<path d="{PLATE}" transform="translate(370 644) scale(.92 .8) translate(-370 -644)" fill="#fff"/>
<path d="{DIGITS}" fill="#000"/>
</mask>
</defs>
<rect x="0" y="-20" width="760" height="790" fill="{color}" mask="url(#m)"/>
</svg>
'''
    (out / f"{name}.svg").write_text(svg, encoding="utf-8")

shutil.copy2(root / "assets" / "logo-la365.svg", out / "logo-color.svg")
mono("#0b0b0c", "logo-negro")
mono("#ffffff", "logo-blanco")
mono("#c9a14a", "logo-dorado")

# ---------- PNG con fondo transparente ----------
def browser():
    for c in [os.environ.get("CHROME", ""), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe", "google-chrome", "chromium"]:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("No encontré Edge ni Chrome (definí CHROME).")

def png(html, name, w, h):
    # Cada captura usa su propia página temporal y su propio perfil. En Windows, msedge.exe devuelve el control
    # antes de guardar la imagen, así que se espera a que el archivo exista y deje de crecer.
    import tempfile, time
    page = here / f"_tmp-{name}.html"
    page.write_text(html, encoding="utf-8")
    prof = tempfile.mkdtemp(prefix="la365-shot-")
    dest = out / (name + ".png")
    dest.unlink(missing_ok=True)
    subprocess.run([browser(), "--headless=new", f"--user-data-dir={prof}", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--default-background-color=00000000", "--virtual-time-budget=5000",
                    f"--window-size={w},{h}", f"--screenshot={dest}", page.resolve().as_uri()],
                   check=True, capture_output=True)
    last, t0 = -1, time.time()
    while time.time() - t0 < 40:
        size = dest.stat().st_size if dest.exists() else -1
        if size > 0 and size == last:
            break
        last = size; time.sleep(.6)
    else:
        sys.exit(f"No se generó {dest.name}")
    page.unlink()
    shutil.rmtree(prof, ignore_errors=True)

base = "<!doctype html><html><head><meta charset='utf-8'><style>*{margin:0}html,body{background:transparent;overflow:hidden}</style>"
for n in ["logo-color", "logo-negro", "logo-blanco", "logo-dorado"]:
    png(f"{base}</head><body><img src='logos/{n}.svg' width='1000' height='1087' style='display:block'></body></html>", n, 1000, 1087)

fonts = "<link href='https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,300..900&family=IBM+Plex+Mono:wght@500&display=block' rel='stylesheet'>"
for variant, ink, sub in [("oscuro", "#ece6d8", "#d8ab45"), ("claro", "#0b0b0c", "#8a6418")]:
    png(f"""{base}{fonts}<style>
body{{width:1600px;height:480px;display:flex;align-items:center;gap:44px;padding:0 50px;box-sizing:border-box}}
img{{height:400px}} b{{display:block;font:900 168px/1 Archivo,sans-serif;font-stretch:125%;font-variation-settings:'wdth' 125;letter-spacing:-.02em;color:{ink}}}
i{{display:block;font:500 40px/1 'IBM Plex Mono',monospace;font-style:normal;letter-spacing:.2em;text-transform:uppercase;color:{sub};margin-top:26px}}
</style></head><body><img src='logos/logo-color.svg'><div><b>L&amp;A 365</b><i>Seguridad privada</i></div></body></html>""",
        f"logo-horizontal-fondo-{variant}", 1600, 480)

# ---------- Aplicaciones: foto de perfil para redes/WhatsApp e imagen para compartir ----------
apps = here / "aplicaciones"; apps.mkdir(exist_ok=True)
out_logos = out
out = apps
png(f"""{base}</head><body style='width:1080px;height:1080px;background:#0b0b0c;display:grid;place-items:center'>
<img src='logos/logo-color.svg' style='height:800px'></body></html>""", "foto-perfil-1080", 1080, 1080)
shutil.copy2(root / "assets" / "og.jpg", apps / "imagen-para-compartir.jpg")
shutil.copy2(root / "assets" / "guardia-planta.jpg", apps / "foto-fondo.jpg")  # fondo del ejemplo "logo blanco"

# ---------- Zip descargable: la página del kit + logos + aplicaciones (sin este script) ----------
import zipfile
zpath = here / "kit-de-marca-la365.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(here.rglob("*")):
        if f.is_file() and f.name not in ("make_logos.py", zpath.name):
            z.write(f, "kit-de-marca-la365/" + f.relative_to(here).as_posix())
print("logos listos en", out_logos, "· aplicaciones en", apps, "· zip en", zpath)
