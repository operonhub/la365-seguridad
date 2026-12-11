# L&A 365 Seguridad Privada · sitio web

Landing de una sola página para **L&A 365 S.R.L.**, empresa de seguridad privada con vigiladores en la Ciudad de Buenos Aires. Es HTML estático, sin framework. Three.js y GSAP se cargan desde CDN.

## Estructura

| Ruta | Qué es |
|---|---|
| `src/index.src.html` | **Fuente única.** Todo el HTML, CSS y JS se edita acá. |
| `build.py` | Arma `index.html` y `dist/` (ver abajo). |
| `src/og.html`, `src/icon.html` | Plantillas de la imagen para redes (1200×630) y del ícono. |
| `assets/` | Logo (SVG y datos del 3D), fotos en WebP, `og.jpg` e íconos. Los JPG originales quedan como respaldo y no se publican. |
| `dist/` | **Lo que se publica.** Lo genera `build.py`, va commiteado y no se edita a mano. |
| `vercel.json` | Configuración de Vercel (la genera `build.py`). |
| `brand/` | **Kit de marca** para el cliente: `index.html` (guía de uso), `logos/`, `aplicaciones/` y el zip descargable. No se publica con el sitio. |
| `brochure/` | **Brochure en PDF** (A4, 6 páginas) con el estilo de la web: `brochure.html` es la plantilla y `make_brochure.py` la imprime. Reemplaza a los dos brochures viejos del cliente. |

## Build

```powershell
python build.py         # arma index.html y dist/
python build.py --og    # además regenera og.jpg e íconos (necesita Edge o Chrome; ruta en la variable CHROME si no lo encuentra)
```

`build.py` hace lo siguiente:
- inserta el logo SVG;
- pide a Google Fonts solo las letras que usa la fuente manuscrita;
- genera la metadata (Open Graph y datos estructurados `LocalBusiness`);
- copia a `dist/` solo los assets que usa la página;
- escribe en `dist/` el `_headers` (Netlify), el `robots.txt` y, en producción, el `sitemap.xml`;
- escribe `vercel.json` en la raíz: Vercel publica `dist/` tal cual, sin instalar ni compilar nada.

**Después de cualquier cambio en `src/` hay que correr `python build.py` y commitear también `dist/`.**

## Vista previa → producción

Mientras `SITE_URL` esté vacío en `build.py`, el sitio es una **vista previa**:
- lleva `noindex` en la página y en la cabecera `X-Robots-Tag`;
- no tiene canonical ni sitemap.

Para pasar a producción, cuando el cliente confirme el dominio oficial:
1. Completar `SITE_URL = "https://dominio-oficial"` en `build.py`.
2. Correr `python build.py`. Eso activa `index,follow`, la canonical, el `@id` del negocio y el `sitemap.xml`.
3. Commitear y pushear. Después, en el proyecto de Vercel, agregar el dominio y configurar el DNS.
4. Verificar el dominio en Google Search Console y enviar `https://dominio-oficial/sitemap.xml`.

## Publicar

**Hosting final: Vercel.** El proyecto es `la365-seguridad`, en el equipo "Santiago's projects", y responde en **https://la365seguridad.com**. `www.la365seguridad.com` y https://la365-seguridad.vercel.app redirigen ahí.

El repo (`operonhub/la365-seguridad`) es **privado y de una organización**. El plan Hobby de Vercel no permite conectar ese tipo de repo, así que **el push no publica solo**: el deploy se hace a mano desde esta carpeta.

```powershell
python build.py
git add -A; git commit -m "..."; git push
vercel deploy --prod
```

`.vercelignore` hace que solo se suban `dist/` y `vercel.json`. Para tener deploy automático en cada push hay dos caminos: pasar Vercel a Pro, o hacer público el repo.

**Vista previa vieja en Netlify** (solo para comparar):
- ⚠️ La carpeta sigue vinculada al sitio de la demo vieja (`.netlify/state.json` → la365-seguridad-demo). Esa demo se conserva para que el cliente compare la versión anterior con la nueva, así que **nunca** hay que usar `netlify deploy` sin `--site`.
- Para actualizar https://la365-seguridad-v3.netlify.app:

```powershell
netlify deploy --site 46d87738-9f69-441b-9132-8b6619bd8ba5 --dir dist --prod --no-build
```

## Kit de marca

