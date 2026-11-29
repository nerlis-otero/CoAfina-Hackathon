/**
 * Radar Cultural - Widget JS Embebible v1.0
 * Inspirado en el modelo de Hinto (Suiza) para publicacion y distribucion abierta de eventos.
 *
 * Uso:
 *   <div id="radar-event-widget"
 *        data-partner-name="Museo Universitario Casa de los Munecos"
 *        data-radar-api="http://127.0.0.1:8000">
 *   </div>
 *   <script src="radar-widget.js"></script>
 */

(function () {
  const container = document.getElementById('radar-event-widget');
  if (!container) return;

  const radarApi = container.getAttribute('data-radar-api') || 'http://127.0.0.1:8000';
  const partnerName = container.getAttribute('data-partner-name') || 'Socio Cultural';

  const magenta = '#FF0090';
  const rosa = '#FF80C0';
  const lila = '#C080FF';
  const azulMarino = '#000044';
  const texto = '#FFFFFF';
  const muted = '#C9C9C9';

  const style = document.createElement('style');
  style.textContent = `
    .rw-box {
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      border-radius: 24px;
      padding: 1.5rem;
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid transparent;
      background-image: linear-gradient(${azulMarino}, ${azulMarino}),
        linear-gradient(135deg, ${magenta}, ${lila});
      background-origin: border-box;
      background-clip: padding-box, border-box;
      box-shadow: 0 30px 60px -15px rgba(255, 0, 144, 0.35);
      color: ${texto};
      transition: transform 0.4s ease;
    }
    .rw-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid ${magenta};
      padding-bottom: 0.75rem;
      margin-bottom: 1rem;
    }
    .rw-title {
      font-size: 1.1rem;
      font-weight: 700;
      color: ${texto};
      margin: 0;
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }
    .rw-badge {
      background: rgba(255, 128, 192, 0.10);
      color: ${rosa};
      font-size: 0.7rem;
      padding: 0.25rem 0.65rem;
      border-radius: 24px;
      font-weight: 600;
      border: 1px solid ${rosa};
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .rw-status {
      font-size: 0.85rem;
      color: ${muted};
      margin-bottom: 1rem;
    }
    .rw-btn {
      background: linear-gradient(135deg, ${magenta} 0%, ${rosa} 100%);
      color: ${azulMarino};
      border: none;
      border-radius: 24px;
      padding: 0.7rem 1.2rem;
      font-weight: 700;
      cursor: pointer;
      transition: transform 0.3s ease, box-shadow 0.3s ease;
      font-size: 0.9rem;
      box-shadow: 0 10px 25px -5px rgba(255, 0, 144, 0.3);
    }
    .rw-btn:hover {
      transform: scale(1.05);
      box-shadow: 0 20px 40px -10px rgba(255, 0, 144, 0.5);
      filter: brightness(1.1);
    }
    .rw-btn-secondary {
      background: rgba(255, 255, 255, 0.04);
      color: ${muted};
      border: 1px solid ${magenta};
      margin-left: 0.5rem;
    }
    .rw-btn-secondary:hover {
      background: ${magenta};
      color: ${azulMarino};
    }
    .rw-preview-card {
      background: rgba(255, 255, 255, 0.02);
      border: 1px solid ${magenta};
      border-radius: 20px;
      padding: 1rem;
      margin-top: 1rem;
    }
    .rw-preview-card h4 {
      margin: 0 0 0.5rem 0;
      color: ${texto};
      font-size: 0.95rem;
    }
    .rw-preview-card p {
      margin: 0 0 0.5rem 0;
      font-size: 0.85rem;
      color: ${muted};
    }
    .rw-toast {
      display: none;
      padding: 0.75rem;
      border-radius: 20px;
      margin-top: 1rem;
      font-size: 0.85rem;
      font-weight: 500;
      border: 1px solid ${magenta};
    }
    .rw-toast-success {
      display: block;
      background: rgba(16, 185, 129, 0.10);
      color: #34d399;
    }
    .rw-toast-error {
      display: block;
      background: rgba(255, 0, 144, 0.10);
      color: ${magenta};
    }
  `;
  document.head.appendChild(style);

  container.innerHTML = `
    <div class="rw-box">
      <div class="rw-header">
        <h3 class="rw-title">
          <span>Radar Cultural Widget</span>
        </h3>
        <span class="rw-badge">Red Abierta</span>
      </div>
      <p class="rw-status">
        Publicacion directa desde <strong>${partnerName}</strong> hacia la red federada de Radar Cultural.
      </p>

      <div class="rw-preview-card">
        <h4>Exposicion Temporal: El Arte Virreinal en Puebla</h4>
        <p><strong>Lugar:</strong> Museo Universitario Casa de los Munecos (BUAP)</p>
        <p><strong>Permanencia:</strong> 01 Dic 2026 - 28 Feb 2027</p>
        <p><strong>Acceso:</strong> Gratuito estudiantes / $40 MXN publico general</p>
      </div>

      <div style="margin-top: 1.25rem;">
        <button id="rw-btn-sync" class="rw-btn">Publicar / Enviar a Radar Cultural</button>
        <button id="rw-btn-view" class="rw-btn rw-btn-secondary">Ver en Agenda Central</button>
      </div>

      <div id="rw-feedback" class="rw-toast"></div>
    </div>
  `;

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
          "sameAs": "https://www.wikidata.org/wiki/Q18635037",
          "parentOrganization": {
            "@type": "Organization",
            "name": "Benemérita Universidad Autónoma de Puebla (BUAP)",
            "sameAs": "https://www.wikidata.org/wiki/Q495032"
          }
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
        feedback.innerHTML = '<strong>Evento sincronizado con exito.</strong> Recibido por Radar Cultural (ID: ' + resData.event_id + '). <a href="' + radarApi + resData.schema_url + '" target="_blank">Ver JSON-LD</a>';
      } else {
        const errBody = await response.text();
        throw new Error('HTTP ' + response.status + ': ' + errBody);
      }
    } catch (err) {
      feedback.className = 'rw-toast rw-toast-error';
      feedback.innerHTML = '<strong>Error al enviar a Radar Cultural (' + radarApi + '):</strong> ' + err.message + '. Verifica que el agregador este corriendo en el puerto 8000.';
    } finally {
      btnSync.disabled = false;
      btnSync.textContent = 'Publicar / Enviar a Radar Cultural';
    }
  });
})();
