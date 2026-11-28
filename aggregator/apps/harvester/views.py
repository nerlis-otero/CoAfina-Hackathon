import json
from django.http import JsonResponse, HttpResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils.html import escape

from apps.events.models import Event
from apps.catalog.models import Place
from .services.widget_receiver import process_widget_submission
from .services.engine import run_full_harvest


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
        partner_url = request.GET.get('partner_url', 'http://127.0.0.1:5000')
        feed_format = request.GET.get('feed_format', 'json')
        results = run_full_harvest(partner_base_url=partner_url, feed_format=feed_format)
        return _cors_response(JsonResponse(results, status=200))

    def get(self, request, *args, **kwargs):
        partner_url = request.GET.get('partner_url', 'http://127.0.0.1:5000')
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
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css">
  <style>
    :root {{ --pico-font-family: 'Segoe UI', system-ui, sans-serif; --pico-primary: #8b0000; }}
    header.hero {{ background: linear-gradient(135deg, #111827 0%, #1f2937 100%); color: white; padding: 2.5rem 1rem; border-radius: 0 0 1rem 1rem; margin-bottom: 2rem; }}
    .badge {{ padding: 0.2rem 0.6rem; border-radius: 9999px; font-size: 0.75rem; font-weight: bold; }}
    .b-blue {{ background: #dbeafe; color: #1e40af; }}
    .b-green {{ background: #dcfce7; color: #166534; }}
    .b-pink {{ background: #fce7f3; color: #9d174d; }}
    .card-stat {{ border: 1px solid #e5e7eb; border-radius: 8px; padding: 1.25rem; background: white; text-align: center; }}
    .num-stat {{ font-size: 2.5rem; font-weight: bold; color: #8b0000; margin: 0; }}
    .table-responsive {{ overflow-x: auto; }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="container">
      <span class="badge b-green">Ecosistema Abierto • Radar Cultural</span>
      <h1>📡 Panel de Ingesta y Cosecha (Harvester)</h1>
      <p>Control central de recopilación multiformato: Microdatos HTML, Feeds Abiertos y Widgets.</p>
    </div>
  </header>

  <main class="container">
    <div class="grid" style="margin-bottom: 2rem;">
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
        <strong>Vías Demostradas</strong>
      </div>
    </div>

    <article style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 1.5rem; margin-bottom: 2rem;">
      <h3>⚡ Ejecutar Sincronización HTTP en Vivo</h3>
      <p>Al pulsar estos botones, el motor <code>Harvester</code> hace peticiones HTTP reales a los sitios socios en el puerto 5000 (<code>/teatro/</code> y <code>/festival/</code>). El evento del Museo llega vía PUSH cuando pulsas el Widget en <code>http://127.0.0.1:5000/museo/</code>.</p>
      <div style="display: flex; gap: 0.75rem; flex-wrap: wrap;">
        <button id="btn-sync-json" onclick="runSync('json')" style="font-size: 1rem; padding: 0.65rem 1.5rem;">🚀 Cosechar HTTP (HTML + JSON-LD)</button>
        <button id="btn-sync-csv" onclick="runSync('csv')" class="secondary" style="font-size: 1rem; padding: 0.65rem 1.5rem;">📊 Cosechar HTTP (HTML + CSV)</button>
      </div>
      <div id="sync-result" style="display: none; margin-top: 1rem; padding: 1rem; border-radius: 6px; font-family: monospace; font-size: 0.9rem;"></div>
    </article>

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
            wikidata_link = f"<a href='https://www.wikidata.org/wiki/{place_qid}' target='_blank'>🏛️ {place_qid}</a>" if place_qid else "<span style='color: #94a3b8;'>N/A</span>"
            
            method_labels = {
                'html_microdata': ('JSON-LD / Microdatos HTML', 'b-blue'),
                'feed_json': ('Feed JSON-LD', 'b-green'),
                'feed_csv': ('Feed CSV', 'b-green'),
                'widget_push': ('Widget Push', 'b-pink'),
            }
            m_label, m_cls = method_labels.get(ev.ingestion_method, (escape(ev.ingestion_method or 'Manual'), ''))
            method_badge = f"<span class='badge {m_cls}'>📡 {m_label}</span> " if m_label else ""

            extra_badges = f"{method_badge}<span class='badge b-blue'>{escape(ev.schema_type)}</span>"
            if ev.super_event_id:
                extra_badges += f" <small style='color:#0284c7;'>↳ Sub-evento de: {escape(ev.super_event.title[:28])}...</small>"
            elif ev.sub_events.count() > 0:
                extra_badges += f" <span class='badge b-green'>📂 {ev.sub_events.count()} Sub-eventos</span>"
            
            work_info = ""
            if ev.work_performed_wikidata_id:
                w_qid = escape(ev.work_performed_wikidata_id)
                work_info += f"<br><small>🎭 Obra: <a href='https://www.wikidata.org/wiki/{w_qid}' target='_blank'>{escape(ev.work_performed_name)} ({w_qid})</a></small>"
            if ev.performer_name:
                if ev.performer_wikidata_id:
                    p_qid = escape(ev.performer_wikidata_id)
                    work_info += f"<br><small>👥 Elenco: <a href='https://www.wikidata.org/wiki/{p_qid}' target='_blank'>{escape(ev.performer_name)} ({p_qid})</a></small>"
                else:
                    work_info += f"<br><small>👥 Elenco: {escape(ev.performer_name)}</small>"
            if ev.parent_org_wikidata_id:
                po_qid = escape(ev.parent_org_wikidata_id)
                work_info += f" <small>(<a href='https://www.wikidata.org/wiki/{po_qid}' target='_blank'>{escape(ev.parent_org_name or po_qid)}</a>)</small>"

            safe_source = escape(ev.source_url)
            if ev.source_url.startswith(('http://', 'https://')):
                source_link = f"<a href='{safe_source}' target='_blank'>{safe_source}</a>"
            else:
                source_link = safe_source

            safe_slug = escape(ev.slug)
            safe_title = escape(ev.title)

            html += f"""
          <tr>
            <td>
              {extra_badges}<br>
              <a href="/eventos/{safe_slug}/" target="_blank"><strong>{safe_title}</strong></a>{work_info}<br>
              <small style="color: #64748b;">Fuente: {source_link}</small>
            </td>
            <td>{place_name}</td>
            <td>{wikidata_link}</td>
            <td>{ev.starts_at.strftime('%Y-%m-%d %H:%M') if ev.starts_at else 'N/A'}</td>
            <td>
              <a href="/eventos/{safe_slug}/" target="_blank" class="badge" style="background:#f1f5f9;color:#0f172a;">Ficha Web</a>
              <a href="/api/v1/events/{safe_slug}/schema/" target="_blank" class="badge b-blue">JSON-LD</a>
              <a href="/api/v1/events/{safe_slug}/schema.rdf" target="_blank" class="badge b-green">RDF/XML</a>
              <a href="/api/v1/events/{safe_slug}/calendar.ics" target="_blank" class="badge b-pink">iCal</a>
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
      resBox.style.background = '#eff6ff';
      resBox.style.color = '#1e3a8a';
      resBox.textContent = `Conectando vía HTTP con los sitios socios (feed: ${feedFormat})...`;

      try {
        const resp = await fetch(`/api/v1/harvester/run/?feed_format=${feedFormat}`, { method: 'POST' });
        const data = await resp.json();
        const hasErrors = data.errors && data.errors.length > 0;
        resBox.style.background = hasErrors ? '#fef3c7' : '#dcfce7';
        resBox.style.color = hasErrors ? '#92400e' : '#14532d';
        
        let errorHtml = '';
        if (hasErrors) {
          errorHtml = `<br><strong>⚠️ Avisos / Errores de conexión:</strong><br>` + data.errors.map(e => `• ${e}`).join('<br>');
        }
        const widgetInfo = data.methods['3_widget_push'];
        resBox.innerHTML = `<strong>${hasErrors ? '⚠️ Cosecha completada con avisos' : '✅ Sincronización HTTP Exitosa'}:</strong><br>` +
          `• Método 1 (HTML Microdatos): ${data.methods['1_html_microdata'].found} encontrados (${data.methods['1_html_microdata'].created} nuevos, ${data.methods['1_html_microdata'].updated} act.)<br>` +
          `• Método 2 (Feed ${feedFormat.toUpperCase()}): ${data.methods['2_downloadable_feed'].found} encontrados (${data.methods['2_downloadable_feed'].created} nuevos, ${data.methods['2_downloadable_feed'].updated} act.)<br>` +
          `• Método 3 (Widget Push): ${widgetInfo.received_in_db} eventos en BD recibidos desde el museo<br>` +
          errorHtml +
          `<br><a href='javascript:location.reload()' style='display: inline-block; margin-top: 0.5rem;'>🔄 Recargar tabla</a>`;
      } catch (err) {
        resBox.style.background = '#fee2e2';
        resBox.style.color = '#7f1d1d';
        resBox.textContent = '❌ Error durante la sincronización: ' + err;
      } finally {
        btnJson.disabled = false;
        btnCsv.disabled = false;
      }
    }
  </script>
</body>
</html>"""
        return HttpResponse(html)
