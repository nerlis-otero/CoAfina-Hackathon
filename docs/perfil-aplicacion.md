# Perfil de Aplicación Semántico — Radar Cultural (Puebla)

**Versión:** 1.0  
**Estándares base:** [Schema.org](https://schema.org/) + [Wikidata](https://www.wikidata.org/) + RDF/XML + JSON-LD + SPARQL 1.1  
**Ámbito:** Interoperabilidad federada de eventos culturales entre sitios socios (editores independientes) y el agregador central **Radar Cultural**.

---

## 1. Propósito del Perfil de Aplicación

Este perfil restringe y especializa `Schema.org` para describir **eventos culturales y su contexto territorial, artístico y de procedencia** en un ecosistema federado.  
Define:
1. Qué clases y propiedades deben publicar los socios (por Microdatos/JSON-LD en HTML, feeds descargables JSON-LD/CSV o Widget Push).
2. Cómo se enlazan las entidades con **Wikidata** mediante `schema:sameAs` sin perder precisión ontológica.
3. Cómo el agregador conserva la **procedencia** (`schema:isBasedOn`) y la **jerarquía de eventos** (`superEvent` / `subEvent`).

---

## 2. Espacios de Nombres (Namespaces)

| Prefijo | URI | Uso |
|---|---|---|
| `schema:` | `https://schema.org/` | Clases y propiedades de eventos, lugares, ofertas, artistas y obras |
| `wd:` | `https://www.wikidata.org/wiki/` | Identificadores canónicos de entidades verificadas (`sameAs`) |
| `rdf:` | `http://www.w3.org/1999/02/22-rdf-syntax-ns#` | Tipado RDF (`rdf:type`) |
| `xsd:` | `http://www.w3.org/2001/XMLSchema#` | Fechas ISO-8601 (`dateTime`) y precios decimales |

---

## 3. Clases Utilizadas

### 3.1 Clases de Evento (`schema:Event` y subtipos)
- `schema:Event` (clase base por defecto)
- `schema:TheaterEvent` — obras y montajes teatrales
- `schema:DanceEvent` — galas y presentaciones de danza
- `schema:MusicEvent` — conciertos y sesiones musicales
- `schema:ExhibitionEvent` — exposiciones temporales o permanentes en museos
- `schema:EducationEvent` — talleres, clases magistrales y seminarios
- `schema:Festival` — eventos complejos contenedores de `subEvent`

### 3.2 Entidades Relacionadas
- `schema:Place` + `schema:PostalAddress` + `schema:GeoCoordinates`
- `schema:Organization` / `schema:PerformingGroup` / `schema:MusicGroup`
- `schema:CreativeWork` + `schema:Person` (obra representada y autor)
- `schema:Offer` (acceso gratuito o tarifado)
- `schema:Audience` (público objetivo)
- `schema:ImageObject` (únicamente imágenes con licencia abierta explícita)

---

## 4. Especificación de Propiedades (`Event`)

Niveles según RFC 2119: **MUST** (obligatoria), **SHOULD** (recomendada), **MAY** (opcional).

| Propiedad | Nivel | Cardinalidad | Tipo / Rango esperado | Reglas del Perfil |
|---|---|---|---|---|
| `@type` | **MUST** | 1 | Subtipo de `schema:Event` | Usar el subtipo más específico (`TheaterEvent`, `Festival`, etc.) |
| `@id` | **MUST** | 1 | URI o URN (`urn:...`) | Identificador estable en el origen para idempotencia |
| `schema:name` | **MUST** | 1 | `Text` | Título oficial del evento |
| `schema:startDate` | **MUST** | 1 | `DateTime` (ISO-8601) | Debe incluir desplazamiento horario (`-06:00` para Centro de México) |
| `schema:endDate` | **SHOULD** | 0..1 | `DateTime` (ISO-8601) | Posterior a `startDate` |
| `schema:description` | **SHOULD** | 0..1 | `Text` | Sin etiquetas HTML ejecutables; no sobrescribir con cadenas vacías desde CSV |
| `schema:location` | **MUST** | 1..n | `Place` o `VirtualLocation` | En `Place`, incluir `name`, `address` y `sameAs` a Wikidata si existe QID |
| `schema:organizer` | **SHOULD** | 0..1 | `Organization` | Los `subEvent` heredan el organizador del `superEvent` si no declaran uno propio |
| `schema:offers` | **SHOULD** | 0..n | `Offer` | `price` numérico (`"0"` o `"180.00"`) y `priceCurrency` (`"MXN"`) |
| `schema:eventStatus` | **SHOULD** | 0..1 | `EventStatusType` | Por defecto `https://schema.org/EventScheduled` |
| `schema:eventAttendanceMode` | **SHOULD** | 0..1 | `EventAttendanceModeEnumeration` | `OfflineEventAttendanceMode`, `OnlineEventAttendanceMode` o `MixedEventAttendanceMode` |

> **Nota:** la recolección de `eventStatus`, `eventAttendanceMode` y `VirtualLocation` está propuesta y aún no implementada.
| `schema:performer` | **MAY** | 0..n | `PerformingGroup` / `MusicGroup` / `Person` | Puede enlazar `parentOrganization` hacia institución con QID (ej. BUAP `Q495032`) |
| `schema:workPerformed` | **MAY** | 0..1 | `CreativeWork` | Para obras teatrales/musicales; incluir `sameAs` (ej. *Hamlet* `Q41567`) y `author` |
| `schema:subEvent` / `schema:superEvent` | **MAY** | 0..n / 0..1 | `Event` | Modela la jerarquía Festival ↔ actividades hijas |
| `schema:isBasedOn` | **SHOULD** *(agregador)* | 0..1 | `CreativeWork` (`url`, `encodingFormat`) | Registra URL fuente real (`http(s)://...`) y método de ingesta (`html_microdata`, `feed_json`, `feed_csv`, `widget_push`) |

---

## 5. Reglas de Desambiguación Schema.org + Wikidata

1. **Identidad vs. Descripción:** `Schema.org` describe *qué pasa, cuándo y dónde*; **Wikidata** aporta identidad global inequívoca mediante `schema:sameAs`.
2. **Prohibido confundir la parte con el todo:** si una agrupación artística (ej. *Compañía Titular de Teatro BUAP* o *Orquesta Sinfónica BUAP*) no tiene QID propio en Wikidata, **no** se le asigna el QID de la universidad (`Q495032`) en `sameAs`. Se enlaza la universidad mediante `performer.parentOrganization.sameAs`.
3. **Verificación de QIDs:** todo identificador usado en el ecosistema debe estar verificado contra Wikidata:
   - `Q18286474` — Teatro Principal de Puebla
   - `Q18635037` — Casa de los Muñecos (Museo Universitario BUAP)
   - `Q119853713` — Complejo Cultural Universitario BUAP
   - `Q3328379` — Museo Amparo
   - `Q60768665` — Casa de la Cultura de Puebla
   - `Q3848455` — Centro Histórico de Puebla
   - `Q495032` — Benemérita Universidad Autónoma de Puebla (BUAP)
   - `Q41567` — *Hamlet*
   - `Q692` — William Shakespeare

---

## 6. Ejemplo Válido (JSON-LD del Perfil)

```json
{
  "@context": "https://schema.org",
  "@type": "TheaterEvent",
  "@id": "urn:teatropuebla:evento:hamlet-2026",
  "name": "Hamlet o la Memoria del Espejo",
  "startDate": "2026-12-05T19:00:00-06:00",
  "endDate": "2026-12-05T21:30:00-06:00",
  "location": {
    "@type": "Place",
    "name": "Teatro Principal de Puebla",
    "sameAs": "https://www.wikidata.org/wiki/Q18286474"
  },
  "performer": {
    "@type": "PerformingGroup",
    "name": "Compañía Titular de Teatro BUAP",
    "parentOrganization": {
      "@type": "Organization",
      "name": "Benemérita Universidad Autónoma de Puebla (BUAP)",
      "sameAs": "https://www.wikidata.org/wiki/Q495032"
    }
  },
  "workPerformed": {
    "@type": "CreativeWork",
    "name": "Hamlet",
    "sameAs": "https://www.wikidata.org/wiki/Q41567",
    "author": {
      "@type": "Person",
      "name": "William Shakespeare",
      "sameAs": "https://www.wikidata.org/wiki/Q692"
    }
  }
}
```

---

## 7. Consumo vía SPARQL (`/sparql/`)

El agregador expone el grafo RDF combinado en `/sparql/` (acepta `GET /sparql/?query=...` y `POST /sparql/` con `application/sparql-query` o JSON):

```sparql
PREFIX schema: <https://schema.org/>

SELECT ?evento ?tipo ?inicio ?lugar ?wikidata
WHERE {
  ?uri a ?tipo ;
       schema:name ?evento ;
       schema:startDate ?inicio .
  OPTIONAL {
    ?uri schema:location ?loc .
    ?loc schema:name ?lugar .
    OPTIONAL { ?loc schema:sameAs ?wikidata . }
  }
}
ORDER BY ?inicio
```
