/* Radar Cultural · movimiento compartido del agregador. */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');

  // Cambio de tema revelado en círculo desde el interruptor (si el navegador
  // soporta View Transitions y no se pidió movimiento reducido).
  window.radarSwitchTheme = (apply, origin) => {
    if (!document.startViewTransition || reduce.matches || !origin) {
      apply();
      return;
    }
    const rect = origin.getBoundingClientRect();
    const root = document.documentElement;
    root.style.setProperty('--vt-x', rect.left + rect.width / 2 + 'px');
    root.style.setProperty('--vt-y', rect.top + rect.height / 2 + 'px');
    root.classList.add('theme-vt');
    const transition = document.startViewTransition(apply);
    transition.finished.finally(() => root.classList.remove('theme-vt'));
  };

  // Título compartido agenda → ficha: solo el evento pulsado recibe el nombre
  // de transición, justo antes de navegar. Al volver, se restaura en el mismo
  // evento para que el título regrese a su fila.
  const VT_KEY = 'radar-vt-slug';
  document.addEventListener('click', (event) => {
    const link = event.target.closest('.agenda-item a');
    if (!link) return;
    const item = link.closest('[data-vt-slug]');
    document.querySelectorAll('[data-vt-title]').forEach((h) => { h.style.viewTransitionName = ''; });
    const title = item && item.querySelector('[data-vt-title]');
    if (title) title.style.viewTransitionName = 'event-title';
    try { sessionStorage.setItem(VT_KEY, item ? item.dataset.vtSlug : ''); } catch (_) {}
  });
  window.addEventListener('pagereveal', () => {
    let slug = '';
    try { slug = sessionStorage.getItem(VT_KEY) || ''; } catch (_) {}
    if (!slug) return;
    const item = [...document.querySelectorAll('[data-vt-slug]')].find((li) => li.dataset.vtSlug === slug);
    const title = item && item.querySelector('[data-vt-title]');
    if (title) title.style.viewTransitionName = 'event-title';
  });
  window.addEventListener('pageshow', () => {
    // Tras volver, libera el nombre para que otro evento pueda usarlo.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      document.querySelectorAll('[data-vt-title]').forEach((h) => { h.style.viewTransitionName = ''; });
    }));
  });

  // Contadores que suben hasta su valor real.
  const countUp = (el) => {
    const target = Number(el.dataset.countTo);
    if (!Number.isFinite(target) || target <= 0 || reduce.matches) return;
    const duration = Math.min(1400, 500 + target * 60);
    const start = performance.now();
    const step = (now) => {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 4);
      el.textContent = String(Math.round(target * eased));
      if (t < 1) requestAnimationFrame(step);
    };
    el.textContent = '0';
    requestAnimationFrame(step);
  };
  document.querySelectorAll('[data-count-to]').forEach(countUp);
})();
