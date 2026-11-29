import json
from django.http import JsonResponse, HttpResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils.html import escape
from django.utils import timezone

from apps.events.models import Event
from apps.catalog.models import Place
from .services.widget_receiver import process_widget_submission
from .services.engine import DEFAULT_PARTNER_URL, run_full_harvest


def _cors_response(response):
    """Habilita CORS para que el Widget en el puerto 5000 pueda enviar al agregador en el 8000."""
    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response['Access-Control-Allow-Headers'] = 'Content-Type'
    return response


# NOTA DE SEGURIDAD: WidgetSubmitView y HarvesterRunView están abiertos sin autenticación
# únicamente para la demostración local de la hackatón. En producción requieren API Key / OAuth2.
@method_decorator(csrf_exempt, name='dispatch')
class WidgetSubmitView(View):
    def options(self, request, *args, **kwargs):
        return _cors_response(HttpResponse(status=204))

    def post(self, request, *args, **kwargs):
        try:
            payload = json.loads(request.body.decode('utf-8'))
            result = process_widget_submission(payload)
            return _cors_response(JsonResponse(result, status=200))
        except Exception as e:
            return _cors_response(JsonResponse({'status': 'error', 'message': str(e)}, status=400))


@method_decorator(csrf_exempt, name='dispatch')
class HarvesterRunView(View):
    def options(self, request, *args, **kwargs):
        return _cors_response(HttpResponse(status=204))

    def post(self, request, *args, **kwargs):
        partner_url = request.GET.get('partner_url') or DEFAULT_PARTNER_URL
        feed_format = request.GET.get('feed_format', 'json')
        results = run_full_harvest(partner_base_url=partner_url, feed_format=feed_format)
        return _cors_response(JsonResponse(results, status=200))

    def get(self, request, *args, **kwargs):
        partner_url = request.GET.get('partner_url') or DEFAULT_PARTNER_URL
        feed_format = request.GET.get('feed_format', 'json')
        results = run_full_harvest(partner_base_url=partner_url, feed_format=feed_format)
        return _cors_response(JsonResponse(results, status=200))


