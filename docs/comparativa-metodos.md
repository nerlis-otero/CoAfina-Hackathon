# Comparativa de Métodos de Publicación y Análisis Ontológico

Este documento responde a los criterios **DEBERÍA** y **PUEDE** del **Reto 09: Radar Cultural**, evaluando los tres mecanismos de intercambio demostrados en el entorno funcional.

---

## 1. Comparación de los 3 Métodos de Publicación y Recopilación

| Criterio | 1. Microdatos `schema.org` / JSON-LD en HTML | 2. Archivos Descargables (`events.json` / `.csv`) | 3. Widget JS Integrado (modelo Hinto) |
|---|---|---|---|
| **Socio de ejemplo** | Teatro Principal de Puebla (`/teatro/`) | Festival Internacional de Jazz (`/festival/`) | Museo Universitario BUAP (`/museo/`) |
| **Flujo de datos** | **PULL** (Crawler HTML) | **PULL** (Descarga de Feed) | **PUSH** (Envío por API / Webhook) |
| **Facilidad de adopción** | **Media.** Requiere CMS o plantilla HTML que inyecte el bloque `<script type="application/ld+json">`. | **Media-Baja (JSON) / Alta (CSV).** Organizadores pequeños ya manejan hojas de cálculo CSV, pero publicar JSON-LD requiere soporte técnico. | **Muy Alta.** Solo copiar y pegar 2 líneas de HTML (`<div>` + `<script>`) en cualquier web, sin importar el CMS. |
| **Riqueza de datos y eventos complejos** | **Alta.** Soporta `TheaterEvent`, `workPerformed`, `offers`, `location` con `sameAs`. | **Muy Alta (JSON-LD) / Baja (CSV).** JSON-LD representa sin pérdida jerarquías completas (`Festival` -> `subEvent`). CSV aplana la jerarquía. | **Media.** Depende de los campos que exponga el formulario o payload del widget. |
| **Frescura (Latencia)** | **Media-Baja.** Depende de la frecuencia con que el crawler visite el sitio. | **Media.** Depende de la frecuencia de descarga (mitigable con cabeceras HTTP `ETag` / `If-Modified-Since`). | **Inmediata (Tiempo real).** El agregador recibe el evento en el instante en que se envía. |
| **Carga para el agregador** | **Alta.** Debe descargar HTML completo, parsear el DOM (`BeautifulSoup`) y tolerar cambios de diseño. | **Baja.** Descarga directa de datos estructurados puros sin ruido visual. | **Muy Baja.** El cliente/widget empuja el JSON ya normalizado. |
| **Beneficio SEO adicional** | **Máximo.** Google y otros buscadores indexan los eventos directamente desde la web del socio. | **Nulo** para buscadores web tradicionales (aunque ideal para integradores). | **Bajo.** El contenido dinámico por JS es menos fiable para SEO si no hay SSR. |

### Ventajas y Límites Resumidos

1. **Microdatos / JSON-LD en HTML**
   - **Ventajas:** Descentralización total, el socio mantiene el control de su web y gana posicionamiento en buscadores.
   - **Límites:** Fragilidad ante cambios en el HTML, alto costo de crawling y dificultad para descubrir nuevas URLs sin un `sitemap.xml`.

2. **Archivos Descargables Estructurados (JSON-LD / CSV)**
   - **Ventajas:** Ideal para festivales y temporadas complejas; ingesta rápida, limpia y masiva en una sola petición HTTP.
   - **Límites:** El CSV pierde relaciones anidadas (como múltiples `subEvent` con distintas sedes) y requiere convención estricta de columnas.

3. **Widget JS Embebible**
   - **Ventajas:** Adopción inmediata para colectivos e instituciones sin equipo técnico; sincronización instantánea.
   - **Límites:** Crea dependencia hacia la infraestructura del agregador (CORS, disponibilidad del servidor receptor) y expone superficie de entrada que en producción requiere autenticación (API Key / OAuth2).

---

## 2. Cómo se complementan `schema.org` y `Wikidata` en Eventos Complejos

Ninguna de las dos ontologías basta por sí sola para describir la vida cultural:

| Dimensión del Evento | Lo que resuelve `schema.org` | Lo que resuelve `Wikidata` (vía `sameAs`) |
|---|---|---|
| **Logística temporal** | `startDate`, `endDate`, `eventStatus`, `doorTime` | *(No es un calendario; solo registra eventos históricos notables).* |
| **Acceso y boletaje** | `offers` (`price`, `priceCurrency`, `availability`) | *(No gestiona precios ni taquilla).* |
| **Jerarquía compleja** | `Festival` -> `subEvent`, `superEvent` | Relación permanente entre ediciones de un festival (`part of`). |
| **Identidad de Recintos** | Dirección postal (`PostalAddress`) y texto libre | Identificador único global (`Q18286474` Teatro Principal), evita duplicados por variantes de nombre ("Teatro Principal" vs "Teatro Principal de Puebla"). |
| **Obras y Creadores** | Propiedades `workPerformed` y `performer` | Ficha enciclopédica estable (`Q41567` Hamlet, `Q692` Shakespeare, `Q495032` BUAP) con traducciones y biografías abiertas. |

---

## 3. Huecos Ontológicos Detectados (Qué falta en ambas ontologías)

1. **Roles artísticos y créditos granulares:** `schema:performer` agrupa sin distinguir fácilmente entre *dirección escénica*, *dramaturgia*, *iluminación*, *diseño sonoro* o *compañía residente* (resuelto parcialmente por perfiles como *Modeling Performing Arts Events* de Artsdata).
2. **Colectivos e instituciones locales sin notoriedad enciclopédica:** Wikidata exige criterios de relevancia (*notability*); por ejemplo, la *Compañía Titular de Teatro BUAP* o colectivos independientes locales no tienen QID propio, por lo que solo pueden enlazarse indirectamente mediante `parentOrganization` hacia la universidad (`Q495032`).
3. **Accesibilidad y tarifas diferenciadas complejas:** `schema:Offer` resulta verboso para representar descuentos por comunidad universitaria, INAPAM, estudiantes o preventas por fases en un esquema compacto.
4. **Ciclo de vida y retiradas:** Ni JSON-LD ni los feeds estáticos estándar definen un protocolo uniforme para notificar eventos eliminados o retirados sin tener que re-descargar todo el catálogo.
