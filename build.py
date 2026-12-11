"""Arma la página para publicar.

- index.html: copia de src/index.src.html con:
    · el SVG del logo insertado donde está <!--LOGO-->
    · la fuente manuscrita (Caveat) recortada a las letras que hay entre <!--HAND--> y <!--/HAND-->
    · la metadata de buscadores y redes (robots, Open Graph, datos estructurados) en <!--SEO-->
- dist/: carpeta lista para subir, solo con los archivos que la página usa de verdad,
  más caché y cabeceras de seguridad (_headers para Netlify, vercel.json para Vercel)
  y robots.txt / sitemap.xml. vercel.json se escribe en la raíz (Vercel publica dist/ sin build).

Uso:
    python build.py         arma index.html y dist/
    python build.py --og    además regenera assets/og.jpg y los íconos (usa Edge o Chrome sin ventana)

MODO VISTA PREVIA vs PRODUCCIÓN
    Mientras SITE_URL esté vacío, el sitio es una vista previa: lleva noindex (Google no lo indexa)
    y no tiene canonical ni sitemap. Cuando el cliente confirme el dominio oficial, se completa
    SITE_URL (ej. "https://la365seguridad.com"), se vuelve a correr build.py y queda indexable.
"""
from pathlib import Path
from datetime import date
import re, shutil, html, json, sys, os, subprocess
from urllib.parse import quote

# ---------------- Configuración ----------------
SITE_URL = "https://la365seguridad.com"  # dominio oficial (comprado en Vercel el 2026-12-11). Vacío = vista previa (noindex).
PREVIEW_URL = "https://la365-seguridad.vercel.app"  # URL de vista previa (Vercel): base de las imágenes para redes

# Datos del negocio: una sola fuente para los datos estructurados. Todo lo que figura acá
# también se ve en la página. Fuentes verificadas el 2026-12-03:
#   · Razón social, CUIT y habilitación: Boletín Oficial CABA, Disposición 223/DGSPCB/26 (14/07/2026),
#     y el listado "Empresas Habilitadas" de la Dirección General de Seguridad Privada (vigencia 13/07/2028).
#   · Teléfono (24 h), email e Instagram: confirmados por el cliente el 2026-12-11. Cubre solo CABA.
BUSINESS = {
    "name": "L&A 365 Seguridad Privada",
    "legalName": "L&A 365 S.R.L.",
    "taxID": "30-71904442-1",
    "telephone": ["+54 11 2846-4110"],
    "email": "lyaseguridadventas@gmail.com",
    "instagram": "https://www.instagram.com/seguridadprivada_lya/",
    "area": "Ciudad Autónoma de Buenos Aires",
    "services": ["Seguridad física", "Control de accesos", "Consorcios y edificios",
                 "Plantas industriales y depósitos", "Eventos y servicios especiales",
                 "Rondas preventivas y supervisión"],
}

root = Path(__file__).parent
assets = root / "assets"


# ---------------- Imagen para redes e íconos (opcional: --og) ----------------
def browser():
    for c in [os.environ.get("CHROME", ""),
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "chromium"]:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("No encontré Edge ni Chrome: definí la variable CHROME con la ruta del navegador.")

def shot(page, out, w, h, wait=6000):
    subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--virtual-time-budget={wait}", f"--window-size={w},{h}", f"--screenshot={out}",
                    (root / "src" / page).resolve().as_uri()], check=True, capture_output=True)

def render_images():
    from PIL import Image
    tmp = root / "src" / "_shot.png"
    shot("og.html", tmp, 1200, 630)
    Image.open(tmp).convert("RGB").save(assets / "og.jpg", quality=84, optimize=True, progressive=True)
    shot("icon.html", tmp, 512, 512, 3000)
    ico = Image.open(tmp).convert("RGB")
    ico.resize((180, 180), Image.LANCZOS).save(assets / "icon-180.png", optimize=True)
    ico.resize((32, 32), Image.LANCZOS).save(assets / "icon-32.png", optimize=True)
    tmp.unlink()
    print("imágenes regeneradas: og.jpg, icon-180.png, icon-32.png")

if "--og" in sys.argv:
    render_images()


# ---------------- Metadata ----------------
def seo_block():
    base = (SITE_URL or PREVIEW_URL).rstrip("/")
    title = "L&A 365 · Seguridad privada en Buenos Aires"
    desc = ("Empresa de seguridad privada habilitada en la Ciudad de Buenos Aires. Vigiladores para edificios, "
            "empresas, industrias y eventos. Atención las 24 h, los 365 días.")
    e = lambda s: html.escape(s, quote=True)
    b = BUSINESS
    org = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": b["name"], "legalName": b["legalName"], "taxID": b["taxID"],
        "description": desc,
        "image": f"{base}/assets/og.jpg", "logo": f"{base}/assets/icon-180.png",
        "telephone": b["telephone"][0], "email": b["email"],
        "sameAs": [b["instagram"]],
        "address": {"@type": "PostalAddress", "addressLocality": b["area"], "addressRegion": "CABA", "addressCountry": "AR"},
        "areaServed": {"@type": "City", "name": b["area"]},
        "openingHoursSpecification": {"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00", "closes": "23:59"},
        "contactPoint": [{"@type": "ContactPoint", "telephone": t, "contactType": "sales",
                          "areaServed": "AR", "availableLanguage": "es"} for t in b["telephone"]],
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}} for s in b["services"]],
    }
    if SITE_URL:
        org["@id"] = f"{base}/#empresa"; org["url"] = f"{base}/"
    lines = [
        f'<meta name="robots" content="{"index,follow,max-image-preview:large" if SITE_URL else "noindex,nofollow"}">',
        f'<link rel="canonical" href="{base}/">' if SITE_URL else "<!-- sin canonical: vista previa (falta el dominio oficial) -->",
        '<link rel="icon" href="assets/icon-32.png" type="image/png" sizes="32x32">',
        '<link rel="apple-touch-icon" href="assets/icon-180.png">',
        '<meta property="og:type" content="website">',
        '<meta property="og:locale" content="es_AR">',
        f'<meta property="og:site_name" content="{e(b["name"])}">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{base}/">',
        f'<meta property="og:image" content="{base}/assets/og.jpg">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="Escudo de L&amp;A 365 Seguridad Privada sobre fondo negro">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<script type="application/ld+json">' + json.dumps(org, ensure_ascii=False, separators=(",", ":")) + "</script>",
    ]
    return title, desc, "\n".join(lines)


