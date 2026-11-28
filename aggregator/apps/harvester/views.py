import json
from django.http import JsonResponse, HttpResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from apps.events.models import Event
from apps.catalog.models import Place
from .services.widget_receiver import process_widget_submission
from .services.engine import run_full_harvest


@method_decorator(csrf_exempt, name='dispatch')
class WidgetSubmitView(View):
    def post(self, request, *args, **kwargs):
        try:
            payload = json.loads(request.body.decode('utf-8'))
            result = process_widget_submission(payload)
            return JsonResponse(result, status=200)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class HarvesterRunView(View):
    def post(self, request, *args, **kwargs):
        partner_url = request.GET.get('partner_url', 'http://127.0.0.1:5000')
        results = run_full_harvest(partner_base_url=partner_url)
        return JsonResponse(results, status=200)

    def get(self, request, *args, **kwargs):
        # Permitir ejecución también por GET para facil demostración desde navegador
        partner_url = request.GET.get('partner_url', 'http://127.0.0.1:5000')
        results = run_full_harvest(partner_base_url=partner_url)
        return JsonResponse(results, status=200)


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
      <h3>⚡ Ejecutar Sincronización en Vivo</h3>
      <p>Al pulsar este botón, el motor <code>Harvester</code> contacta a los 3 sitios socios, extrae los microdatos, descarga los feeds y actualiza el grafo semántico sin duplicar:</p>
      <button id="btn-sync" onclick="runSync()" style="font-size: 1.1rem; padding: 0.75rem 2rem;">🚀 Sincronizar los 3 Métodos Ahora</button>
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
            place_name = ev.place.name if ev.place else "No asignado"
            wikidata_link = f"<a href='https://www.wikidata.org/wiki/{ev.place.wikidata_id}' target='_blank'>🏛️ {ev.place.wikidata_id}</a>" if (ev.place and ev.place.wikidata_id) else "<span style='color: #94a3b8;'>N/A</span>"
            
            extra_badges = f"<span class='badge b-blue'>{ev.schema_type}</span>"
            if ev.super_event_id:
                extra_badges += f" <small style='color:#0284c7;'>↳ Sub-evento de: {ev.super_event.title[:28]}...</small>"
            elif ev.sub_events.count() > 0:
                extra_badges += f" <span class='badge b-green'>📂 {ev.sub_events.count()} Sub-eventos</span>"
            
            work_info = ""
            if ev.work_performed_wikidata_id:
                work_info += f"<br><small>🎭 Obra: <a href='https://www.wikidata.org/wiki/{ev.work_performed_wikidata_id}' target='_blank'>{ev.work_performed_name} ({ev.work_performed_wikidata_id})</a></small>"
            if ev.performer_wikidata_id:
                work_info += f"<br><small>👥 Elenco: <a href='https://www.wikidata.org/wiki/{ev.performer_wikidata_id}' target='_blank'>{ev.performer_name} ({ev.performer_wikidata_id})</a></small>"

            html += f"""
          <tr>
            <td>
              {extra_badges}<br>
              <a href="/eventos/{ev.slug}/" target="_blank"><strong>{ev.title}</strong></a>{work_info}<br>
              <small style="color: #64748b;">Procedencia: {ev.source_url}</small>
            </td>
            <td>{place_name}</td>
            <td>{wikidata_link}</td>
            <td>{ev.starts_at.strftime('%Y-%m-%d %H:%M') if ev.starts_at else 'N/A'}</td>
            <td>
              <a href="/eventos/{ev.slug}/" target="_blank" class="badge" style="background:#f1f5f9;color:#0f172a;">Ficha Web</a>
              <a href="/api/v1/events/{ev.slug}/schema/" target="_blank" class="badge b-blue">JSON-LD</a>
              <a href="/api/v1/events/{ev.slug}/schema.rdf" target="_blank" class="badge b-green">RDF/XML</a>
              <a href="/api/v1/events/{ev.slug}/calendar.ics" target="_blank" class="badge b-pink">iCal</a>
            </td>
          </tr>
            """

        html += """
        </tbody>
      </table>
    </div>
  </main>

  <script>
    async function runSync() {
      const btn = document.getElementById('btn-sync');
      const resBox = document.getElementById('sync-result');
      btn.disabled = true;
      btn.textContent = 'Cosechando datos de los 3 socios...';
      resBox.style.display = 'block';
      resBox.style.background = '#eff6ff';
      resBox.style.color = '#1e3a8a';
      resBox.textContent = 'Contactando fuentes e ingiriendo datos...';

      try {
        const resp = await fetch('/api/v1/harvester/run/', { method: 'POST' });
        const data = await resp.json();
        resBox.style.background = '#dcfce7';
        resBox.style.color = '#14532d';
        resBox.innerHTML = `✅ <strong>Sincronización Exitosa:</strong><br>` +
          `• Total procesados: ${data.total_found}<br>` +
          `• Nuevos creados: ${data.total_created}<br>` +
          `• Actualizados: ${data.total_updated}<br>` +
          `• Método 1 (Microdatos): ${data.methods['1_html_microdata'].created + data.methods['1_html_microdata'].updated} eventos<br>` +
          `• Método 2 (Feeds): ${data.methods['2_downloadable_feed'].created + data.methods['2_downloadable_feed'].updated} eventos<br>` +
          `• Método 3 (Widget): ${data.methods['3_widget_push'].created + data.methods['3_widget_push'].updated} eventos<br>` +
          `<a href='javascript:location.reload()' style='display: inline-block; margin-top: 0.5rem;'>🔄 Recargar tabla</a>`;
      } catch (err) {
        resBox.style.background = '#fee2e2';
        resBox.style.color = '#7f1d1d';
        resBox.textContent = 'Error durante la sincronización: ' + err;
      } finally {
        btn.disabled = false;
        btn.textContent = '🚀 Sincronizar los 3 Métodos Ahora';
      }
    }
  </script>
</body>
</html>"""
        return HttpResponse(html)
