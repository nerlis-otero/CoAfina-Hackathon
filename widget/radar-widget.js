/**
 * Radar Cultural - Widget JS Embebible v1.0
 * Inspirado en el modelo de Hinto (Suiza) para publicación y distribución abierta de eventos.
 * 
 * Uso:
 *   <div id="radar-event-widget" 
 *        data-partner-name="Museo Universitario Casa de los Muñecos" 
 *        data-radar-api="http://127.0.0.1:8000">
 *   </div>
 *   <script src="radar-widget.js"></script>
 */

(function () {
  const container = document.getElementById('radar-event-widget');
  if (!container) return;

  const radarApi = container.getAttribute('data-radar-api') || 'http://127.0.0.1:8000';
  const partnerName = container.getAttribute('data-partner-name') || 'Socio Cultural';

  // Inyectar estilos limpios
  const style = document.createElement('style');
  style.textContent = `
    .rw-box { font-family: system-ui, -apple-system, sans-serif; border: 2px solid #e2e8f0; border-radius: 12px; padding: 1.5rem; background: #ffffff; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }
    .rw-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #f1f5f9; padding-bottom: 0.75rem; margin-bottom: 1rem; }
    .rw-title { font-size: 1.15rem; font-weight: 700; color: #1e293b; margin: 0; display: flex; align-items: center; gap: 0.5rem; }
    .rw-badge { background: #fee2e2; color: #991b1b; font-size: 0.75rem; padding: 0.2rem 0.6rem; border-radius: 9999px; font-weight: 600; }
    .rw-status { font-size: 0.85rem; color: #64748b; margin-bottom: 1rem; }
    .rw-btn { background: #8b0000; color: #ffffff; border: none; border-radius: 6px; padding: 0.6rem 1.2rem; font-weight: 600; cursor: pointer; transition: background 0.2s; font-size: 0.9rem; }
    .rw-btn:hover { background: #6b0000; }
    .rw-btn-secondary { background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; margin-left: 0.5rem; }
    .rw-btn-secondary:hover { background: #e2e8f0; }
    .rw-preview-card { background: #fafafa; border: 1px solid #e5e5e5; border-radius: 8px; padding: 1rem; margin-top: 1rem; }
    .rw-preview-card h4 { margin: 0 0 0.5rem 0; color: #0f172a; font-size: 1rem; }
    .rw-preview-card p { margin: 0 0 0.5rem 0; font-size: 0.85rem; color: #475569; }
    .rw-toast { display: none; padding: 0.75rem; border-radius: 6px; margin-top: 1rem; font-size: 0.85rem; font-weight: 500; }
    .rw-toast-success { display: block; background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; }
    .rw-toast-error { display: block; background: #fee2e2; color: #991b1b; border: 1px solid #fecaca; }
  `;
  document.head.appendChild(style);

  // Renderizar la interfaz del widget
  container.innerHTML = `
    <div class="rw-box">
      <div class="rw-header">
        <h3 class="rw-title">
          <span>📡 Radar Cultural Widget</span>
        </h3>
        <span class="rw-badge">Conectado a Red Abierta</span>
      </div>
      <p class="rw-status">
        Publicación directa desde <strong>${partnerName}</strong> hacia la red federada de Radar Cultural.
      </p>

      <div class="rw-preview-card">
        <h4>Exposición Temporal: "El Arte Virreinal en Puebla"</h4>
        <p><strong>Lugar:</strong> Museo Universitario Casa de los Muñecos (BUAP)</p>
        <p><strong>Permanencia:</strong> 01 Dic 2026 - 28 Feb 2027</p>
        <p><strong>Acceso:</strong> Gratuito estudiantes / $40 MXN público general</p>
      </div>

      <div style="margin-top: 1.25rem;">
        <button id="rw-btn-sync" class="rw-btn">⚡ Publicar / Enviar a Radar Cultural</button>
        <button id="rw-btn-view" class="rw-btn rw-btn-secondary">📋 Ver en Agenda Central</button>
      </div>

      <div id="rw-feedback" class="rw-toast"></div>
    </div>
  `;

  // Manejador del botón publicar
  const btnSync = document.getElementById('rw-btn-sync');
  const btnView = document.getElementById('rw-btn-view');
  const feedback = document.getElementById('rw-feedback');

  btnView.addEventListener('click', () => {
    window.open(`${radarApi}/api/v1/events/`, '_blank');
  });

  btnSync.addEventListener('click', async () => {
    btnSync.disabled = true;
    btnSync.textContent = 'Enviando datos abiertos...';
    feedback.className = 'rw-toast';

    const payload = {
      method: "widget",
      partner: partnerName,
      source_url: window.location.href,
      event: {
        "@context": "https://schema.org",
        "@type": "ExhibitionEvent",
        "@id": "urn:museobuap:exposicion:arte-virreinal",
        "name": "El Arte Virreinal y Novohispano en Puebla",
        "description": "Muestra curatorial de más de 80 piezas pictóricas y escultóricas de los siglos XVII y XVIII.",
        "startDate": "2026-12-01T10:00:00-06:00",
        "endDate": "2027-02-28T18:00:00-06:00",
        "location": {
          "@type": "Place",
          "name": "Museo Universitario Casa de los Muñecos BUAP",
          "sameAs": "https://www.wikidata.org/wiki/Q18635037",
          "address": "2 Norte 2, Centro Histórico, Puebla, Pue."
        },
        "organizer": {
          "@type": "Organization",
          "name": partnerName,
          "sameAs": "https://www.wikidata.org/wiki/Q495032"
        },
        "offers": {
          "@type": "Offer",
          "price": "40.00",
          "priceCurrency": "MXN"
        }
      }
    };

    try {
      const response = await fetch(`${radarApi}/api/v1/harvester/widget-submit/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      if (response.ok) {
        const resData = await response.json();
        feedback.className = 'rw-toast rw-toast-success';
        feedback.innerHTML = `✅ <strong>¡Evento sincronizado con éxito!</strong> Recibido por Radar Cultural (${resData.action}, ID: ${resData.event_id}). <a href="${radarApi}${resData.schema_url}" target="_blank">Ver JSON-LD</a>`;
      } else {
        const errBody = await response.text();
        throw new Error(`HTTP ${response.status}: ${errBody}`);
      }
    } catch (err) {
      feedback.className = 'rw-toast rw-toast-error';
      feedback.innerHTML = `❌ <strong>Error al enviar a Radar Cultural (${radarApi}):</strong> ${err.message}. Verifica que el agregador esté corriendo en el puerto 8000.`;
    } finally {
      btnSync.disabled = false;
      btnSync.textContent = '⚡ Publicar / Enviar a Radar Cultural';
    }
  });
})();
