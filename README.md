# 📡 Reto 09: Radar Cultural — Ecosistema de Datos Abiertos de Eventos

Prototipo funcional de un **ecosistema federado de datos abiertos culturales**, alineado con el *Open Event Data Manifesto*, **Schema.org** y **Wikidata**.

Permite que múltiples instituciones culturales publiquen sus carteleras de forma autónoma utilizando **3 métodos diferentes**, mientras un agregador central (**Radar Cultural**, basado en [Radar Community](https://github.com/Radar-Cultural/radar-community)) los recopila, deduplica, enlaza con entidades de autoridad en Wikidata y los redistribuye en formatos abiertos.

---

## 🎨 Aspecto Visual

Toda la interfaz utiliza un estilo **liquid glass oscuro**: fondos oscuros (`#050507`), paneles semitransparentes con `backdrop-filter: blur()`, bordes sutiles en blanco translúcido, gradientes de malla animados y acentos en cian, violeta y rosa según el sitio socio. Se aplica de forma consistente en:

- Portal de sitios socios (`publishers/index.html`)
- Teatro Principal de Puebla (`publishers/teatro_puebla/index.html`)
- Festival Internacional de Jazz (`publishers/festival_puebla/index.html`)
- Museo Universitario Casa de los Muñecos (`publishers/museo_buap/index.html`)
- Ficha pública del evento (`aggregator/apps/events/templates/events/detail.html`)
- Widget embebible (`widget/radar-widget.js`)

---

## 🏗️ Arquitectura del Monorepo

```text
CoAfina-Hackathon/
├── aggregator/          # Agregador central (Django + DRF + Motor Harvester)
│   ├── apps/
│   │   ├── events/      # Modelo de eventos complejos (superEvent / subEvent) y Schema.org
│   │   ├── catalog/     # Recintos (Place) enlazados a Wikidata, categorías y públicos
│   │   ├── harvester/   # Ingesta multiformato (Crawler HTML, Lector Feeds, Receptor Widget)
│   │   └── api/         # API REST + JSON-LD + RDF/XML + iCalendar
├── publishers/          # Red de 3 sitios socios simulados (Puebla, México)
│   ├── teatro_puebla/   # Socio 1: Microdatos Schema.org / JSON-LD en el HTML
│   ├── festival_puebla/ # Socio 2: Archivos descargables (events.json / events.csv)
│   ├── museo_buap/      # Socio 3: Widget JS interactivo incrustado
│   ├── index.html       # Portal principal con estilo liquid glass oscuro
│   └── serve.py         # Servidor multi-sitio unificado (puerto 5000)
├── widget/              # Script JS reutilizable del widget embebible (estilo Hinto)
├── docs/
│   ├── comparativa-metodos.md
│   └── perfil-aplicacion.md
├── docker-compose.yml   # Orquestación completa (publishers + aggregator)
├── LICENSE              # Licencia MIT del código
└── README.md
```

---

## 🎭 Los 3 Socios Simulados y los 3 Métodos de Publicación

| Socio Simulado | Recinto / Contexto Real | Método Demostrado | Entidad en Wikidata |
|---|---|---|---|
| **1. Teatro Principal de Puebla** | Obra *Hamlet* y Gala Folklórica | **Microdatos / JSON-LD en HTML** (`<script type="application/ld+json">`) | [`Q18286474`](https://www.wikidata.org/wiki/Q18286474) |
| **2. Festival Internacional de Jazz** | Evento complejo multisede (SuperEvento + 3 SubEventos) | **Archivos Descargables Abiertos** (`/events.json` y `/events.csv`) | [`Q119853713`](https://www.wikidata.org/wiki/Q119853713) (CCU) · [`Q3328379`](https://www.wikidata.org/wiki/Q3328379) (Museo Amparo) · [`Q60768665`](https://www.wikidata.org/wiki/Q60768665) (Casa de la Cultura) |
| **3. Museo Casa de los Muñecos (BUAP)** | Exposición *Arte Virreinal y Novohispano* | **Widget JS Embebible** (`radar-widget.js` vía API Push) | [`Q18635037`](https://www.wikidata.org/wiki/Q18635037) · [`Q495032`](https://www.wikidata.org/wiki/Q495032) (BUAP) |

---

## 🔗 Complementariedad: Schema.org + Wikidata en Eventos Complejos

- **`Schema.org`** describe la logística temporal y comercial: `startDate`, `endDate`, `eventStatus`, `offers` (`MXN`), `subEvent` y `superEvent`.
- **`Wikidata`** provee la autoridad permanente sin ambigüedades mediante `sameAs`:
  - Recintos patrimoniales verificados (`Q18286474`, `Q18635037`, `Q119853713`, `Q3328379`, `Q60768665`, `Q3848455`).
  - Obras artísticas y autores (`Hamlet` [`Q41567`](https://www.wikidata.org/wiki/Q41567), William Shakespeare [`Q692`](https://www.wikidata.org/wiki/Q692)).
  - Instituciones organizadoras (`BUAP` [`Q495032`](https://www.wikidata.org/wiki/Q495032)).

---

## DESPLIEGUE DE LAS PAGINAS: 
Sitios de los socios (sitio estático, radar-cultural-socios.vercel.app)
- Página de inicio para los tres socios: https://radar-cultural-socios.vercel.app/
- Teatro (method 1, events embedded as JSON-LD in the page): https://radar-cultural-socios.vercel.app/teatro/
- Festival (method 2, downloadable feed): https://radar-cultural-socios.vercel.app/festival/
  - JSON feed: https://radar-cultural-socios.vercel.app/festival/events.json
  - CSV feed: https://radar-cultural-socios.vercel.app/festival/events.csv
- Museo (method 3, widget that sends events to the aggregator): https://radar-cultural-socios.vercel.app/museo/
- Widget script: https://radar-cultural-socios.vercel.app/widget/radar-widget.js

Aggregator, Radar Cultural (Django, radar-cultural-bay.vercel.app)
- Agenda (the home page redirects here): https://radar-cultural-bay.vercel.app/agenda/
- SPARQL console: https://radar-cultural-bay.vercel.app/sparql/
- Harvester panel: https://radar-cultural-bay.vercel.app/harvester/
- Sample event page: https://radar-cultural-bay.vercel.app/eventos/el-arte-virreinal-y-novohispano-en-puebla/
- Sitemap: https://radar-cultural-bay.vercel.app/sitemap.xml
- Django admin (redirects to the login page): https://radar-cultural-bay.vercel.app/admin/

Open data and API
- Events: https://radar-cultural-bay.vercel.app/api/v1/events/
- Status: https://radar-cultural-bay.vercel.app/api/v1/status/
- Categories, audiences, places and organizations: /api/v1/categories/, /api/v1/audiences/, /api/v1/places/ and /api/v1/organizations/ (same domain)
- One event in each format (the sample event):
  - JSON-LD: https://radar-cultural-bay.vercel.app/api/v1/events/el-arte-virreinal-y-novohispano-en-puebla/schema/
  - RDF/XML: https://radar-cultural-bay.vercel.app/api/v1/events/el-arte-virreinal-y-novohispano-en-puebla/schema.rdf
  - iCalendar: https://radar-cultural-bay.vercel.app/api/v1/events/el-arte-virreinal-y-novohispano-en-puebla/calendar.ics

Don't send people to the API root (/api/v1/): it returns 403 because it requires login. Link straight to the endpoints above instead.

Repo: https://github.com/nerlis-otero/CoAfina-Hackathon

## 🚀 Cómo ejecutar el proyecto localmente

### Opción A: Docker Compose (recomendado)

Necesitarás **Docker** y **Docker Compose**.

```bash
docker-compose up --build
```

Luego abre:
- **Portal de socios:** http://localhost:5000/
- **Teatro (Microdatos):** http://localhost:5000/teatro/
- **Festival (Feeds JSON-LD / CSV):** http://localhost:5000/festival/
- **Museo (Widget):** http://localhost:5000/museo/
- **Agenda pública:** http://localhost:8000/agenda/
- **Panel de Ingesta (Harvester):** http://localhost:8000/harvester/
- **API pública de eventos:** http://localhost:8000/api/v1/events/

### Opción B: Python local (2 terminales)

Necesitarás **Python 3.11+**.

#### Terminal 1: Levantar los 3 Sitios Socios Simulados (Puerto 5000)
```powershell
python publishers/serve.py
```

#### Terminal 2: Levantar el Agregador Radar Cultural (Puerto 8000)
```powershell
# 1. Crear entorno virtual e instalar dependencias (solo la primera vez)
python -m venv aggregator\.venv
.\aggregator\.venv\Scripts\python -m pip install -r aggregator\requirements.txt

# 2. Crear archivo de entorno local (obligatorio antes de migrar)
Copy-Item aggregator\.env.example aggregator\.env

# 3. Aplicar migraciones
.\aggregator\.venv\Scripts\python aggregator\manage.py migrate

# 4. Iniciar el servidor
.\aggregator\.venv\Scripts\python aggregator\manage.py runserver 8000
```

#### ⚡ Recolección por CLI (Opcional)
Para ejecutar el motor `harvester` vía HTTP desde la consola (requiere que `publishers/serve.py` esté corriendo en el puerto 5000):
```powershell
.\aggregator\.venv\Scripts\python aggregator\manage.py harvest_events
.\aggregator\.venv\Scripts\python aggregator\manage.py harvest_events --format csv
```

> ⚠️ **Nota de seguridad (entorno de demostración):** Los endpoints de ingesta (`/api/v1/harvester/widget-submit/` y `/api/v1/harvester/run/`) están abiertos sin autenticación y con CORS habilitado (`*`) exclusivamente para la demostración local de la hackatón. En un despliegue en internet deben protegerse mediante API Keys, OAuth2 o firmas HMAC.

---

## 📊 Análisis y Documentación

- **[Comparativa de los 3 Métodos y Huecos Ontológicos](docs/comparativa-metodos.md)**
- **[Perfil de Aplicación Semántico (Schema.org + Wikidata)](docs/perfil-aplicacion.md)**
- **Endpoint SPARQL 1.1:** `http://127.0.0.1:8000/sparql/` (consola interactiva y consultas `GET`/`POST`)

---

## 📡 Endpoints de Datos Abiertos por Evento

Cada evento cosechado en Radar Cultural queda expuesto automáticamente en múltiples formatos interoperables:

- **Ficha Web HTML:** `/eventos/<slug>/`
- **Schema.org JSON-LD:** `/api/v1/events/<slug>/schema/`
- **Grafo Semántico RDF/XML:** `/api/v1/events/<slug>/schema.rdf`
- **Calendario iCalendar:** `/api/v1/events/<slug>/calendar.ics`

---

## 📄 Licencias

- **Código original de la hackatón** (`publishers/`, `widget/`, `docs/`, `aggregator/apps/harvester/`, `agenda.html` y `docker-compose.yml`): [MIT License](LICENSE).
- **Código base upstream de `Radar-Cultural/radar-community`** (dentro de `aggregator/`): **No está cubierto por MIT**. Conserva su aviso provisional original (*"Todos los derechos reservados"*, ver [aggregator/UPSTREAM-LICENSE](aggregator/UPSTREAM-LICENSE)), pendiente de confirmación expresa con los organizadores de Radar Cultural.
- **Datos (metadatos de eventos):** CC0 1.0 Universal (dominio público, ver [DATA-LICENSE](DATA-LICENSE)).
- **Imágenes:** Cada imagen mantiene su licencia original (ver créditos en cada ficha).
