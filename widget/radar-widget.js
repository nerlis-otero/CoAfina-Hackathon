/**
 * Radar Cultural - Widget JS Embebible v1.2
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

  const paper = '#f8f2e7';
  const paperDeep = '#efe4d2';
  const ink = '#241a12';
  const inkSoft = '#4a3a2c';
  const cobalt = '#1e3a5f';
  const terracotta = '#a64b2a';
  const gold = '#b08a3e';
  const muted = '#6e5f4e';

  const style = document.createElement('style');
  style.textContent = `
    .rw-box {
      font-family: 'Newsreader', Georgia, 'Times New Roman', serif;
      color: ${ink};
      background: ${paper};
      border: 1px solid ${gold};
      padding: 1.35rem;
      box-shadow: 0 18px 36px -28px rgba(36, 26, 18, 0.55);
    }
    .rw-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      padding-bottom: 0.8rem;
      border-bottom: 1px solid rgba(176, 138, 62, 0.45);
      margin-bottom: 1rem;
    }
    .rw-title {
      display: flex;
      align-items: center;
      gap: 0.5rem;
      margin: 0;
      font-family: 'Fraunces', 'Iowan Old Style', Georgia, serif;
      font-size: 1.05rem;
      font-weight: 600;
      color: ${cobalt};
    }
    .rw-title::before {
      content: "";
      width: 10px;
      height: 10px;
      border: 2px solid ${cobalt};
      border-radius: 50%;
      box-shadow: 0 0 0 3px rgba(30, 58, 95, 0.12);
    }
    .rw-badge {
      font-family: 'Instrument Sans', 'Segoe UI', system-ui, sans-serif;
      font-size: 0.6rem;
      font-weight: 600;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: ${terracotta};
      border: 1px solid ${terracotta};
      padding: 0.22rem 0.5rem;
      white-space: nowrap;
    }
    .rw-status {
      margin: 0 0 1rem 0;
      font-size: 0.9rem;
      line-height: 1.55;
      color: ${inkSoft};
    }
    .rw-status strong { color: ${ink}; font-weight: 600; }
    .rw-preview-card {
      background: ${paperDeep};
      border-left: 3px solid ${terracotta};
      padding: 0.9rem 1rem;
    }
    .rw-preview-card h4 {
      margin: 0 0 0.45rem 0;
      font-family: 'Fraunces', Georgia, serif;
      font-size: 0.98rem;
      font-weight: 600;
      color: ${ink};
      line-height: 1.25;
    }
    .rw-preview-card p {
      margin: 0 0 0.3rem 0;
      font-size: 0.82rem;
      line-height: 1.5;
      color: ${inkSoft};
    }
    .rw-preview-card p:last-child { margin-bottom: 0; }
    .rw-preview-card strong {
      font-family: 'Instrument Sans', 'Segoe UI', system-ui, sans-serif;
      font-size: 0.66rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: ${muted};
      font-weight: 600;
    }
    .rw-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-top: 1.1rem;
    }
    .rw-btn {
      font-family: 'Instrument Sans', 'Segoe UI', system-ui, sans-serif;
      background: ${cobalt};
      color: #f8f2e7;
      border: 1px solid ${cobalt};
      padding: 0.62rem 0.95rem;
      font-size: 0.78rem;
      font-weight: 600;
      letter-spacing: 0.02em;
      cursor: pointer;
      transition: background 0.2s ease, transform 0.2s ease;
    }
    .rw-btn:hover { background: #152a45; transform: translateY(-1px); }
    .rw-btn:disabled { opacity: 0.55; cursor: not-allowed; transform: none; }
    .rw-btn-secondary {
      background: transparent;
      color: ${terracotta};
      border-color: ${terracotta};
    }
    .rw-btn-secondary:hover { background: rgba(166, 75, 42, 0.10); }
    .rw-toast {
      display: none;
      margin-top: 0.9rem;
      padding: 0.7rem 0.85rem;
      font-family: 'Instrument Sans', 'Segoe UI', system-ui, sans-serif;
      font-size: 0.78rem;
      line-height: 1.55;
      border: 1px solid transparent;
    }
    .rw-toast strong { font-weight: 600; }
    .rw-toast a { color: inherit; text-decoration: underline; }
    .rw-toast-success {
      display: block;
      background: rgba(31, 107, 69, 0.10);
      border-color: rgba(31, 107, 69, 0.35);
      color: #1f6b45;
    }
    .rw-toast-error {
      display: block;
      background: rgba(166, 75, 42, 0.10);
      border-color: rgba(166, 75, 42, 0.4);
      color: ${terracotta};
    }

    /* Movimiento: llegada del widget, pulso de radar mientras envía,
       sello de "Publicado" al confirmar y sacudida breve si falla. */
    .rw-box { animation: rw-arrive 0.7s cubic-bezier(0.16, 1, 0.3, 1) both; }
    .rw-preview-card { position: relative; overflow: hidden; animation: rw-arrive 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.12s both; }
    @keyframes rw-arrive { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }

    .rw-title { position: relative; }
    .rw-pulse {
      position: absolute;
      left: -2px;
      top: 50%;
      width: 14px;
      height: 14px;
      margin-top: -7px;
      border-radius: 50%;
      border: 1px solid ${cobalt};
      opacity: 0;
      pointer-events: none;
    }
    .rw-sending .rw-pulse { animation: rw-ping 1.2s cubic-bezier(0.16, 1, 0.3, 1) infinite; }
    .rw-sending .rw-pulse + .rw-pulse { animation-delay: 0.4s; }
    @keyframes rw-ping {
      0% { opacity: 0.8; transform: scale(1); }
      100% { opacity: 0; transform: scale(3.4); }
    }

    .rw-btn { position: relative; overflow: hidden; }
    .rw-btn:active:not(:disabled) { transform: scale(0.97); transition-duration: 0.08s; }
    .rw-btn:focus-visible { outline: 2px solid ${gold}; outline-offset: 2px; }
    .rw-sending #rw-btn-sync::after {
      content: "";
      position: absolute;
      left: 0;
      bottom: 0;
      height: 2px;
      width: 40%;
      background: ${gold};
      animation: rw-scan 1.1s cubic-bezier(0.65, 0, 0.35, 1) infinite;
    }
    @keyframes rw-scan { from { transform: translateX(-100%); } to { transform: translateX(260%); } }

    .rw-stamp {
      position: absolute;
      right: 0.8rem;
      top: 50%;
      padding: 0.3rem 0.6rem;
      border: 2px solid #1f6b45;
      color: #1f6b45;
      font-family: 'Instrument Sans', 'Segoe UI', system-ui, sans-serif;
      font-size: 0.62rem;
      font-weight: 700;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      background: rgba(248, 242, 231, 0.85);
      opacity: 0;
      transform: translateY(-50%) rotate(-9deg) scale(1.7);
      pointer-events: none;
    }
    .rw-published .rw-stamp { animation: rw-stamp 0.55s cubic-bezier(0.2, 0, 0, 1) both; }
    @keyframes rw-stamp {
      0% { opacity: 0; transform: translateY(-50%) rotate(-9deg) scale(1.7); }
      60% { opacity: 1; transform: translateY(-50%) rotate(-9deg) scale(0.96); }
      100% { opacity: 0.92; transform: translateY(-50%) rotate(-9deg) scale(1); }
    }
    .rw-toast-success, .rw-toast-error { animation: rw-toast-in 0.45s cubic-bezier(0.16, 1, 0.3, 1) both; }
    @keyframes rw-toast-in { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: none; } }
    .rw-box.rw-failed { animation: rw-shake 0.4s cubic-bezier(0.36, 0, 0.66, 1) both; }
    @keyframes rw-shake {
      0%, 100% { transform: none; }
      20% { transform: translateX(-5px); }
      45% { transform: translateX(4px); }
      70% { transform: translateX(-2px); }
    }

    @media (prefers-reduced-motion: reduce) {
      .rw-box, .rw-preview-card, .rw-box.rw-failed { animation: rw-fade 0.3s ease-out both; }
      .rw-sending .rw-pulse { animation: none; opacity: 0.6; }
      .rw-sending #rw-btn-sync::after { animation: none; width: 100%; opacity: 0.6; }
      .rw-published .rw-stamp { animation: rw-fade 0.3s ease-out both; transform: translateY(-50%) rotate(-9deg); }
      .rw-toast-success, .rw-toast-error { animation: rw-fade 0.3s ease-out both; }
      .rw-btn:hover, .rw-btn:active:not(:disabled) { transform: none; }
    }
    @keyframes rw-fade { from { opacity: 0; } to { opacity: 1; } }
  `;
  document.head.appendChild(style);

  container.innerHTML = `
    <div class="rw-box">
      <div class="rw-header">
        <h3 class="rw-title"><span class="rw-pulse" aria-hidden="true"></span><span class="rw-pulse" aria-hidden="true"></span>Radar Cultural</h3>
        <span class="rw-badge">Widget abierto</span>
      </div>
      <p class="rw-status">
        Ficha lista para publicar desde <strong>${partnerName}</strong> hacia la red federada.
      </p>

      <div class="rw-preview-card">
        <h4>El Arte Virreinal y Novohispano en Puebla</h4>
        <p><strong>Lugar</strong> Museo Universitario Casa de los Muñecos (BUAP)</p>
        <p><strong>Permanencia</strong> 01 dic 2026 — 28 feb 2027</p>
        <p><strong>Acceso</strong> Gratuito para estudiantes · $40 MXN público general</p>
        <span class="rw-stamp" aria-hidden="true">Publicado</span>
      </div>

      <div class="rw-actions">
        <button id="rw-btn-sync" class="rw-btn" type="button">Publicar en Radar Cultural</button>
        <button id="rw-btn-view" class="rw-btn rw-btn-secondary" type="button">Ver agenda central</button>
      </div>

      <div id="rw-feedback" class="rw-toast" role="status" aria-live="polite"></div>
    </div>
  `;

  const btnSync = document.getElementById('rw-btn-sync');
  const btnView = document.getElementById('rw-btn-view');
  const feedback = document.getElementById('rw-feedback');
  const box = container.querySelector('.rw-box');

  // Construye el mensaje con nodos DOM para que el texto del servidor nunca se interprete como HTML.
  const showFeedback = (kind, title, text, link) => {
    feedback.className = 'rw-toast';
    void feedback.offsetWidth; // reinicia la animación de entrada en envíos repetidos
    feedback.className = 'rw-toast rw-toast-' + kind;
    feedback.replaceChildren();
    const strong = document.createElement('strong');
    strong.textContent = title;
    feedback.append(strong, ' ' + text);
    if (link) {
      const a = document.createElement('a');
      a.href = link.href;
      a.target = '_blank';
      a.rel = 'noopener';
      a.textContent = link.label;
      feedback.append(' ', a);
    }
  };

  btnView.addEventListener('click', () => {
    window.open(`${radarApi}/api/v1/events/`, '_blank');
  });

  btnSync.addEventListener('click', async () => {
    btnSync.disabled = true;
    btnSync.textContent = 'Enviando datos abiertos…';
    feedback.className = 'rw-toast';
    box.classList.remove('rw-published', 'rw-failed');
    box.classList.add('rw-sending');

    const payload = {
      method: 'widget',
      partner: partnerName,
      source_url: window.location.href,
      event: {
        '@context': 'https://schema.org',
        '@type': 'ExhibitionEvent',
        '@id': 'urn:museobuap:exposicion:arte-virreinal',
        name: 'El Arte Virreinal y Novohispano en Puebla',
        description: 'Muestra curatorial de más de 80 piezas pictóricas y escultóricas de los siglos XVII y XVIII.',
        startDate: '2026-12-01T10:00:00-06:00',
        endDate: '2027-02-28T18:00:00-06:00',
        location: {
          '@type': 'Place',
          name: 'Museo Universitario Casa de los Muñecos BUAP',
          sameAs: 'https://www.wikidata.org/wiki/Q18635037',
          address: '2 Norte 2, Centro Histórico, Puebla, Pue.',
        },
        organizer: {
          '@type': 'Organization',
          name: partnerName,
          sameAs: 'https://www.wikidata.org/wiki/Q18635037',
          parentOrganization: {
            '@type': 'Organization',
            name: 'Benemérita Universidad Autónoma de Puebla (BUAP)',
            sameAs: 'https://www.wikidata.org/wiki/Q495032',
          },
        },
        offers: {
          '@type': 'Offer',
          price: '40.00',
          priceCurrency: 'MXN',
        },
      },
    };

    try {
      const response = await fetch(`${radarApi}/api/v1/harvester/widget-submit/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (response.ok) {
        const resData = await response.json();
        box.classList.add('rw-published');
        showFeedback(
          'success',
          'Exposición publicada.',
          'Radar Cultural recibió la ficha (ID: ' + resData.event_id + ').',
          resData.schema_url ? { href: radarApi + resData.schema_url, label: 'Ver JSON-LD' } : null,
        );
      } else {
        const errBody = await response.text();
        throw new Error('HTTP ' + response.status + ': ' + errBody);
      }
    } catch (err) {
      void box.offsetWidth;
      box.classList.add('rw-failed');
      showFeedback(
        'error',
        'No se pudo publicar.',
        err.message + '. Verifica que el agregador esté disponible en ' + radarApi + '.',
      );
    } finally {
      box.classList.remove('rw-sending');
      btnSync.disabled = false;
      btnSync.textContent = 'Publicar en Radar Cultural';
    }
  });
})();