class HarvesterDashboardView(View):
    def get(self, request, *args, **kwargs):
        events = Event.objects.all().order_by('-created_at')[:20]
        places = Place.objects.all().order_by('name')

        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Radar Cultural | Panel de Control de Ingesta (Harvester)</title>
  <style>
    :root {{
      --magenta: #FF0090;
      --rosa: #FF80C0;
      --lila: #C080FF;
      --azul-real: #0033CC;
      --azul-marino: #000044;
      --texto: #FFFFFF;
      --muted: #C9C9C9;
      --radius: 24px;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ background: var(--azul-marino); color: var(--texto); font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; line-height: 1.6; }}
    body {{
      min-height: 100vh;
      margin: 0;
      background-color: var(--azul-marino);
      overflow-x: hidden;
    }}
    .mesh-bg {{
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      z-index: -1;
      background:
        radial-gradient(circle at 20% 30%, rgba(255, 0, 144, 0.35) 0%, transparent 40%),
        radial-gradient(circle at 80% 70%, rgba(192, 128, 255, 0.30) 0%, transparent 40%),
        radial-gradient(circle at 40% 80%, rgba(0, 51, 204, 0.25) 0%, transparent 40%),
        radial-gradient(circle at 70% 20%, rgba(255, 128, 192, 0.25) 0%, transparent 35%),
        var(--azul-marino);
      background-size: 200% 200%;
      animation: mesh-move 12s ease-in-out infinite;
      will-change: transform;
    }}
    @keyframes mesh-move {{
      0% {{ background-position: 0% 0%; }}
      50% {{ background-position: 100% 100%; }}
      100% {{ background-position: 0% 0%; }}
    }}
    .blob {{
      position: fixed;
      border-radius: 50%;
      filter: blur(60px);
      opacity: 0.35;
      z-index: -1;
      will-change: transform;
    }}
    .blob-1 {{
      width: 400px; height: 400px;
      background: var(--magenta);
      top: -100px; left: -100px;
      animation: float-blob 10s ease-in-out infinite alternate;
    }}
    .blob-2 {{
      width: 300px; height: 300px;
      background: var(--lila);
      bottom: -50px; right: -50px;
      animation: float-blob 14s ease-in-out infinite alternate-reverse;
    }}
    .blob-3 {{
      width: 250px; height: 250px;
      background: var(--rosa);
      top: 40%; left: 60%;
      animation: float-blob 12s ease-in-out infinite alternate;
    }}
    @keyframes float-blob {{
      0% {{ transform: translate(0, 0) scale(1); }}
      100% {{ transform: translate(40px, -60px) scale(1.15); }}
    }}
    @keyframes fade-in-up {{
      from {{ opacity: 0; transform: translateY(20px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes text-gradient {{
      0% {{ background-position: 0% 50%; }}
      50% {{ background-position: 100% 50%; }}
      100% {{ background-position: 0% 50%; }}
    }}
    a {{ color: var(--magenta); text-decoration: none; }}
    a:hover {{ opacity: 0.85; }}
    .container {{ max-width: 960px; margin: 0 auto; padding: 2rem 1rem; position: relative; z-index: 1; }}
    header.hero {{
      padding: 4rem 1rem 3rem;
      text-align: center;
    }}
    .badge {{
      display: inline-block;
      padding: 0.45rem 1rem;
      border-radius: var(--radius);
      background: rgba(255, 128, 192, 0.10);
      border: 1px solid var(--rosa);
      color: var(--rosa);
      font-size: 0.75rem;
      font-weight: 700;
      margin-bottom: 1rem;
    }}
    header.hero h1 {{
      font-size: clamp(2rem, 5vw, 3rem);
      font-weight: 800;
      margin-bottom: 0.75rem;
      letter-spacing: -0.02em;
      color: var(--texto);
    }}
    header.hero p {{ color: var(--muted); font-size: 1.05rem; max-width: 640px; margin: 0 auto; }}
    .stats-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 1rem;
      margin: 2rem 0;
    }}
    .card-stat {{
      position: relative;
      padding: 1.5rem;
      border-radius: var(--radius);
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid transparent;
      background-image: linear-gradient(var(--azul-marino), var(--azul-marino)),
        linear-gradient(135deg, var(--magenta), var(--lila));
      background-origin: border-box;
      background-clip: padding-box, border-box;
      text-align: center;
      transition: transform 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275), box-shadow 0.4s ease;
      animation: fade-in-up 0.6s ease-out both;
    }}
    .card-stat:nth-child(2) {{ animation-delay: 0.15s; }}
    .card-stat:nth-child(3) {{ animation-delay: 0.3s; }}
    .card-stat::before {{
      content: '';
      position: absolute;
      inset: 0;
      background: linear-gradient(135deg, rgba(255, 0, 144, 0.05), rgba(192, 128, 255, 0.05));
      opacity: 0;
      transition: opacity 0.4s ease;
      border-radius: var(--radius);
      pointer-events: none;
    }}
    .card-stat:hover {{
      transform: translateY(-8px) scale(1.02);
      border-color: var(--magenta);
      box-shadow: 0 30px 60px -15px rgba(255, 0, 144, 0.35);
    }}
    .card-stat:hover::before {{ opacity: 1; }}
    .num-stat {{ font-size: 2.5rem; font-weight: bold; color: var(--magenta); margin: 0; }}
    .card-stat strong {{ display: block; margin-top: 0.5rem; color: var(--muted); font-size: 0.9rem; }}
    .sync-panel {{
      position: relative;
      padding: 2rem;
      border-radius: var(--radius);
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid transparent;
      background-image: linear-gradient(var(--azul-marino), var(--azul-marino)),
        linear-gradient(135deg, var(--magenta), var(--lila));
      background-origin: border-box;
      background-clip: padding-box, border-box;
      margin-bottom: 2rem;
      animation: fade-in-up 0.6s ease-out both;
    }}
    .sync-panel h3 {{
      font-size: 1.1rem;
      margin-bottom: 0.75rem;
      color: #fff;
    }}
    .sync-panel p {{ color: var(--muted); font-size: 0.95rem; margin-bottom: 1rem; }}
    .btn-sync {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.75rem 1.25rem;
      border-radius: var(--radius);
      background: linear-gradient(135deg, var(--magenta) 0%, var(--rosa) 100%);
      border: none;
      color: var(--azul-marino);
      font-weight: 700;
      text-decoration: none;
      font-size: 0.9rem;
      margin-right: 0.75rem;
      margin-bottom: 0.75rem;
      transition: transform 0.3s ease, box-shadow 0.3s ease;
      cursor: pointer;
      box-shadow: 0 10px 25px -5px rgba(255, 0, 144, 0.3);
    }}
    .btn-sync:hover {{
      transform: scale(1.05);
      box-shadow: 0 20px 40px -10px rgba(255, 0, 144, 0.5);
      filter: brightness(1.1);
    }}
    .btn-sync:disabled {{ opacity: 0.5; cursor: not-allowed; }}
    #sync-result {{
      display: none;
      margin-top: 1rem;
      padding: 1rem;
      border-radius: var(--radius);
      font-family: monospace;
      font-size: 0.9rem;
      background: rgba(0,0,0,0.2);
      border: 1px solid var(--magenta);
      color: #cbd5e1;
    }}
    h2 {{
      font-size: 1.25rem;
      font-weight: 700;
      margin: 2rem 0 1rem;
      color: #fff;
    }}
    .table-responsive {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th {{ text-align: left; color: var(--muted); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; padding: 0.75rem; border-bottom: 1px solid var(--magenta); }}
    td {{ padding: 1rem; border-bottom: 1px solid rgba(255,255,255,0.05); color: var(--texto); font-size: 0.95rem; }}
    tr:hover td {{ background: rgba(255,255,255,0.03); }}
    .method-badge {{
      display: inline-block;
      padding: 0.25rem 0.6rem;
      border-radius: var(--radius);
      font-size: 0.7rem;
      font-weight: 700;
      margin-right: 0.5rem;
    }}
    .m-html {{ background: rgba(255, 128, 192, 0.10); color: var(--magenta); border: 1px solid var(--magenta); }}
    .m-feed {{ background: rgba(255, 128, 192, 0.10); color: var(--magenta); border: 1px solid var(--magenta); }}
    .m-widget {{ background: rgba(255, 128, 192, 0.10); color: var(--magenta); border: 1px solid var(--magenta); }}
    .m-type {{ background: rgba(255,255,255,0.05); color: #cbd5e1; border: 1px solid rgba(255,255,255,0.1); }}
    .open-link {{
      color: var(--magenta);
      font-size: 0.8rem;
      font-weight: 600;
      text-decoration: none;
      padding: 0.25rem 0.6rem;
      border-radius: var(--radius);
      border: 1px solid rgba(255,255,255,0.1);
      margin-left: 0.25rem;
    }}
    .open-link:hover {{ background: rgba(255,255,255,0.05); }}
    .sub-info {{ color: #64748b; font-size: 0.8rem; }}
    .work-info {{ margin-top: 0.5rem; font-size: 0.85rem; color: var(--muted); }}
    .work-info a {{ color: var(--magenta); }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="container">
      <span class="badge">Ecosistema Abierto Radar Cultural</span>
      <h1>Panel de Ingesta y Cosecha Harvester</h1>
      <p>Control central de recopilacion multiformato: Microdatos HTML, Feeds Abiertos y Widgets.</p>
    </div>
  </header>

  <main class="container">
    <div class="stats-grid">
      <div class="card-stat">
        <p class="num-stat">{Event.objects.count()}</p>
        <strong>Eventos en Radar</strong>
      </div>
      <div class="card-stat">
        <p class="num-stat">{places.count()}</p>
        <strong>Recintos Federados</strong>
      </div>
      <div class="card-stat">
        <p class="num-stat">3 / 3</p>
        <strong>Vias Demostradas</strong>
      </div>
    </div>

    <div class="sync-panel">
      <h3>Ejecutar Sincronizacion HTTP en Vivo</h3>
      <p>El motor Harvester hace peticiones HTTP reales a los sitios socios en el puerto 5000 (/teatro/ y /festival/). El evento del Museo llega via PUSH cuando pulsas el Widget en http://127.0.0.1:5000/museo/.</p>
      <button id="btn-sync-json" class="btn-sync" onclick="runSync('json')">Cosechar HTTP HTML + JSON-LD</button>
      <button id="btn-sync-csv" class="btn-sync" onclick="runSync('csv')">Cosechar HTTP HTML + CSV</button>
      <div id="sync-result"></div>
    </div>

    <h2>Cartelera Agregada y Datos Enlazados</h2>
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Evento</th>
            <th>Recinto (Place)</th>
            <th>Wikidata QID</th>
            <th>Fecha Inicio</th>
            <th>Formatos Abiertos</th>
          </tr>
        </thead>
        <tbody>
        """
        for ev in events:
            place_name = escape(ev.place.name) if ev.place else "No asignado"
            place_qid = escape(ev.place.wikidata_id) if (ev.place and ev.place.wikidata_id) else ""
            wikidata_link = f"<a href='https://www.wikidata.org/wiki/{place_qid}' target='_blank'>{place_qid}</a>" if place_qid else "<span class='sub-info'>N/A</span>"

            method_map = {
                'html_microdata': ('m-html', 'JSON-LD / Microdatos HTML'),
                'feed_json': ('m-feed', 'Feed JSON-LD'),
                'feed_csv': ('m-feed', 'Feed CSV'),
                'widget_push': ('m-widget', 'Widget Push'),
            }
            m_cls, m_label = method_map.get(ev.ingestion_method, ('m-type', escape(ev.ingestion_method or 'Manual')))
            method_badge = f"<span class='method-badge {m_cls}'>{m_label}</span>" if m_label else ""

            extra_badges = f"{method_badge}<span class='method-badge m-type'>{escape(ev.schema_type)}</span>"
            if ev.super_event_id:
                extra_badges += f" <span class='sub-info'>Sub-evento de: {escape(ev.super_event.title[:28])}...</span>"
            elif ev.sub_events.count() > 0:
                extra_badges += f" <span class='method-badge m-feed'>{ev.sub_events.count()} Sub-eventos</span>"

            work_info = ""
            if ev.work_performed_wikidata_id:
                w_qid = escape(ev.work_performed_wikidata_id)
                work_info += f"<div class='work-info'>Obra: <a href='https://www.wikidata.org/wiki/{w_qid}' target='_blank'>{escape(ev.work_performed_name)} ({w_qid})</a></div>"
            if ev.performer_name:
                if ev.performer_wikidata_id:
                    p_qid = escape(ev.performer_wikidata_id)
                    work_info += f"<div class='work-info'>Elenco: <a href='https://www.wikidata.org/wiki/{p_qid}' target='_blank'>{escape(ev.performer_name)} ({p_qid})</a></div>"
                else:
                    work_info += f"<div class='work-info'>Elenco: {escape(ev.performer_name)}</div>"
            if ev.parent_org_wikidata_id:
                po_qid = escape(ev.parent_org_wikidata_id)
                work_info += f"<div class='work-info'><small>(<a href='https://www.wikidata.org/wiki/{po_qid}' target='_blank'>{escape(ev.parent_org_name or po_qid)}</a>)</small></div>"

            safe_source = escape(ev.source_url)
            if ev.source_url.startswith(('http://', 'https://')):
                source_link = f"<a href='{safe_source}' target='_blank' class='open-link'>Fuente</a>"
            else:
                source_link = safe_source

            safe_slug = escape(ev.slug)
            safe_title = escape(ev.title)

            html += f"""
          <tr>
            <td>
              <div style="margin-bottom: 0.5rem;">{extra_badges}</div>
              <a href="/eventos/{safe_slug}/" target="_blank"><strong>{safe_title}</strong></a>{work_info}<br>
              <span class='sub-info'>Fuente: {source_link}</span>
            </td>
            <td>{place_name}</td>
            <td>{wikidata_link}</td>
            <td>{timezone.localtime(ev.starts_at).strftime('%Y-%m-%d %H:%M') if ev.starts_at else 'N/A'}</td>
            <td>
              <a href="/eventos/{safe_slug}/" target="_blank" class="open-link">Ficha Web</a>
              <a href="/api/v1/events/{safe_slug}/schema/" target="_blank" class="open-link">JSON-LD</a>
              <a href="/api/v1/events/{safe_slug}/schema.rdf" target="_blank" class="open-link">RDF/XML</a>
              <a href="/api/v1/events/{safe_slug}/calendar.ics" target="_blank" class="open-link">iCal</a>
            </td>
          </tr>
            """

        html += """
        </tbody>
      </table>
    </div>
  </main>

  <script>
    async function runSync(feedFormat = 'json') {
      const btnJson = document.getElementById('btn-sync-json');
      const btnCsv = document.getElementById('btn-sync-csv');
      const resBox = document.getElementById('sync-result');
      btnJson.disabled = true;
      btnCsv.disabled = true;
      resBox.style.display = 'block';
      resBox.style.background = 'rgba(255, 128, 192, 0.10)';
      resBox.style.color = '#FF0090';
      resBox.style.border = '1px solid #FF0090';
      resBox.textContent = 'Conectando via HTTP con los sitios socios (feed: ' + feedFormat + ')...';

      try {
        const resp = await fetch('/api/v1/harvester/run/?feed_format=' + encodeURIComponent(feedFormat), { method: 'POST' });
        const data = await resp.json();
        const hasErrors = data.errors && data.errors.length > 0;
        resBox.style.background = hasErrors ? 'rgba(255, 0, 144, 0.10)' : 'rgba(16, 185, 129, 0.10)';
        resBox.style.color = hasErrors ? '#FF0090' : '#34d399';
        resBox.style.border = hasErrors ? '1px solid rgba(255, 0, 144, 0.25)' : '1px solid rgba(16, 185, 129, 0.25)';

        let errorHtml = '';
        if (hasErrors) {
          errorHtml = '<br><strong>Avisos / Errores de conexion:</strong><br>' + data.errors.map(function(e) { return '&bull; ' + e; }).join('<br>');
        }
        const widgetInfo = data.methods['3_widget_push'];
        resBox.innerHTML = '<strong>' + (hasErrors ? 'Cosecha completada con avisos' : 'Sincronizacion HTTP Exitosa') + ':</strong><br>' +
          'Metodo 1 (HTML Microdatos): ' + data.methods['1_html_microdata'].found + ' encontrados (' + data.methods['1_html_microdata'].created + ' nuevos, ' + data.methods['1_html_microdata'].updated + ' act.)<br>' +
          'Metodo 2 (Feed ' + feedFormat.toUpperCase() + '): ' + data.methods['2_downloadable_feed'].found + ' encontrados (' + data.methods['2_downloadable_feed'].created + ' nuevos, ' + data.methods['2_downloadable_feed'].updated + ' act.)<br>' +
          'Metodo 3 (Widget Push): ' + widgetInfo.received_in_db + ' eventos en BD recibidos desde el museo<br>' +
          errorHtml +
          '<br><a href="javascript:location.reload()" style="display: inline-block; margin-top: 0.5rem;">Recargar tabla</a>';
      } catch (err) {
        resBox.style.background = 'rgba(255, 0, 144, 0.10)';
        resBox.style.color = '#FF0090';
        resBox.style.border = '1px solid rgba(255, 0, 144, 0.25)';
        resBox.textContent = 'Error durante la sincronizacion: ' + err;
      } finally {
        btnJson.disabled = false;
        btnCsv.disabled = false;
      }
    }
  </script>
</body>
</html>"""
        return HttpResponse(html)