# ---------------- index.html ----------------
src = (root / "src" / "index.src.html").read_text(encoding="utf-8")
if "<!--LOGO-->" in src:
    logo = (assets / "logo-la365.svg").read_text(encoding="utf-8")
    logo = re.sub(r"<title>.*?</title>", "", logo, flags=re.S)
    logo = logo.replace('role="img" aria-label="L&amp;A 365 Seguridad Privada"', 'aria-hidden="true"')
    src = src.replace("<!--LOGO-->", logo)
m = re.search(r"<!--HAND-->(.*?)<!--/HAND-->", src, re.S)
if m and "__HAND__" in src:
    chars = set(html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))) - set("\r\n\t")
    src = src.replace("__HAND__", quote("".join(sorted(chars))))
title, desc, seo = seo_block()
src = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", src, count=1, flags=re.S)
src = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc, quote=True)}">', src, count=1)
src = src.replace("<!--SEO-->", seo)
(root / "index.html").write_text(src, encoding="utf-8")


# ---------------- dist/ ----------------
dist = root / "dist"
if dist.exists():
    shutil.rmtree(dist)
(dist / "assets").mkdir(parents=True)
(dist / "index.html").write_text(src, encoding="utf-8")
used = sorted(set(re.findall(r"assets/[\w./-]+\.\w+", src)))
missing = []
for rel in used:
    f = root / rel
    if not f.exists():
        missing.append(rel); continue
    (dist / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, dist / rel)

# Cabeceras: el HTML siempre se revisa (los cambios se ven al instante); los assets se guardan una semana.
security = {"X-Content-Type-Options": "nosniff", "Referrer-Policy": "strict-origin-when-cross-origin",
            "X-Frame-Options": "SAMEORIGIN", "Permissions-Policy": "camera=(), microphone=(), geolocation=()"}
if not SITE_URL:
    security["X-Robots-Tag"] = "noindex, nofollow"
html_cache = "public, max-age=0, must-revalidate"
asset_cache = "public, max-age=604800, stale-while-revalidate=86400"
(dist / "_headers").write_text(
    "/*\n" + "".join(f"  {k}: {v}\n" for k, v in security.items())
    + f"/\n  Cache-Control: {html_cache}\n/assets/*\n  Cache-Control: {asset_cache}\n", encoding="utf-8")
# vercel.json va en la raíz del repo: Vercel sirve dist/ tal cual, sin instalar ni compilar nada.
(root / "vercel.json").write_text(json.dumps({
    "$schema": "https://openapi.vercel.sh/vercel.json",
    "framework": None, "installCommand": "", "buildCommand": "", "outputDirectory": "dist",
    "headers": [
    {"source": "/(.*)", "headers": [{"key": k, "value": v} for k, v in security.items()]},
    {"source": "/", "headers": [{"key": "Cache-Control", "value": html_cache}]},
    {"source": "/assets/(.*)", "headers": [{"key": "Cache-Control", "value": asset_cache}]},
    ],
    # Una sola dirección: www y la URL de vista previa de Vercel redirigen (308) al dominio oficial.
    "redirects": [
        {"source": "/(.*)", "has": [{"type": "host", "value": h}], "destination": f"{SITE_URL.rstrip('/')}/$1", "permanent": True}
        for h in (f"www.{SITE_URL.split('//')[1].rstrip('/')}", PREVIEW_URL.split("//")[1].rstrip("/"))
    ] if SITE_URL else [],
}, indent=2), encoding="utf-8")

# robots.txt deja pasar a los buscadores: así ven el noindex de la vista previa.
# Sitemap solo cuando hay dominio oficial.
robots = "User-agent: *\nAllow: /\n"
if SITE_URL:
    base = SITE_URL.rstrip("/")
    robots += f"\nSitemap: {base}/sitemap.xml\n"
    (dist / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{base}/</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n</urlset>\n", encoding="utf-8")
(dist / "robots.txt").write_text(robots, encoding="utf-8")

size = sum(f.stat().st_size for f in dist.rglob("*") if f.is_file())
mode = f"PRODUCCIÓN ({SITE_URL})" if SITE_URL else "VISTA PREVIA (noindex)"
print(f"index.html listo · dist/: {len(used) - len(missing)} assets, {size / 1024:.0f} KB · modo {mode}")
if missing:
    print("FALTAN:", ", ".join(missing))
