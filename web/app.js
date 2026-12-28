/* ═══════════════════════════════════════════════════════════════════════════
   CARBON LAUNCHER — Monochrome Liquid Glass SPA Controller
   ═══════════════════════════════════════════════════════════════════════════ */

const ICONS = {
  home: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 10v10h14V10"/></svg>`,
  globe: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>`,
  sparkles: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16z"/></svg>`,
  layers: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>`,
  sliders: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></svg>`,
  package: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>`,
  play: `<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="6 4 20 12 6 20 6 4"/></svg>`,
  refresh: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>`,
  folder: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>`,
  contrast: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 0 0 18V3z" fill="currentColor"/></svg>`,
  search: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>`,
  zap: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>`,
  shield: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
  cpu: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/></svg>`,
  code: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>`,
  flame: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.07-2.14-.22-4.05 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.15.43-2.29 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></svg>`,
  grid: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/></svg>`,
  magnet: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M6 15V9a6 6 0 1 1 12 0v6"/><path d="M6 15h4M14 15h4M6 19h4M14 19h4"/></svg>`,
  wind: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2m15.73-8.27A2.5 2.5 0 1 1 19.5 12H2"/></svg>`,
  clock: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>`,
  crosshair: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg>`,
  crown: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"><path d="M2 18h20l-2-11-5 4-3-6-3 6-5-4-2 11z"/></svg>`,
  car: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M5 17h14v-5l-2-5H7l-2 5v5z"/><circle cx="7.5" cy="17" r="1.5"/><circle cx="16.5" cy="17" r="1.5"/></svg>`,
  orbit: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="12" cy="12" r="3"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(-25 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(25 12 12)"/></svg>`,
  target: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/></svg>`,
  gauge: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M12 14l4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/></svg>`,
  rocket: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="M12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/></svg>`,
  activity: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>`,
  palette: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="13.5" cy="6.5" r=".8"/><circle cx="17.5" cy="10.5" r=".8"/><circle cx="8.5" cy="7.5" r=".8"/><circle cx="6.5" cy="12.5" r=".8"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.93 0 1.65-.75 1.65-1.69 0-.44-.18-.84-.44-1.12-.29-.29-.44-.65-.44-1.12a1.64 1.64 0 0 1 1.67-1.67h2c3.05 0 5.55-2.5 5.55-5.55C21.97 6.01 17.46 2 12 2z"/></svg>`,
  trending: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>`,
  skull: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"><path d="M12 2a8 8 0 0 0-8 8c0 2.9 1.5 5.4 3.8 6.8V21h8.4v-4.2C18.5 15.4 20 12.9 20 10a8 8 0 0 0-8-8z"/><circle cx="9" cy="11" r="1.5"/><circle cx="15" cy="11" r="1.5"/></svg>`,
  users: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>`,
  moon: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>`,
  alert: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`,
  dollar: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>`,
  sun: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/></svg>`,
  monitor: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>`,
  terminal: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>`,
  upload: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>`,
  save: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/></svg>`,
  history: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><polyline points="3 3 3 8 8 8"/><polyline points="12 7 12 12 15 15"/></svg>`,
  book: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>`,
  keyboard: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M6 8h.01M10 8h.01M14 8h.01M18 8h.01M8 12h.01M12 12h.01M16 12h.01M7 16h10"/></svg>`,
  x: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`,
};

const VIEW_META = {
  dashboard: { idx: '01 /', title: 'Главная' },
  gta5mods: { idx: '02 /', title: 'GTA5-Mods.ru (80 000+ модов)' },
  mods: { idx: '03 /', title: 'Встроенные моды (98)' },
  packs: { idx: '04 /', title: 'Сборки в 1 клик' },
  settings: { idx: '05 /', title: 'Настройки GTA V' },
  manager: { idx: '06 /', title: 'Менеджер и Импорт' },
};

const state = {
  status: null,
  catalog: { categories: [], mods: [], custom_mods: [], packs: [] },
  settings: null,
  activeView: 'dashboard',
  activeCategory: 'all',
  activeSource: 'all',
  searchQuery: '',
  installedOnly: false,
  drawerModId: null,
  busyMods: new Set(),
  g5m: {
    category: 'vehicles',
    sort: 'most-downloaded',
    query: '',
    page: 1,
    hasNext: true,
    items: [],
    categories: [],
    loaded: false,
  },
};

function iconHtml(name) {
  return ICONS[name] || ICONS.sparkles;
}

function hydrateStaticIcons() {
  document.querySelectorAll('[data-icon]').forEach((el) => {
    el.innerHTML = iconHtml(el.dataset.icon);
  });
}

function escapeHtml(str) {
  return String(str ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

async function api(path, options = {}) {
  const resp = await fetch(path, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  let data = null;
  try { data = await resp.json(); } catch { data = null; }
  if (!resp.ok) throw new Error((data && data.detail) || `Ошибка запроса (${resp.status})`);
  return data;
}

function toast(msg, type = 'info') {
  const box = document.getElementById('toast-container');
  const el = document.createElement('div');
  el.className = 'toast';
  const dotCls = type === 'err' ? 'status-dot dot-warn' : 'status-dot dot-online';
  el.innerHTML = `<span class="${dotCls}"></span><span>${escapeHtml(msg)}</span>`;
  box.appendChild(el);
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transform = 'translateX(20px)';
    el.style.transition = 'all 0.22s ease';
    setTimeout(() => el.remove(), 240);
  }, 3600);
}

// ─── Theme Polarity (Obsidian Black / Porcelain White) ──────────────────────

function applyTheme(theme) {
  const next = theme === 'light' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  try { localStorage.setItem('carbon_theme', next); } catch {}
}

function initTheme() {
  let saved = 'dark';
  try { saved = localStorage.getItem('carbon_theme') || 'dark'; } catch {}
  applyTheme(saved);
}

// ─── Pointer-tracking Liquid Chrome Glare ───────────────────────────────────

document.addEventListener('pointermove', (e) => {
  const card = e.target.closest('.interactive-glass');
  if (!card) return;
  const rect = card.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * 100;
  const y = ((e.clientY - rect.top) / rect.height) * 100;
  card.style.setProperty('--mx', `${x.toFixed(1)}%`);
  card.style.setProperty('--my', `${y.toFixed(1)}%`);
});

// ─── Monochrome Liquid Mercury Wave + Horizon Canvas ────────────────────────

function startHeroCanvas() {
  const canvas = document.getElementById('hero-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  const particles = Array.from({ length: 42 }, () => ({
    x: Math.random(),
    y: Math.random(),
    r: 0.9 + Math.random() * 1.9,
    vx: (Math.random() - 0.5) * 0.00035,
    vy: (Math.random() - 0.5) * 0.0003,
    a: 0.16 + Math.random() * 0.34,
  }));

  function resize() {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.max(1, Math.floor(rect.width * dpr));
    canvas.height = Math.max(1, Math.floor(rect.height * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  resize();
  window.addEventListener('resize', resize);

  function frame(ts) {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    const isLight = document.documentElement.getAttribute('data-theme') === 'light';
    const rgb = isLight ? '9, 9, 11' : '255, 255, 255';
    ctx.clearRect(0, 0, w, h);

    // Delicate pure white hairline wave ribbons on pure #000000
    for (let k = 0; k < 3; k++) {
      ctx.beginPath();
      const baseY = h * (0.62 + k * 0.085);
      const amp = 10 + k * 6;
      const speed = ts * (0.00055 + k * 0.00018);
      ctx.moveTo(0, baseY);
      for (let x = 0; x <= w; x += 22) {
        const y = baseY + Math.sin(x * 0.0068 + speed + k * 1.9) * amp + Math.cos(x * 0.0032 - speed * 0.65) * (amp * 0.4);
        ctx.lineTo(x, y);
      }
      ctx.strokeStyle = `rgba(${rgb}, ${isLight ? 0.10 - k * 0.02 : 0.22 - k * 0.05})`;
      ctx.lineWidth = 1.05;
      ctx.stroke();
    }

    // Fine white starlight dots (zero fog)
    for (const p of particles) {
      p.x = (p.x + p.vx + 1) % 1;
      p.y = (p.y + p.vy + 1) % 1;
      ctx.fillStyle = `rgba(${rgb}, ${isLight ? p.a * 0.42 : p.a * 1.15})`;
      ctx.beginPath();
      ctx.arc(p.x * w, p.y * h, p.r * 0.72, 0, Math.PI * 2);
      ctx.fill();
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

// ─── Navigation ─────────────────────────────────────────────────────────────

function switchView(viewId) {
  state.activeView = viewId;
  document.querySelectorAll('.nav-item').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.view === viewId);
  });
  document.querySelectorAll('.view').forEach((sec) => {
    sec.classList.toggle('active', sec.id === `view-${viewId}`);
  });
  const meta = VIEW_META[viewId] || { idx: '', title: 'Carbon Launcher' };
  document.querySelector('.index-code').textContent = meta.idx;
  document.getElementById('page-title').textContent = meta.title;
  document.getElementById('views-wrap').scrollTop = 0;

  if (viewId === 'settings' && !state.settings) loadSettings();
  if (viewId === 'manager') refreshShvdnLog();
  if (viewId === 'gta5mods' && !state.g5m.loaded) loadGta5Mods(1);
}

// ─── Data Loading ───────────────────────────────────────────────────────────

async function loadAllData() {
  try {
    const [status, catalog, settings] = await Promise.all([
      api('/api/status'),
      api('/api/mods'),
      api('/api/settings'),
    ]);
    state.status = status;
    state.catalog = catalog;
    state.settings = settings;
    renderStatus();
    renderCoreHealth();
    renderCategoryPills();
    renderModsGrid();
    renderPacks();
    renderSettings();
    renderManager();
    loadDashboardCars();
  } catch (err) {
    toast(`Ошибка загрузки: ${err.message}`, 'err');
  }
}

async function refreshStatusAndMods() {
  try {
    const [status, catalog] = await Promise.all([api('/api/status'), api('/api/mods')]);
    state.status = status;
    state.catalog = catalog;
    renderStatus();
    renderCoreHealth();
    renderModsGrid();
    renderPacks();
    renderManager();
    if (state.drawerModId) openModDrawer(state.drawerModId);
  } catch (err) {
    toast(err.message, 'err');
  }
}

// ─── Render: Status & Core Health ───────────────────────────────────────────

function renderStatus() {
  const s = state.status;
  if (!s) return;

  const dot = document.getElementById('sidebar-dot');
  const gtaState = document.getElementById('sidebar-gta-state');
  const gpuSmall = document.getElementById('sidebar-gpu-name');

  if (s.is_running) {
    dot.className = 'status-dot dot-online';
    gtaState.textContent = 'GTA V запущена';
  } else if (s.gta_found) {
    dot.className = 'status-dot dot-online';
    gtaState.textContent = 'GTA V готова';
  } else {
    dot.className = 'status-dot dot-warn';
    gtaState.textContent = 'Не найдена';
  }
  gpuSmall.textContent = s.gpu_name || '—';

  document.getElementById('topbar-version').textContent = `Legacy · ${s.gta_version || '—'}`;
  document.getElementById('hero-res-badge').textContent = `${s.resolution || '—'} · ${s.refresh_rate || 60} Гц`;

  const modeBadge = document.getElementById('hero-mode-badge');
  document.getElementById('mode-btn-mods').classList.toggle('active', !s.safe_online_mode);
  document.getElementById('mode-btn-online').classList.toggle('active', !!s.safe_online_mode);

  if (s.safe_online_mode) {
    modeBadge.textContent = 'Чистый Online (карантин)';
    document.getElementById('stat-online-state').textContent = 'Вкл (Чисто)';
  } else {
    modeBadge.textContent = 'Режим модов';
    document.getElementById('stat-online-state').textContent = 'Выкл (Моды)';
  }

  document.getElementById('stat-installed').textContent = s.installed_count ?? 0;
  document.getElementById('stat-active').textContent = s.active_count ?? 0;
  document.getElementById('stat-gpu').textContent = (s.gpu_name || '—').replace('NVIDIA GeForce ', '');
  document.getElementById('nav-installed-count').textContent = s.installed_count ?? 0;
  const totalMods = state.catalog.mods.length || 95;
  const totalPacks = (state.catalog.packs || []).length || 8;
  document.getElementById('nav-mods-total').textContent = totalMods;
  const np = document.getElementById('nav-packs-total');
  if (np) np.textContent = totalPacks;
  const hm = document.getElementById('hero-mods-cta');
  if (hm) hm.textContent = `Каталог модов (${totalMods})`;
  const pl = document.getElementById('dashboard-packs-link');
  if (pl) pl.textContent = `Все ${totalPacks} сборок →`;

  const pathInput = document.getElementById('gta-path-input');
  if (pathInput && document.activeElement !== pathInput) {
    pathInput.value = s.gta_path || '';
  }
}

function renderCoreHealth() {
  const s = state.status;
  if (!s) return;
  const c = s.core_status || {};
  const items = [
    {
      key: 'asi_loader',
      title: 'ASI Loader (dinput8.dll)',
      ok: !!c.asi_loader,
      desc: 'Загрузчик всех .asi плагинов (RageOpenV, Menyoo, SHVDN3, анти-вылет).',
      actionLabel: c.asi_loader ? 'Готов' : 'Установить (1 клик)',
      action: () => installSingleMod('ultimate_asi_loader'),
    },
    {
      key: 'mods_loader',
      title: 'mods/ Loader (RageOpenV)',
      ok: !!c.mods_loader,
      desc: 'Заставляет GTA V загружать папку mods/ (цветная карта, Add-On авто, .oiv).',
      actionLabel: c.mods_loader ? 'Готов' : 'Установить (1 клик)',
      action: () => installSingleMod('rage_openv'),
    },
    {
      key: 'crash_fixes',
      title: 'Анти-вылет (Heap + Packfile)',
      ok: !!c.crash_fixes,
      desc: 'Убирает вылеты при запуске с картами, графикой и десятками Add-On машин.',
      actionLabel: c.crash_fixes ? 'Готов' : 'Установить (1 клик)',
      action: () => installCrashFixes(),
    },
    {
      key: 'shvdn',
      title: 'SHVDN 3',
      ok: !!c.shvdn,
      desc: 'Движок C#/.NET скриптов для 65 встроенных модов и RadarZoom.dll.',
      actionLabel: c.shvdn ? 'Готов' : 'Установить (1 клик)',
      action: () => installSingleMod('shvdn3_nightly'),
    },
    {
      key: 'scripthookv',
      title: 'ScriptHookV',
      ok: !!c.scripthookv,
      desc: c.scripthookv
        ? 'ScriptHookV.dll найден в корне игры.'
        : 'Официальный ScriptHookV.dll — скачай ZIP и перетащи в «Менеджер».',
      actionLabel: c.scripthookv ? 'Готов' : 'Открыть dev-c.com',
      action: () => c.scripthookv ? null : openExternalUrl('http://www.dev-c.com/gtav/scripthookv/'),
    },
    {
      key: 'nobattleye',
      title: '-nobattleye',
      ok: !!c.nobattleye,
      desc: 'Флаг в commandline.txt, обязательный для сюжетных модов.',
      actionLabel: c.nobattleye ? 'Включён' : 'Включить (1 клик)',
      action: () => enableNoBattleyeFlag(),
    },
  ];

  const grid = document.getElementById('core-health-grid');
  grid.innerHTML = items.map((it) => `
    <div class="core-card glass-card interactive-glass">
      <div class="core-top">
        <span class="core-title">${escapeHtml(it.title)}</span>
        <span class="glass-pill ${it.ok ? 'pill-solid' : 'pill-ghost'}">${it.ok ? 'OK' : 'НУЖНО'}</span>
      </div>
      <p class="core-desc">${escapeHtml(it.desc)}</p>
      <button class="${it.ok ? 'glass-btn glass-btn-sm' : 'btn-primary-glass glass-btn-sm sheen-btn'}" data-core-action="${it.key}" ${it.ok ? 'disabled' : ''}>
        ${escapeHtml(it.actionLabel)}
      </button>
    </div>
  `).join('');

  items.forEach((it) => {
    const btn = grid.querySelector(`[data-core-action="${it.key}"]`);
    if (btn && !it.ok) btn.addEventListener('click', it.action);
  });
}

// ─── Render: Mod Hub ────────────────────────────────────────────────────────

function renderCategoryPills() {
  const wrap = document.getElementById('category-pills');
  const mods = state.catalog.mods || [];
  wrap.innerHTML = (state.catalog.categories || []).map((cat) => {
    const count = cat.id === 'all' ? mods.length : mods.filter((m) => m.category === cat.id).length;
    return `<button class="cat-pill ${state.activeCategory === cat.id ? 'active' : ''}" data-cat="${cat.id}">${escapeHtml(cat.name)} · ${count}</button>`;
  }).join('');
  wrap.querySelectorAll('.cat-pill').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.activeCategory = btn.dataset.cat;
      renderCategoryPills();
      renderModsGrid();
    });
  });
}

function getFilteredMods() {
  const q = state.searchQuery.trim().toLowerCase();
  return (state.catalog.mods || []).filter((m) => {
    if (state.activeCategory !== 'all' && m.category !== state.activeCategory) return false;
    if (state.activeSource !== 'all' && m.source_type !== state.activeSource) return false;
    if (state.installedOnly && !m.installed) return false;
    if (!q) return true;
    return (
      m.name.toLowerCase().includes(q) ||
      m.short_desc.toLowerCase().includes(q) ||
      m.author.toLowerCase().includes(q) ||
      (m.tags || []).some((t) => t.toLowerCase().includes(q)) ||
      (m.hotkey || '').toLowerCase().includes(q)
    );
  });
}

function renderModsGrid() {
  const grid = document.getElementById('mods-grid');
  const list = getFilteredMods();
  if (!list.length) {
    grid.innerHTML = `<div class="glass-panel empty-state" style="grid-column:1/-1;">Ничего не найдено по вашему фильтру.</div>`;
    return;
  }
  grid.innerHTML = list.map((m) => {
    const busy = state.busyMods.has(m.id);
    const primaryTag = m.installed
      ? (m.enabled ? 'АКТИВЕН' : 'ПАУЗА')
      : ((m.tags || [])[0] || (m.source_type === 'github_release' ? 'GITHUB' : 'МОД'));
    return `
      <article class="mod-card glass-card">
        <div class="mod-cover-wrap" data-details="${m.id}">
          <img src="covers/${escapeHtml(m.id)}.webp" alt="${escapeHtml(m.name)}" loading="lazy" class="mod-cover-img" />
          <div class="mod-cover-overlay">
            <span class="cover-tag ${m.installed && m.enabled ? 'cover-tag-active' : ''}">${escapeHtml(primaryTag)}</span>
            <kbd class="hotkey-badge">${escapeHtml(m.hotkey || '—')}</kbd>
          </div>
        </div>
        <div class="mod-body">
          <div>
            <div class="mod-name" data-details="${m.id}">${escapeHtml(m.name)}</div>
            <div class="mod-author">${escapeHtml(m.author)} · ${escapeHtml(m.version)}</div>
          </div>
          <p class="mod-desc">${escapeHtml(m.short_desc)}</p>
          <div class="mod-actions">
            ${m.installed
              ? `<span class="btn-installed-pill">${m.enabled ? '✓ Установлен' : 'На паузе'}</span>
                 ${m.managed ? `<button class="btn-danger-glass glass-btn-sm" data-uninstall="${m.id}" ${busy ? 'disabled' : ''}>Удалить</button>` : ''}`
              : `<button class="btn-install ${busy ? 'loading' : ''}" data-install="${m.id}" ${busy ? 'disabled' : ''}>${busy ? 'Установка...' : 'Установить'}</button>`
            }
            <button class="glass-btn glass-btn-sm btn-tutorial" data-details="${m.id}">${ICONS.book}<span>Туториал</span></button>
          </div>
        </div>
      </article>
    `;
  }).join('');

  grid.querySelectorAll('[data-install]').forEach((b) => b.addEventListener('click', () => installSingleMod(b.dataset.install)));
  grid.querySelectorAll('[data-uninstall]').forEach((b) => b.addEventListener('click', () => uninstallSingleMod(b.dataset.uninstall)));
  grid.querySelectorAll('[data-details]').forEach((b) => b.addEventListener('click', () => openModDrawer(b.dataset.details)));
}

// ─── Render: Packs ──────────────────────────────────────────────────────────

function buildPackCardHtml(pack) {
  const modsById = Object.fromEntries((state.catalog.mods || []).map((m) => [m.id, m]));
  const chips = pack.mod_ids.map((id) => {
    const m = modsById[id];
    const done = m && m.installed;
    return `<span class="pack-chip ${done ? 'done' : ''}">${done ? '✓ ' : ''}${escapeHtml(m ? m.name : id)}</span>`;
  }).join('');
  const doneCount = pack.mod_ids.filter((id) => modsById[id]?.installed).length;
  const allDone = doneCount === pack.mod_ids.length;
  return `
    <div class="pack-card glass-card">
      <div class="pack-cover-wrap">
        <img src="covers/pack_${escapeHtml(pack.id)}.webp" alt="${escapeHtml(pack.name)}" loading="lazy" class="pack-cover-img" />
        <div class="pack-cover-scrim"></div>
        <div class="pack-cover-content">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span class="cover-tag">${escapeHtml(pack.badge)}</span>
            <span class="cover-tag">${doneCount}/${pack.mod_ids.length}</span>
          </div>
          <div>
            <h3>${escapeHtml(pack.name)}</h3>
            <small>${escapeHtml(pack.subtitle)}</small>
          </div>
        </div>
      </div>
      <div class="pack-body">
        <p class="pack-desc">${escapeHtml(pack.desc)}</p>
        <div class="pack-chips">${chips}</div>
        <div class="mod-actions">
          <button class="btn-primary-glass full-w" data-install-pack="${pack.id}">
            ${allDone ? '✓ Все моды установлены' : `Установить сборку (${doneCount}/${pack.mod_ids.length})`}
          </button>
        </div>
      </div>
    </div>
  `;
}

function renderPacks() {
  const packs = state.catalog.packs || [];
  document.getElementById('dashboard-packs').innerHTML = packs.slice(0, 4).map(buildPackCardHtml).join('');
  document.getElementById('packs-grid').innerHTML = packs.map(buildPackCardHtml).join('');
  document.querySelectorAll('[data-install-pack]').forEach((btn) => {
    btn.addEventListener('click', () => installModPack(btn.dataset.installPack, btn));
  });
}

// ─── Actions: Mods & Packs ──────────────────────────────────────────────────

async function installSingleMod(modId) {
  state.busyMods.add(modId);
  renderModsGrid();
  try {
    const res = await api(`/api/mods/${modId}/install`, { method: 'POST' });
    toast(res.message || 'Мод установлен!', 'ok');
    if (res.warnings && res.warnings.length) toast(res.warnings[0], 'err');
    await refreshStatusAndMods();
    if (modId.startsWith('preset_')) await loadSettings();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    state.busyMods.delete(modId);
    renderModsGrid();
  }
}

async function installCrashFixes() {
  toast('Ставим HeapAdjuster и Packfile Limit Adjuster...', 'info');
  try {
    await api('/api/mods/heap_adjuster/install', { method: 'POST' });
    await api('/api/mods/packfile_limit_adjuster/install', { method: 'POST' });
    toast('Анти-вылет (HeapAdjuster + Packfile Limit Adjuster) установлен!', 'ok');
    await refreshStatusAndMods();
  } catch (err) {
    toast(err.message, 'err');
  }
}

async function runRepairAllMods(btnEl) {
  const prev = btnEl ? btnEl.textContent : '';
  if (btnEl) { btnEl.disabled = true; btnEl.textContent = 'Ремонт...'; }
  toast('Чиним ядро, регистрируем dlclist.xml и применяем моды (до 30 сек)...', 'info');
  try {
    const res = await api('/api/mods/repair-all', { method: 'POST' });
    toast(res.message || 'Ремонт завершён!', 'ok');
    if (res.warnings && res.warnings.length) {
      res.warnings.slice(0, 2).forEach((w) => toast(w, 'err'));
    }
    await loadAllData();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    if (btnEl) { btnEl.disabled = false; btnEl.textContent = prev; }
  }
}

async function uninstallSingleMod(modId) {
  state.busyMods.add(modId);
  renderModsGrid();
  try {
    const res = await api(`/api/mods/${modId}/uninstall`, { method: 'POST' });
    toast(res.message || 'Мод удалён.', 'ok');
    await refreshStatusAndMods();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    state.busyMods.delete(modId);
    renderModsGrid();
  }
}

async function toggleSingleMod(modId, enabled) {
  try {
    const res = await api(`/api/mods/${modId}/toggle`, {
      method: 'POST',
      body: JSON.stringify({ enabled }),
    });
    toast(res.message || 'Статус обновлён', 'ok');
    await refreshStatusAndMods();
  } catch (err) {
    toast(err.message, 'err');
  }
}

async function installModPack(packId, btnEl) {
  const prev = btnEl ? btnEl.textContent : '';
  if (btnEl) { btnEl.disabled = true; btnEl.textContent = 'Установка сборки...'; }
  try {
    const res = await api(`/api/packs/${packId}/install`, { method: 'POST' });
    toast(res.message, res.errors && res.errors.length ? 'err' : 'ok');
    if (res.errors && res.errors.length) toast(`Ошибка: ${res.errors[0].mod_id} — ${res.errors[0].error}`, 'err');
    await refreshStatusAndMods();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    if (btnEl) { btnEl.disabled = false; btnEl.textContent = prev; }
  }
}

async function switchSafeOnline(safeOnline) {
  try {
    const res = await api('/api/mode/safe-online', {
      method: 'POST',
      body: JSON.stringify({ safe_online: safeOnline }),
    });
    toast(res.message, 'ok');
    await loadAllData();
  } catch (err) {
    toast(err.message, 'err');
  }
}

async function enableNoBattleyeFlag() {
  try {
    const current = state.settings || (await api('/api/settings'));
    const flags = Array.from(new Set([...(current.commandline || []), '-nobattleye']));
    await api('/api/settings/save', {
      method: 'POST',
      body: JSON.stringify({ commandline: flags }),
    });
    toast('Флаг -nobattleye добавлен в commandline.txt!', 'ok');
    await loadAllData();
  } catch (err) {
    toast(err.message, 'err');
  }
}

async function openExternalUrl(url) {
  try {
    await api('/api/open-url', { method: 'POST', body: JSON.stringify({ url }) });
    toast('Открываем официальную страницу в браузере...', 'info');
  } catch (err) {
    toast(err.message, 'err');
  }
}

// ─── Tutorial Renderer & Mod Detail Drawer ──────────────────────────────────

function renderTutorialHtml(tut) {
  if (!tut) return '';
  const controls = Array.isArray(tut.controls) ? tut.controls : [];
  const steps = Array.isArray(tut.steps) ? tut.steps : [];
  const tip = tut.tip || '';

  const controlsHtml = controls.length
    ? `<div class="tut-keys">${controls.map((c) => `
        <div class="tut-key-row">
          <kbd class="tut-kbd">${escapeHtml(c.keys)}</kbd>
          <span class="tut-action">${escapeHtml(c.action)}</span>
        </div>`).join('')}</div>`
    : '';

  const stepsHtml = steps.length
    ? `<ol class="tut-steps">${steps.map((s, i) => `
        <li class="tut-step-item">
          <span class="tut-step-num">${i + 1}</span>
          <span>${escapeHtml(s)}</span>
        </li>`).join('')}</ol>`
    : '';

  const tipHtml = tip
    ? `<div class="tut-tip"><strong>Совет:</strong> ${escapeHtml(tip)}</div>`
    : '';

  return `
    <div class="tut-box">
      <div class="tut-head">${ICONS.keyboard}<span>Туториал по управлению</span></div>
      ${controlsHtml}
      ${stepsHtml ? `<div class="tut-subhead">Как включить и пользоваться</div>${stepsHtml}` : ''}
      ${tipHtml}
    </div>
  `;
}

function openModDrawer(modId) {
  const m = (state.catalog.mods || []).find((x) => x.id === modId)
    || (state.catalog.custom_mods || []).find((x) => x.id === modId);
  if (!m) return;
  state.drawerModId = modId;

  document.getElementById('drawer-icon').innerHTML = iconHtml(m.icon);
  document.getElementById('drawer-name').textContent = m.name;
  document.getElementById('drawer-author').textContent = `${m.author} · версия ${m.installed_version || m.version}`;

  const tutorialHtml = renderTutorialHtml(m.tutorial);
  const featuresHtml = (m.features || []).length
    ? `<div class="drawer-section"><h4>Возможности</h4><ul class="feature-list">${m.features.map((f) => `<li>${escapeHtml(f)}</li>`).join('')}</ul></div>`
    : '';
  const filesHtml = (m.files || []).length
    ? `<div class="drawer-section"><h4>Установленные файлы (${m.files.length})</h4><pre class="log-viewer">${escapeHtml(m.files.slice(0, 25).join('\n'))}${m.files.length > 25 ? `\n... ещё ${m.files.length - 25} файлов` : ''}</pre></div>`
    : '';

  document.getElementById('drawer-body').innerHTML = `
    ${m.source_type !== 'local_import' && m.source_type !== 'gta5mods' ? `<img src="covers/${escapeHtml(m.id)}.webp" alt="${escapeHtml(m.name)}" class="drawer-cover-img" />` : ''}
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
      <kbd class="hotkey-badge">Клавиша: ${escapeHtml(m.hotkey || '—')}</kbd>
      <span class="glass-pill ${m.installed ? 'pill-solid' : 'pill-ghost'}">${m.installed ? (m.enabled ? 'Установлен' : 'На паузе') : 'Не установлен'}</span>
    </div>
    <p style="font-size:13.8px;line-height:1.58;color:var(--text-dim);">${escapeHtml(m.short_desc)}</p>
    ${tutorialHtml}
    ${featuresHtml}
    ${filesHtml}
  `;

  const foot = document.getElementById('drawer-foot');
  if (m.installed) {
    foot.innerHTML = `
      ${m.managed ? `<button class="glass-btn full-w" id="drawer-toggle-btn">${m.enabled ? 'Поставить на паузу' : 'Включить обратно'}</button>` : ''}
      ${m.managed ? `<button class="btn-danger-glass" id="drawer-uninstall-btn">Удалить</button>` : ''}
    `;
    const tb = document.getElementById('drawer-toggle-btn');
    if (tb) tb.addEventListener('click', () => toggleSingleMod(m.id, !m.enabled));
    const ub = document.getElementById('drawer-uninstall-btn');
    if (ub) ub.addEventListener('click', async () => { await uninstallSingleMod(m.id); closeModDrawer(); });
  } else {
    foot.innerHTML = `<button class="btn-primary-glass sheen-btn full-w" id="drawer-install-btn">Установить в 1 клик</button>`;
    document.getElementById('drawer-install-btn').addEventListener('click', () => installSingleMod(m.id));
  }

  document.getElementById('mod-drawer').classList.add('open');
  document.getElementById('drawer-backdrop').classList.add('open');
}

function closeModDrawer() {
  state.drawerModId = null;
  document.getElementById('mod-drawer').classList.remove('open');
  document.getElementById('drawer-backdrop').classList.remove('open');
}

// ─── Render & Save: Settings ────────────────────────────────────────────────

const QUALITY_OPTS_3 = [[0, 'Обычное'], [1, 'Высокое'], [2, 'Очень высокое']];
const QUALITY_OPTS_4 = [[0, 'Обычное'], [1, 'Высокое'], [2, 'Очень высокое'], [3, 'Ультра']];
const MSAA_OPTS = [[0, 'Выкл'], [2, 'MSAA 2x'], [4, 'MSAA 4x'], [8, 'MSAA 8x']];
const AF_OPTS = [[0, 'Выкл'], [2, '2x'], [4, '4x'], [8, '8x'], [16, '16x']];
const WINDOW_OPTS = [[0, 'Полный экран'], [1, 'В окне'], [2, 'Без рамки']];
const SOFT_SHADOW_OPTS = [[0, 'Резкие'], [1, 'Мягкие'], [2, 'Мягче'], [3, 'Очень мягкие'], [4, 'AMD CHS'], [5, 'NVIDIA PCSS']];
const DX_OPTS = [[0, 'DirectX 10'], [1, 'DirectX 10.1'], [2, 'DirectX 11']];

const VIDEO_SCHEMA = [
  { key: 'ScreenWidth', label: 'Ширина', type: 'select', opts: [[1280, '1280'], [1600, '1600'], [1920, '1920 (Full HD)'], [2560, '2560 (2K)'], [3840, '3840 (4K)']] },
  { key: 'ScreenHeight', label: 'Высота', type: 'select', opts: [[720, '720'], [900, '900'], [1080, '1080 (Full HD)'], [1440, '1440 (2K)'], [2160, '2160 (4K)']] },
  { key: 'RefreshRate', label: 'Частота экрана (Гц)', type: 'select', opts: [[60, '60 Гц'], [75, '75 Гц'], [120, '120 Гц'], [144, '144 Гц'], [165, '165 Гц'], [240, '240 Гц']] },
  { key: 'Windowed', label: 'Режим окна', type: 'select', opts: WINDOW_OPTS },
  { key: 'VSync', label: 'Вертикальная синхр.', type: 'select', opts: [[0, 'Выкл'], [1, 'Вкл'], [2, 'Половина']] },
  { key: 'AspectRatio', label: 'Соотношение сторон', type: 'select', opts: [[0, 'Авто'], [1, '4:3'], [2, '5:4'], [3, '16:9'], [4, '16:10']] },
];

const GRAPHICS_SCHEMA = [
  { key: 'TextureQuality', label: 'Текстуры', type: 'select', opts: QUALITY_OPTS_3 },
  { key: 'ShaderQuality', label: 'Шейдеры', type: 'select', opts: QUALITY_OPTS_3 },
  { key: 'ShadowQuality', label: 'Тени', type: 'select', opts: QUALITY_OPTS_4 },
  { key: 'ReflectionQuality', label: 'Отражения', type: 'select', opts: QUALITY_OPTS_4 },
  { key: 'WaterQuality', label: 'Вода', type: 'select', opts: QUALITY_OPTS_3 },
  { key: 'GrassQuality', label: 'Трава', type: 'select', opts: QUALITY_OPTS_4 },
  { key: 'ParticleQuality', label: 'Частицы', type: 'select', opts: QUALITY_OPTS_3 },
  { key: 'PostFX', label: 'Пост-обработка (PostFX)', type: 'select', opts: QUALITY_OPTS_4 },
  { key: 'Tessellation', label: 'Тесселяция', type: 'select', opts: QUALITY_OPTS_4 },
  { key: 'MSAA', label: 'Сглаживание MSAA', type: 'select', opts: MSAA_OPTS },
  { key: 'ReflectionMSAA', label: 'MSAA отражений', type: 'select', opts: MSAA_OPTS },
  { key: 'AnisotropicFiltering', label: 'Анизотропная фильтрация', type: 'select', opts: AF_OPTS },
  { key: 'SSAO', label: 'Затенение SSAO', type: 'select', opts: QUALITY_OPTS_3 },
  { key: 'Shadow_SoftShadows', label: 'Мягкие тени', type: 'select', opts: SOFT_SHADOW_OPTS },
  { key: 'DX_Version', label: 'DirectX', type: 'select', opts: DX_OPTS },
  { key: 'CityDensity', label: 'Плотность населения', type: 'range', min: 0, max: 1, step: 0.05 },
  { key: 'PedVarietyMultiplier', label: 'Разнообразие педов', type: 'range', min: 0, max: 1, step: 0.05 },
  { key: 'VehicleVarietyMultiplier', label: 'Разнообразие авто', type: 'range', min: 0, max: 1, step: 0.05 },
  { key: 'LodScale', label: 'Дистанция LOD', type: 'range', min: 0, max: 1, step: 0.05 },
  { key: 'Shadow_Distance', label: 'Дальность теней', type: 'range', min: 0.5, max: 2.0, step: 0.1 },
  { key: 'MotionBlurStrength', label: 'Размытие в движении', type: 'range', min: 0, max: 1, step: 0.05 },
];

const GRAPHICS_BOOLS = [
  { key: 'FXAA_Enabled', label: 'FXAA сглаживание', desc: 'Лёгкое сглаживание краёв' },
  { key: 'TXAA_Enabled', label: 'NVIDIA TXAA', desc: 'Кинематографичное сглаживание (с MSAA)' },
  { key: 'UltraShadows_Enabled', label: 'Ультра-тени', desc: 'Максимальное разрешение теней' },
  { key: 'Shadow_LongShadows', label: 'Длинные тени', desc: 'Реалистичные закаты и рассветы' },
  { key: 'Shadow_ParticleShadows', label: 'Тени частиц', desc: 'Тени от дыма и взрывов' },
  { key: 'DoF', label: 'Глубина резкости (DoF)', desc: 'Эффект фокуса камеры' },
  { key: 'HdStreamingInFlight', label: 'HD-стриминг в полёте', desc: 'Чёткий город с вертолёта и самолёта' },
  { key: 'Lighting_FogVolumes', label: 'Объёмный туман', desc: 'Атмосферные лучи света' },
];

async function loadSettings() {
  state.settings = await api('/api/settings');
  renderSettings();
}

function renderFieldHtml(schema, values, group) {
  const val = values[schema.key];
  if (schema.type === 'select') {
    const optsHtml = schema.opts.map(([v, lbl]) => `<option value="${v}" ${Number(val) === Number(v) ? 'selected' : ''}>${lbl}</option>`).join('');
    return `<div class="field"><label>${escapeHtml(schema.label)}</label><select class="glass-select" data-group="${group}" data-key="${schema.key}">${optsHtml}</select></div>`;
  }
  const num = Number(val ?? 0).toFixed(2);
  return `<div class="field"><label>${escapeHtml(schema.label)} <span class="field-val" id="val-${schema.key}">${num}</span></label><input class="glass-range" type="range" min="${schema.min}" max="${schema.max}" step="${schema.step}" value="${val ?? 0}" data-group="${group}" data-key="${schema.key}" /></div>`;
}

function renderSettings() {
  const st = state.settings;
  if (!st) return;

  const activePreset = state.status?.last_preset || '';
  const presetsWrap = document.getElementById('presets-grid');
  presetsWrap.innerHTML = (st.presets || []).map((p) => `
    <div class="preset-card glass-card interactive-glass ${activePreset === p.id ? 'active' : ''}" data-preset="${p.id}">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <h4>${escapeHtml(p.name)}</h4>
        <span class="mini-tag">${escapeHtml(p.badge)}</span>
      </div>
      <p>${escapeHtml(p.subtitle)}</p>
      <span class="preset-fps">${escapeHtml(p.fps_hint)}</span>
    </div>
  `).join('');
  presetsWrap.querySelectorAll('[data-preset]').forEach((card) => {
    card.addEventListener('click', () => applyGraphicsPreset(card.dataset.preset));
  });

  document.getElementById('video-fields').innerHTML = VIDEO_SCHEMA.map((f) => renderFieldHtml(f, st.video, 'video')).join('');
  document.getElementById('graphics-fields').innerHTML = GRAPHICS_SCHEMA.map((f) => renderFieldHtml(f, st.graphics, 'graphics')).join('');

  document.querySelectorAll('.glass-range[data-key]').forEach((rng) => {
    rng.addEventListener('input', () => {
      const lbl = document.getElementById(`val-${rng.dataset.key}`);
      if (lbl) lbl.textContent = Number(rng.value).toFixed(2);
    });
  });

  document.getElementById('graphics-toggles').innerHTML = GRAPHICS_BOOLS.map((b) => `
    <div class="toggle-row">
      <div class="toggle-row-text"><strong>${escapeHtml(b.label)}</strong><small>${escapeHtml(b.desc)}</small></div>
      <label><input type="checkbox" class="switch-input" data-group="graphics" data-key="${b.key}" ${st.graphics[b.key] ? 'checked' : ''} /><span class="toggle-track"><span class="toggle-thumb"></span></span></label>
    </div>
  `).join('');

  const activeFlags = new Set((st.commandline || []).map((f) => f.toLowerCase()));
  document.getElementById('commandline-flags-list').innerHTML = (st.known_flags || []).map((fl) => `
    <div class="toggle-row">
      <div class="toggle-row-text"><strong><code>${escapeHtml(fl.flag)}</code> · ${escapeHtml(fl.title)}</strong><small>${escapeHtml(fl.desc)}</small></div>
      <label><input type="checkbox" class="switch-input" data-cmdflag="${escapeHtml(fl.flag)}" ${activeFlags.has(fl.flag.toLowerCase()) ? 'checked' : ''} /><span class="toggle-track"><span class="toggle-thumb"></span></span></label>
    </div>
  `).join('');

  document.getElementById('backup-count').textContent = (st.backups || []).length;
  document.getElementById('settings-file-hint').textContent = st.settings_path || 'settings.xml';
}

async function applyGraphicsPreset(presetId) {
  try {
    const res = await api(`/api/settings/preset/${presetId}`, { method: 'POST' });
    toast(`Пресет «${res.preset_name}» применён (бэкап сохранён)!`, 'ok');
    await loadAllData();
  } catch (err) {
    toast(err.message, 'err');
  }
}

async function saveAllSettings() {
  const video = {}, graphics = {}, commandline = [];
  document.querySelectorAll('[data-group="video"][data-key]').forEach((el) => { video[el.dataset.key] = Number(el.value); });
  document.querySelectorAll('[data-group="graphics"][data-key]').forEach((el) => { graphics[el.dataset.key] = el.type === 'checkbox' ? el.checked : Number(el.value); });
  document.querySelectorAll('[data-cmdflag]').forEach((el) => { if (el.checked) commandline.push(el.dataset.cmdflag); });

  try {
    const res = await api('/api/settings/save', {
      method: 'POST',
      body: JSON.stringify({ video, graphics, commandline }),
    });
    toast(`Настройки сохранены!${res.backup ? ` Бэкап: ${res.backup}` : ''}`, 'ok');
    await loadAllData();
  } catch (err) {
    toast(err.message, 'err');
  }
}

function openBackupsModal() {
  const modal = document.getElementById('backups-modal');
  const list = document.getElementById('backups-list');
  const backups = (state.settings && state.settings.backups) || [];
  if (!backups.length) {
    list.innerHTML = `<div class="empty-state">Пока нет резервных копий — они создаются автоматически перед каждым сохранением.</div>`;
  } else {
    list.innerHTML = backups.map((b) => `
      <div class="installed-row">
        <div class="installed-row-info"><strong>${escapeHtml(b.filename)}</strong><small>${escapeHtml(b.created_at)} · ${(b.size / 1024).toFixed(1)} КБ</small></div>
        <button class="glass-btn glass-btn-sm" data-restore="${escapeHtml(b.filename)}">Откатить</button>
      </div>
    `).join('');
    list.querySelectorAll('[data-restore]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        try {
          const res = await api('/api/settings/restore', { method: 'POST', body: JSON.stringify({ filename: btn.dataset.restore }) });
          toast(`Восстановлен бэкап ${res.restored}!`, 'ok');
          modal.classList.remove('open');
          await loadAllData();
        } catch (err) {
          toast(err.message, 'err');
        }
      });
    });
  }
  modal.classList.add('open');
}

// ─── Render: Manager & Import ───────────────────────────────────────────────

function renderManager() {
  const managed = [...(state.catalog.mods || []).filter((m) => m.managed), ...(state.catalog.custom_mods || [])];
  document.getElementById('manager-count-pill').textContent = `${managed.length} шт.`;
  const wrap = document.getElementById('installed-list');
  if (!managed.length) {
    wrap.innerHTML = `<div class="empty-state">Пока ни один мод не установлен через Carbon. Загляни во вкладку «Моды» или «Сборки».</div>`;
    return;
  }
  wrap.innerHTML = managed.map((m) => `
    <div class="installed-row">
      <div class="installed-row-info">
        <strong>${escapeHtml(m.name)}</strong>
        <small>${escapeHtml(m.installed_version || m.version)} · Клавиша: ${escapeHtml(m.hotkey || '—')} · ${m.file_count || 0} файл.</small>
      </div>
      <div class="installed-row-actions">
        <button class="glass-btn glass-btn-sm btn-tutorial" data-mgr-tut="${m.id}" data-mgr-src="${escapeHtml(m.source_type || '')}" data-mgr-cat="${escapeHtml(m.category_g5m || '')}" data-mgr-slug="${escapeHtml(m.slug || '')}">${ICONS.book}<span>Туториал</span></button>
        <label title="Включить / выключить мод"><input type="checkbox" class="switch-input" data-mgr-toggle="${m.id}" ${m.enabled ? 'checked' : ''} /><span class="toggle-track"><span class="toggle-thumb"></span></span></label>
        <button class="btn-danger-glass glass-btn-sm" data-mgr-del="${m.id}">Удалить</button>
      </div>
    </div>
  `).join('');

  wrap.querySelectorAll('[data-mgr-tut]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (btn.dataset.mgrSrc === 'gta5mods' && btn.dataset.mgrSlug) {
        openG5mDrawer(btn.dataset.mgrCat || 'vehicles', btn.dataset.mgrSlug);
      } else {
        openModDrawer(btn.dataset.mgrTut);
      }
    });
  });
  wrap.querySelectorAll('[data-mgr-toggle]').forEach((inp) => inp.addEventListener('change', () => toggleSingleMod(inp.dataset.mgrToggle, inp.checked)));
  wrap.querySelectorAll('[data-mgr-del]').forEach((btn) => btn.addEventListener('click', () => uninstallSingleMod(btn.dataset.mgrDel)));
}

async function uploadLocalModFile(file) {
  if (!file) return;
  toast(`Импортируем ${file.name}...`, 'info');
  try {
    const buf = await file.arrayBuffer();
    const resp = await fetch('/api/mods/import', {
      method: 'POST',
      headers: { 'X-Filename': encodeURIComponent(file.name), 'Content-Type': 'application/octet-stream' },
      body: buf,
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || 'Ошибка импорта');
    toast(data.message, 'ok');
    if (data.warnings && data.warnings.length) {
      data.warnings.slice(0, 2).forEach((w) => toast(w, 'err'));
    }
    await refreshStatusAndMods();
  } catch (err) {
    toast(err.message, 'err');
  }
}

async function refreshShvdnLog() {
  try {
    const res = await api('/api/logs/shvdn');
    document.getElementById('log-path-label').textContent = res.path || 'ScriptHookVDotNet.log';
    const viewer = document.getElementById('shvdn-log-viewer');
    if (!res.exists) {
      viewer.textContent = 'Файл ScriptHookVDotNet.log ещё не создан — он появится после первого запуска GTA V с SHVDN3.';
    } else {
      viewer.textContent = res.lines.join('\n') || '(Лог пуст)';
      viewer.scrollTop = viewer.scrollHeight;
    }
  } catch (err) {
    toast(err.message, 'err');
  }
}

// ─── Live GTA5-Mods.ru (80,000+ Mods & Cars) ───────────────────────────────

function buildG5mCardHtml(item) {
  const busy = state.busyMods.has(item.id);
  const badge = item.installed
    ? 'УСТАНОВЛЕН'
    : (item.outdated
      ? 'УСТАРЕЛ'
      : ((item.tags || []).find((t) => /add-?on|replace|oiv|featured/i.test(t)) || (item.tags || [])[0] || item.category));
  const encodedTitle = escapeHtml(item.title);
  return `
    <article class="mod-card glass-card">
      <div class="mod-cover-wrap" data-g5m-detail="${escapeHtml(item.slug)}" data-g5m-cat="${escapeHtml(item.category)}">
        <img src="${escapeHtml(item.image)}" alt="${encodedTitle}" loading="lazy" referrerpolicy="no-referrer" class="mod-cover-img" />
        <div class="mod-cover-overlay">
          <span class="cover-tag ${item.installed ? 'cover-tag-active' : (item.outdated ? 'cover-tag-warn' : '')}">${escapeHtml(badge)}</span>
          <span class="hotkey-badge">v${escapeHtml(item.version || '1.0')}</span>
        </div>
      </div>
      <div class="mod-body">
        <div>
          <div class="mod-name" data-g5m-detail="${escapeHtml(item.slug)}" data-g5m-cat="${escapeHtml(item.category)}">${encodedTitle}</div>
          <div class="mod-author">${escapeHtml(item.author)} · ${escapeHtml((item.tags || []).slice(0, 2).join(' · ') || item.category)}</div>
        </div>
        <div class="g5m-stats">
          ${item.rating ? `<span>★ ${escapeHtml(item.rating)}</span>` : ''}
          ${item.downloads ? `<span>↓ ${escapeHtml(item.downloads)}</span>` : ''}
          ${item.likes ? `<span>♥ ${escapeHtml(item.likes)}</span>` : ''}
        </div>
        <div class="mod-actions">
          ${item.installed
            ? `<span class="btn-installed-pill">✓ Установлен</span>`
            : `<button class="btn-install ${busy ? 'loading' : ''}" data-g5m-install="${escapeHtml(item.slug)}" data-g5m-cat="${escapeHtml(item.category)}" data-g5m-title="${encodedTitle}" data-g5m-img="${escapeHtml(item.image)}" ${busy ? 'disabled' : ''}>${busy ? 'Скачивание...' : 'Установить'}</button>`
          }
          <button class="glass-btn glass-btn-sm btn-tutorial" data-g5m-detail="${escapeHtml(item.slug)}" data-g5m-cat="${escapeHtml(item.category)}">${ICONS.book}<span>Туториал</span></button>
        </div>
      </div>
    </article>
  `;
}

function bindG5mCardEvents(container) {
  container.querySelectorAll('[data-g5m-install]').forEach((btn) => {
    btn.addEventListener('click', () => installG5mItem(btn.dataset.g5mCat, btn.dataset.g5mInstall, btn.dataset.g5mTitle, btn.dataset.g5mImg, btn));
  });
  container.querySelectorAll('[data-g5m-detail]').forEach((btn) => {
    btn.addEventListener('click', () => openG5mDrawer(btn.dataset.g5mCat, btn.dataset.g5mDetail));
  });
}

function renderG5mCategories() {
  const wrap = document.getElementById('g5m-categories');
  if (!wrap || !state.g5m.categories.length) return;
  wrap.innerHTML = state.g5m.categories.map((c) => `
    <button class="cat-pill ${!state.g5m.query && state.g5m.category === c.id ? 'active' : ''}" data-g5m-cat-btn="${c.id}">${escapeHtml(c.name)}</button>
  `).join('');
  wrap.querySelectorAll('[data-g5m-cat-btn]').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.g5m.category = btn.dataset.g5mCatBtn;
      state.g5m.query = '';
      document.getElementById('g5m-search').value = '';
      loadGta5Mods(1);
    });
  });
}

async function loadGta5Mods(page = 1) {
  const grid = document.getElementById('g5m-grid');
  grid.innerHTML = `<div class="glass-panel empty-state" style="grid-column:1/-1;">Загрузка модов с ru.gta5-mods.com...</div>`;
  try {
    const params = new URLSearchParams({
      category: state.g5m.category,
      sort: state.g5m.sort,
      query: state.g5m.query,
      page: String(page),
    });
    const res = await api(`/api/gta5mods/browse?${params.toString()}`);
    state.g5m.items = res.items || [];
    state.g5m.categories = res.categories || [];
    state.g5m.page = res.page || page;
    state.g5m.hasNext = !!res.has_next;
    state.g5m.loaded = true;
    renderG5mCategories();

    if (!state.g5m.items.length) {
      grid.innerHTML = `<div class="glass-panel empty-state" style="grid-column:1/-1;">Ничего не найдено на ru.gta5-mods.com по запросу «${escapeHtml(state.g5m.query)}».</div>`;
    } else {
      grid.innerHTML = state.g5m.items.map(buildG5mCardHtml).join('');
      bindG5mCardEvents(grid);
    }

    document.getElementById('g5m-page-label').textContent = `Страница ${state.g5m.page}${state.g5m.query ? ` · «${state.g5m.query}»` : ''}`;
    document.getElementById('btn-g5m-prev').disabled = state.g5m.page <= 1;
    document.getElementById('btn-g5m-next').disabled = !state.g5m.hasNext;
  } catch (err) {
    grid.innerHTML = `<div class="glass-panel empty-state" style="grid-column:1/-1;">Ошибка загрузки GTA5-Mods.ru: ${escapeHtml(err.message)}</div>`;
  }
}

async function loadDashboardCars() {
  const wrap = document.getElementById('dashboard-g5m-cars');
  if (!wrap) return;
  try {
    const res = await api('/api/gta5mods/browse?category=vehicles&sort=most-downloaded&page=1');
    const top4 = (res.items || []).slice(0, 4);
    if (!top4.length) return;
    wrap.innerHTML = top4.map(buildG5mCardHtml).join('');
    bindG5mCardEvents(wrap);
  } catch {
    wrap.innerHTML = `<div class="glass-panel empty-state" style="grid-column:1/-1;">Откройте вкладку «GTA5-Mods.ru» для загрузки 20 000+ машин и модов.</div>`;
  }
}

async function installG5mItem(category, slug, title, image, btnEl) {
  if (/outdated|устарел|deprecated|broken/i.test(`${title || ''} ${slug || ''}`)) {
    const ok = window.confirm(`Внимание!\n\nМод «${title || slug}» помечен как OUTDATED (устаревший).\nСтарые .oiv и метаданные могут вызвать чёрный экран или вылет в новой GTA V!\n\nТочно установить?`);
    if (!ok) return;
  }
  const idKey = `g5m_${slug.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '')}`;
  state.busyMods.add(idKey);
  if (btnEl) { btnEl.disabled = true; btnEl.textContent = 'Установка...'; btnEl.classList.add('loading'); }
  toast(`Скачиваем и настраиваем RPF / dlclist.xml для «${title || slug}» (при первом запуске ~15–30 сек)...`, 'info');
  try {
    const res = await api('/api/gta5mods/install', {
      method: 'POST',
      body: JSON.stringify({ category, slug, title, image }),
    });
    toast(res.message || 'Мод установлен!', 'ok');
    if (res.warnings && res.warnings.length) {
      res.warnings.slice(0, 2).forEach((w) => toast(w, 'err'));
    }
    await refreshStatusAndMods();
    if (state.g5m.loaded) loadGta5Mods(state.g5m.page);
    loadDashboardCars();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    state.busyMods.delete(idKey);
    if (btnEl) { btnEl.disabled = false; btnEl.textContent = 'Установить'; btnEl.classList.remove('loading'); }
  }
}

async function openG5mDrawer(category, slug) {
  document.getElementById('drawer-icon').innerHTML = iconHtml('globe');
  document.getElementById('drawer-name').textContent = 'Загрузка...';
  document.getElementById('drawer-author').textContent = 'ru.gta5-mods.com';
  document.getElementById('drawer-body').innerHTML = `<div class="empty-state">Загружаем описание и скриншоты мода...</div>`;
  document.getElementById('drawer-foot').innerHTML = '';
  document.getElementById('mod-drawer').classList.add('open');
  document.getElementById('drawer-backdrop').classList.add('open');

  try {
    const d = await api(`/api/gta5mods/detail?category=${encodeURIComponent(category)}&slug=${encodeURIComponent(slug)}`);
    document.getElementById('drawer-name').textContent = d.title;
    document.getElementById('drawer-author').textContent = `${d.author} · ru.gta5-mods.com`;
    const mainImg = (d.gallery && d.gallery[0]) || '';
    const galleryHtml = (d.gallery || []).length > 1
      ? `<div class="drawer-gallery">${d.gallery.slice(0, 6).map((u) => `<img src="${escapeHtml(u)}" referrerpolicy="no-referrer" alt="" />`).join('')}</div>`
      : '';
    const tagsHtml = (d.tags || []).map((t) => `<span class="mini-tag">${escapeHtml(t)}</span>`).join('');
    const dlcNote = (d.dlc_items && d.dlc_items.length)
      ? `<div class="drawer-section"><h4>Add-On DLC строка для dlclist.xml</h4><pre class="log-viewer">&lt;Item&gt;dlcpacks:/${escapeHtml(d.dlc_items[0])}/&lt;/Item&gt;</pre></div>`
      : '';

    document.getElementById('drawer-body').innerHTML = `
      ${mainImg ? `<img src="${escapeHtml(mainImg)}" referrerpolicy="no-referrer" class="drawer-cover-img" id="g5m-drawer-main-img" alt="${escapeHtml(d.title)}" />` : ''}
      ${galleryHtml}
      <div style="display:flex;gap:6px;flex-wrap:wrap;">${tagsHtml}</div>
      ${renderTutorialHtml(d.tutorial)}
      ${dlcNote}
      <div class="drawer-section"><h4>Описание от автора</h4><div class="drawer-desc-box">${escapeHtml(d.description || 'Описание доступно на странице мода.')}</div></div>
    `;

    document.querySelectorAll('#drawer-body .drawer-gallery img').forEach((thumb) => {
      thumb.addEventListener('click', () => {
        const mainEl = document.getElementById('g5m-drawer-main-img');
        if (mainEl) mainEl.src = thumb.src;
      });
    });

    document.getElementById('drawer-foot').innerHTML = d.installed
      ? `<button class="btn-danger-glass full-w" id="g5m-drawer-del">Удалить</button>
         <button class="glass-btn" id="g5m-drawer-web">Открыть сайт</button>`
      : `<button class="btn-primary-glass full-w" id="g5m-drawer-inst">Установить в 1 клик</button>
         <button class="glass-btn" id="g5m-drawer-web">Сайт</button>`;

    const wi = document.getElementById('g5m-drawer-web');
    if (wi) wi.addEventListener('click', () => openExternalUrl(d.page_url));
    const ii = document.getElementById('g5m-drawer-inst');
    if (ii) ii.addEventListener('click', () => installG5mItem(d.category, d.slug, d.title, mainImg, ii));
    const di = document.getElementById('g5m-drawer-del');
    if (di) di.addEventListener('click', async () => { await uninstallSingleMod(d.id); closeModDrawer(); if (state.g5m.loaded) loadGta5Mods(state.g5m.page); });
  } catch (err) {
    document.getElementById('drawer-body').innerHTML = `<div class="empty-state">Ошибка: ${escapeHtml(err.message)}</div>`;
  }
}

// ─── Wire Events & Boot ─────────────────────────────────────────────────────

async function runResetModsFolder(btnEl) {
  const ok = window.confirm('Сбросить папку mods/ (пересоздать чистый update.rpf и убрать устаревшие .oiv/аудио)?\n\nЗдоровые Add-On моды (например, цветная карта) останутся и переподключатся автоматически.');
  if (!ok) return;
  const prev = btnEl ? btnEl.textContent : '';
  if (btnEl) { btnEl.disabled = true; btnEl.textContent = 'Сброс...'; }
  toast('Пересоздаём чистый mods/update/update.rpf...', 'info');
  try {
    const res = await api('/api/mods/reset-mods', { method: 'POST' });
    toast(res.message || 'mods/ очищена!', 'ok');
    if (res.warnings && res.warnings.length) toast(res.warnings[0], 'err');
    await loadAllData();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    if (btnEl) { btnEl.disabled = false; btnEl.textContent = prev; }
  }
}

function wireEvents() {
  document.querySelectorAll('.nav-item').forEach((btn) => btn.addEventListener('click', () => switchView(btn.dataset.view)));
  document.querySelectorAll('[data-nav-jump]').forEach((btn) => btn.addEventListener('click', () => switchView(btn.dataset.navJump)));

  document.getElementById('btn-theme-toggle').addEventListener('click', () => {
    const cur = document.documentElement.getAttribute('data-theme');
    const next = cur === 'dark' ? 'light' : 'dark';
    applyTheme(next);
    toast(next === 'light' ? 'Белое фарфоровое стекло' : 'Чёрное обсидиановое стекло', 'info');
  });

  const doLaunch = async () => {
    try {
      const mode = state.status?.safe_online_mode ? 'online' : 'story';
      const res = await api('/api/launch', { method: 'POST', body: JSON.stringify({ mode }) });
      toast(res.message || 'Запуск GTA V...', 'ok');
    } catch (err) {
      toast(err.message, 'err');
    }
  };
  document.getElementById('btn-hero-launch').addEventListener('click', doLaunch);
  document.getElementById('btn-sidebar-launch').addEventListener('click', doLaunch);

  document.getElementById('mode-btn-mods').addEventListener('click', () => switchSafeOnline(false));
  document.getElementById('mode-btn-online').addEventListener('click', () => switchSafeOnline(true));

  document.getElementById('btn-refresh-all').addEventListener('click', async () => {
    await loadAllData();
    toast('Статус обновлён', 'info');
  });
  document.getElementById('btn-open-gta-top').addEventListener('click', () => {
    api('/api/open-folder', { method: 'POST', body: JSON.stringify({ target: 'gta' }) }).catch((e) => toast(e.message, 'err'));
  });

  document.getElementById('btn-install-starter-quick').addEventListener('click', () => installModPack('starter_core'));
  const rBtn1 = document.getElementById('btn-repair-all-mods');
  if (rBtn1) rBtn1.addEventListener('click', () => runRepairAllMods(rBtn1));
  const rBtn2 = document.getElementById('btn-manager-repair-all');
  if (rBtn2) rBtn2.addEventListener('click', () => runRepairAllMods(rBtn2));
  const resetBtn = document.getElementById('btn-reset-mods');
  if (resetBtn) resetBtn.addEventListener('click', () => runResetModsFolder(resetBtn));

  document.getElementById('mod-search').addEventListener('input', (e) => {
    state.searchQuery = e.target.value;
    renderModsGrid();
  });
  document.querySelectorAll('#source-filter [data-src]').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.activeSource = btn.dataset.src;
      document.querySelectorAll('#source-filter [data-src]').forEach((b) => b.classList.toggle('active', b === btn));
      renderModsGrid();
    });
  });
  document.getElementById('filter-installed-only').addEventListener('change', (e) => {
    state.installedOnly = e.target.checked;
    renderModsGrid();
  });

  document.getElementById('btn-close-drawer').addEventListener('click', closeModDrawer);
  document.getElementById('drawer-backdrop').addEventListener('click', closeModDrawer);

  document.getElementById('btn-save-settings').addEventListener('click', saveAllSettings);
  document.getElementById('btn-reload-settings').addEventListener('click', loadSettings);
  document.getElementById('btn-open-backups').addEventListener('click', openBackupsModal);
  document.getElementById('btn-close-backups').addEventListener('click', () => {
    document.getElementById('backups-modal').classList.remove('open');
  });

  const dz = document.getElementById('mod-dropzone');
  const fi = document.getElementById('mod-file-input');
  document.getElementById('btn-browse-mod').addEventListener('click', () => fi.click());
  fi.addEventListener('change', () => { if (fi.files[0]) uploadLocalModFile(fi.files[0]); fi.value = ''; });
  ['dragenter', 'dragover'].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add('dragover'); }));
  ['dragleave', 'drop'].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove('dragover'); }));
  dz.addEventListener('drop', (e) => { const file = e.dataTransfer?.files?.[0]; if (file) uploadLocalModFile(file); });

  document.getElementById('btn-open-shv-site').addEventListener('click', () => openExternalUrl('http://www.dev-c.com/gtav/scripthookv/'));

  document.getElementById('btn-save-gta-path').addEventListener('click', async () => {
    const val = document.getElementById('gta-path-input').value.trim();
    try {
      await api('/api/config', { method: 'POST', body: JSON.stringify({ gta_path: val }) });
      toast('Путь к GTA V сохранён!', 'ok');
      await loadAllData();
    } catch (err) {
      toast(err.message, 'err');
    }
  });

  document.querySelectorAll('[data-folder]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api('/api/open-folder', { method: 'POST', body: JSON.stringify({ target: btn.dataset.folder }) }).catch((e) => toast(e.message, 'err'));
    });
  });

  document.getElementById('btn-refresh-log').addEventListener('click', refreshShvdnLog);

  // Live GTA5-Mods.ru events
  const runG5mSearch = () => {
    state.g5m.query = document.getElementById('g5m-search').value.trim();
    loadGta5Mods(1);
  };
  document.getElementById('btn-g5m-search').addEventListener('click', runG5mSearch);
  document.getElementById('g5m-search').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') runG5mSearch();
  });
  document.getElementById('g5m-sort').addEventListener('change', (e) => {
    state.g5m.sort = e.target.value;
    loadGta5Mods(1);
  });
  document.querySelectorAll('#g5m-quick-chips [data-q]').forEach((chip) => {
    chip.addEventListener('click', () => {
      document.getElementById('g5m-search').value = chip.dataset.q;
      state.g5m.query = chip.dataset.q;
      loadGta5Mods(1);
    });
  });
  document.getElementById('btn-g5m-prev').addEventListener('click', () => {
    if (state.g5m.page > 1) loadGta5Mods(state.g5m.page - 1);
  });
  document.getElementById('btn-g5m-next').addEventListener('click', () => {
    if (state.g5m.hasNext) loadGta5Mods(state.g5m.page + 1);
  });
}

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  hydrateStaticIcons();
  startHeroCanvas();
  wireEvents();
  loadAllData();
});