`brand/index.html` es una guía de una página: logo y sus 4 versiones, colores (con HEX, RGB y CMYK), tipografías, tono de voz, foto de perfil, firma de email y la imagen para compartir.

```powershell
python -I brand/make_logos.py   # regenera logos, aplicaciones y kit-de-marca-la365.zip (necesita Edge o Chrome)
```

- Las versiones en un color salen del SVG del logo con una máscara: si cambia el logo, se corre el script de nuevo.
- La firma de email toma el ícono desde `la365seguridad.com/assets/icon-180.png`. Si cambia el dominio, actualizar `LOGO` y `WEB` en el script de `brand/index.html` y regenerar el zip.
- Si se edita `brand/index.html` a mano, regenerar el zip con el script para que no quede desactualizado.

## Brochure

`brochure/brochure-la365.pdf` es para mandar por WhatsApp o mail: tapa, quiénes somos, servicios, método, por qué elegirnos y contacto con QR a WhatsApp y a la web. Los enlaces del PDF (teléfono, mail, web, QR) se pueden tocar.

```powershell
python brochure/make_brochure.py            # regenera el PDF (necesita Edge o Chrome y pip install segno)
python brochure/make_brochure.py --preview  # además, una imagen por página en brochure/preview/ (pymupdf)
```

- Los textos y datos se editan en `brochure/brochure.html`; el número y el mensaje del QR de WhatsApp, en `make_brochure.py`.
- Es fondo negro a página completa, pensado para pantalla. Si se va a imprimir, conviene una versión con fondo claro.
- Las fotos son las mismas de la web (generadas con IA y de Unsplash). Cuando haya fotos reales, se cambian en la plantilla.

## Datos verificados (2026-12-03)

| Dato | Valor | Fuente |
|---|---|---|
| Razón social / CUIT | L&A 365 S.R.L. · 30-71904442-1 | Boletín Oficial CABA, Disp. 223/DGSPCB/26 |
| Habilitación | Seguridad privada **sin armas**, Ley 5688 art. 450 punto 2, incisos a, b y c. Por 2 años desde el 14/07/2026. | Ídem |
| Vigencia en el registro | Hasta el 13/07/2028 | Listado "Empresas Habilitadas" de la Dirección General de Seguridad Privada (GCBA) |
| Domicilio legal | Juan Agustín García 1496, CABA | Ídem Disposición. **No se publica** en la web hasta que el cliente lo confirme. |

La habilitación **no** incluye servicios con armas. La página no debe ofrecerlos.

## Pendiente del cliente

Confirmado por el cliente el 2026-12-11:
- [x] **Email:** `lyaseguridadventas@gmail.com` es el único de contacto. El dominio no lleva mail propio.
- [x] **Teléfono:** 11 2846-4110, atendido las 24 h. Es el único que figura en la página, en los datos estructurados y en el WhatsApp.
- [x] **Zona:** solo Ciudad de Buenos Aires. Por eso se sacó "barrio privado" del formulario y de los puestos.
- [x] **Habilitación:** se muestra (CUIT y disposición en el footer y en el contacto).
- [x] **Formulario:** lo pidió "lo más sencillo posible". Quedó en un solo paso (qué necesita proteger), con envío por WhatsApp o por mail.
- [x] **Google Maps:** todavía no tiene local. La ficha se arma cuando lo tenga.

Falta:
- [x] **Dominio `la365seguridad.com`:** comprado en Vercel el 2026-12-11 (a nombre de Santiago, renovación automática anual). `www` y `la365-seguridad.vercel.app` redirigen al dominio. `SITE_URL` ya está completo: el sitio es indexable.
- [ ] **Confirmar que 11 2846-4110 tiene WhatsApp.** Todos los botones de WhatsApp apuntan a ese número.
- [x] **Google Search Console:** propiedad de dominio `la365seguridad.com` verificada el 2026-12-11 en la cuenta de Santiago, con sitemap enviado e indexación de la home pedida. **No borrar** el registro TXT `google-site-verification=…` del DNS en Vercel: si se borra, se pierde la verificación.
- [ ] **Fotos.** Las de los monitores son de Unsplash, que permite uso comercial. `personal-dorso` y `guardia-planta` son del cliente (generadas con IA). Si hay fotos reales del personal, conviene reemplazarlas.
- [ ] **Netlify.** Sacar el cartel "Powered by Netlify" de la vista previa desde el panel del sitio.
