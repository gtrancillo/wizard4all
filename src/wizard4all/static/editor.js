/* Wizard4All no-code editor: edits a JSON model of the wizard, saves it as YAML via the API. */
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = Wizard4All.esc;
  const UI = {
    en: { general: 'General', steps: 'Steps', dest: 'Destinations (on submit)', addStep: '＋ Step', addField: '＋ Field', addAct: '＋ Destination', title: 'Title', emoji: 'Emoji', accent: 'Color', desc: 'Description', submit: 'Submit button', done: 'Done message', summary: 'Summary (template)', showIf: 'Show only if…', noCond: 'Always shown', addCond: '＋ condition', saved: 'Saved', type: 'Type', label: 'Label', hint: 'Hint', required: 'Required', def: 'Default value', defTpl: 'Default (template)', min: 'Min', max: 'Max', step: 'Step', unit: 'Unit', options: 'Options', addOpt: '＋ option', sortAsc: 'Sort by value, ascending (numbers as numbers)', sortDesc: 'Sort by value, descending', sortAscS: 'Ascending', sortDescS: 'Descending', dragOpt: 'Drag to reorder', fieldId: 'Field id', stepId: 'Step id', remove: 'Remove', conn: 'Connection', optional: '(optional)', showTitle: 'Show title on the page', finish: 'When finished', finStay: 'Stay on the final screen', theme: 'Theme', thServer: 'Server default', thWizard: 'Wizard theme', thAuto: 'Auto (light/dark)', thLight: 'Light', thDark: 'Dark', thClassic: 'Classic', thRetro: 'Retro 8-bit', thHint: 'Look of the page: colours, buttons and progress bar. A link with ?theme=retro (light, dark, classic, auto) wins over this.', settings: 'Server settings', setTitle: 'Server settings', setHint: 'Saved in config.yaml as soon as you change them; its other lines and comments stay as they are.', srvTheme: 'Default theme', srvThemeHint: 'For every wizard that does not choose its own. A link with ?theme= wins.', srvLang: 'Default language', srvLangBrowser: 'The browser\'s', srvLangHint: 'For pages opened without ?lang=, and for this editor until you pick one.', srvTz: 'Time zone', srvTzHint: 'For now() in templates, e.g. Europe/Madrid or America/Guayaquil. Empty: the TZ variable', srvSaved: 'Saved', about: 'About', aboutText: 'Multi-step wizards defined in YAML, with a no-code editor and a call history. Answers go to Home Assistant, webhooks, MQTT… Free software (MIT licence).', repo: 'Repository on GitHub', docs: 'Documentation', issue: 'Report a problem', licence: 'Licence', version: 'Version', finUrl: 'Go to a page', finClose: 'Close (or go back)', finPage: 'Page', finDelay: 'Wait (s)', finHint: 'Inside a Home Assistant panel "/" is HA\'s home and "/lovelace/kitchen" a dashboard. Close: if the app or browser does not let the page close, it goes to the page above, or back.', link: 'Link', linkHint: 'Opens this wizard: use it in notifications (clickAction / url / uri).', confirmStep: 'Summary/confirm screen', preview: 'Live preview', del: 'Delete', up: 'Move up', down: 'Move down', pvStep: 'Preview this step', pvFull: 'Full wizard (all steps)', pvSummary: 'Summary screen', ignoreCond: 'Ignore conditions', paused: 'Preview paused until this is fixed:', save: 'Save', previewBtn: 'Preview', translations: 'Translations', oneLang: 'Single language', delWiz: 'Delete wizard', history: 'History', saveHistory: 'Keep history', text: 'Text', regex: 'Pattern (regex)', eg: 'e.g.', value: 'value', on: 'on', yes: 'yes', no: 'no',
      condJson: 'Compound condition all / any / not (JSON)', op_equals: 'is', op_not_equals: 'is not', op_in: 'is one of', op_not_in: 'is none of', op_gt: 'greater than', op_lt: 'less than', op_truthy: 'has a value (yes/no)',
      defFrom: 'Default from (connection)', attribute: 'attribute', name: 'Name', headers: 'Headers', body: 'Body', format: 'Format', retries: 'Retries', data: 'Data', topic: 'Topic', payload: 'Payload', retain: 'retain',
      emptyJson: '(empty = all answers as JSON)', emptyVars: '(empty = all answers as variables)', argLine: 'one argument per line', cmdOff: '⚠ command actions are disabled on this server (WIZARD4ALL_ALLOW_COMMANDS=1)',
      when: 'Run only if…', contErr: 'Continue if it fails', m_script: 'script', m_service: 'service', m_event: 'event',
      ty_text: 'text', ty_textarea: 'long text', ty_number: 'number', ty_slider: 'slider', ty_toggle: 'switch', ty_select: 'list', ty_chips: 'chips (one)', ty_multichips: 'chips (several)', ty_buttons: 'big buttons', ty_date: 'date', ty_time: 'time', ty_info: 'info',
      fieldWord: 'Field', optWord: 'Option', stepWord: 'Step', nameWord: 'Name', newId: 'ID (lowercase letters, digits, - _):', discard: 'Discard unsaved changes?', delQ: 'Delete', dryNote: 'Dry-run: the send button shows what would be sent, without sending.',
      newBtn: '＋ New', tabBuilder: 'Builder', tabYaml: 'YAML', tabHistory: 'History', yHint: 'Changes here go to the builder and the preview by themselves. The Save button (top right) saves this text as it is, comments included.', yOk: 'Valid: the builder and the preview are up to date. Save to keep it.', yErr: 'There is an error (shown above): fix it before saving.', close: 'Close', open: 'Open', screen: 'Screen to preview' },
    es: { general: 'General', steps: 'Pasos', dest: 'Destinos (al enviar)', addStep: '＋ Paso', addField: '＋ Campo', addAct: '＋ Destino', title: 'Título', emoji: 'Emoji', accent: 'Color', desc: 'Descripción', submit: 'Botón de envío', done: 'Mensaje final', summary: 'Resumen (plantilla)', showIf: 'Mostrar solo si…', noCond: 'Siempre visible', addCond: '＋ condición', saved: 'Guardado', type: 'Tipo', label: 'Etiqueta', hint: 'Ayuda', required: 'Obligatorio', def: 'Valor por defecto', defTpl: 'Defecto (plantilla)', min: 'Mín', max: 'Máx', step: 'Paso', unit: 'Unidad', options: 'Opciones', addOpt: '＋ opción', sortAsc: 'Ordenar por valor, ascendente (los números como números)', sortDesc: 'Ordenar por valor, descendente', sortAscS: 'Ascendente', sortDescS: 'Descendente', dragOpt: 'Arrastrá para reordenar', fieldId: 'Id del campo', stepId: 'Id del paso', remove: 'Quitar', conn: 'Conexión', optional: '(opcional)', showTitle: 'Mostrar título en la página', finish: 'Al terminar', finStay: 'Quedarse en la pantalla final', theme: 'Tema', thServer: 'El del servidor', thWizard: 'Tema del wizard', thAuto: 'Automático (claro/oscuro)', thLight: 'Claro', thDark: 'Oscuro', thClassic: 'Clásico', thRetro: 'Retro 8 bits', thHint: 'Aspecto de la página: colores, botones y barra de progreso. Un link con ?theme=retro (light, dark, classic, auto) tiene prioridad sobre esto.', settings: 'Configuración del servidor', setTitle: 'Configuración del servidor', setHint: 'Se guarda en config.yaml apenas la cambiás; el resto del archivo y sus comentarios quedan igual.', srvTheme: 'Tema por defecto', srvThemeHint: 'Para todos los wizards que no eligen uno propio. Un link con ?theme= tiene prioridad.', srvLang: 'Idioma por defecto', srvLangBrowser: 'El del navegador', srvLangHint: 'Para las páginas abiertas sin ?lang=, y para este editor hasta que elijas uno.', srvTz: 'Zona horaria', srvTzHint: 'Para now() en las plantillas, por ejemplo Europe/Madrid o America/Guayaquil. Vacío: la variable TZ', srvSaved: 'Guardado', about: 'Acerca de', aboutText: 'Asistentes paso a paso definidos en YAML, con editor sin código e historial de llamados. Las respuestas van a Home Assistant, webhooks, MQTT… Software libre (licencia MIT).', repo: 'Repositorio en GitHub', docs: 'Documentación', issue: 'Reportar un problema', licence: 'Licencia', version: 'Versión', finUrl: 'Ir a una página', finClose: 'Cerrar (o volver atrás)', finPage: 'Página', finDelay: 'Esperar (s)', finHint: 'Dentro de un panel de Home Assistant, "/" es el inicio de HA y "/lovelace/cocina" un panel. Cerrar: si la app o el navegador no dejan cerrar la página, va a la página de arriba o vuelve atrás.', link: 'Link', linkHint: 'Abre este wizard: usalo en las notificaciones (clickAction / url / uri).', confirmStep: 'Pantalla de resumen/confirmación', preview: 'Vista previa en vivo', del: 'Eliminar', up: 'Subir', down: 'Bajar', pvStep: 'Ver este paso', pvFull: 'Wizard completo (todos los pasos)', pvSummary: 'Pantalla de resumen', ignoreCond: 'Ignorar condiciones', paused: 'Vista previa en pausa hasta corregir esto:', save: 'Guardar', previewBtn: 'Vista previa', translations: 'Traducciones', oneLang: 'Un solo idioma', delWiz: 'Eliminar wizard', history: 'Historial', saveHistory: 'Guardar historial', text: 'Texto', regex: 'Patrón (regex)', eg: 'ej.', value: 'valor', on: 'activado', yes: 'sí', no: 'no',
      condJson: 'Condición compuesta all / any / not (JSON)', op_equals: 'es igual a', op_not_equals: 'es distinto de', op_in: 'es uno de', op_not_in: 'no es ninguno de', op_gt: 'mayor que', op_lt: 'menor que', op_truthy: 'tiene valor (sí/no)',
      defFrom: 'Defecto desde (conexión)', attribute: 'atributo', name: 'Nombre', headers: 'Cabeceras', body: 'Cuerpo', format: 'Formato', retries: 'Reintentos', data: 'Datos', topic: 'Tópico', payload: 'Contenido', retain: 'retener',
      emptyJson: '(vacío = todas las respuestas como JSON)', emptyVars: '(vacío = todas las respuestas como variables)', argLine: 'un argumento por línea', cmdOff: '⚠ las acciones de comando están desactivadas en este servidor (WIZARD4ALL_ALLOW_COMMANDS=1)',
      when: 'Ejecutar solo si…', contErr: 'Seguir aunque falle', m_script: 'script', m_service: 'servicio', m_event: 'evento',
      ty_text: 'texto', ty_textarea: 'texto largo', ty_number: 'número', ty_slider: 'deslizador', ty_toggle: 'interruptor', ty_select: 'lista', ty_chips: 'chips (uno)', ty_multichips: 'chips (varios)', ty_buttons: 'botones grandes', ty_date: 'fecha', ty_time: 'hora', ty_info: 'información',
      fieldWord: 'Campo', optWord: 'Opción', stepWord: 'Paso', nameWord: 'Nombre', newId: 'ID (minúsculas, números, - _):', discard: '¿Descartar los cambios sin guardar?', delQ: '¿Eliminar', dryNote: 'Prueba: el botón de envío muestra lo que se enviaría, sin enviarlo.',
      newBtn: '＋ Nuevo', tabBuilder: 'Constructor', tabYaml: 'YAML', tabHistory: 'Historial', yHint: 'Lo que cambies acá pasa solo al constructor y a la vista previa. El botón Guardar (arriba a la derecha) guarda este texto tal cual, con tus comentarios.', yOk: 'Válido: el constructor y la vista previa están al día. Guardá para conservarlo.', yErr: 'Hay un error (se muestra arriba): corregilo antes de guardar.', close: 'Cerrar', open: 'Abrir', screen: 'Pantalla a previsualizar' },
  };
  let lang = localStorage.getItem('wz_uilang') || (navigator.language || 'en').slice(0, 2); if (!UI[lang]) lang = 'en';
  const t = k => UI[lang][k] || k;
  const IC = {
    trash: '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M6 6l1 14h10l1-14"/><path d="M10 10v7M14 10v7"/>',
    x: '<path d="M6 6l12 12M18 6L6 18"/>', up: '<path d="M12 19V5M5 12l7-7 7 7"/>', down: '<path d="M12 5v14M5 12l7 7 7-7"/>',
    eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
    sortUp: '<path d="M7 20V4M3 8l4-4 4 4"/><path d="M14 6h7M14 12h5M14 18h3"/>',
    sortDown: '<path d="M7 4v16M3 16l4 4 4-4"/><path d="M14 6h3M14 12h5M14 18h7"/>',
    grip: '<circle cx="9" cy="6" r="1.3"/><circle cx="15" cy="6" r="1.3"/><circle cx="9" cy="12" r="1.3"/><circle cx="15" cy="12" r="1.3"/><circle cx="9" cy="18" r="1.3"/><circle cx="15" cy="18" r="1.3"/>',
  };
  const ico = n => `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]}</svg>`;
  const btn = (act, attrs, icon, title, cls = 's') => `<button class="${cls}" data-act="${act}" ${attrs} title="${esc(title)}" aria-label="${esc(title)}">${ico(icon)}</button>`;
  const rmBtn = (p, i) => btn('rm', `data-p="${p}" data-i="${i}"`, 'trash', t('del'), 's d');
  const mvBtns = (p, i) => btn('mv', `data-p="${p}" data-i="${i}" data-d="-1"`, 'up', t('up')) + btn('mv', `data-p="${p}" data-i="${i}" data-d="1"`, 'down', t('down'));
  const grip = `<span class="handle" data-handle="1">${ico('grip')}</span>`;
  const TYPES = ['text', 'textarea', 'number', 'slider', 'toggle', 'select', 'chips', 'multichips', 'buttons', 'date', 'time', 'info'];
  const OPS = ['equals', 'not_equals', 'in', 'not_in', 'gt', 'lt', 'truthy'];
  let M = null, ID = null, INFO = {}, SCHEMA = { connections: {} }, TOKEN = sessionStorage.getItem('wz_tok') || '', pv = null, dirty = false,
    ysrc = 'file';   // what the YAML tab shows: 'file' (the saved file), 'model' (builder changed since) or 'yaml' (typed there)

  // ---------------------------------------------------------------- api
  async function api(path, opt = {}) {
    const r = await fetch('api/' + path, { ...opt, headers: { 'Content-Type': 'application/json', 'X-Admin-Token': TOKEN, ...(opt.headers || {}) } });
    const j = await r.json().catch(() => ({}));
    if (r.status === 401) { const t = prompt('Admin token'); if (t === null) throw Object.assign(new Error('admin token required'), { errors: [{ path: '', message: 'admin token required' }] }); TOKEN = t; sessionStorage.setItem('wz_tok', TOKEN); return api(path, opt); }
    if (!r.ok) { const e = new Error('api'); e.errors = j.detail?.errors || [{ path: '', message: typeof j.detail === 'string' ? j.detail : r.statusText }]; throw e; }
    return j;
  }
  const post = (p, b) => api(p, { method: 'POST', body: JSON.stringify(b) });
  // errors show up twice: at the top of the builder AND inside the sticky preview, so they are never off-screen while typing
  function showErrors(errs) {
    const b = $('#errs'), q = $('#perrs');
    if (!errs || !errs.length) { b.style.display = 'none'; q.style.display = 'none'; return; }
    const list = errs.map(e => `<div><code>${esc(e.path)}</code> ${esc(e.message)}</div>`).join('');
    b.style.display = 'block'; b.innerHTML = '<b>⚠️</b> ' + list;
    q.style.display = 'block'; q.innerHTML = `<b>⚠️ ${esc(t('paused'))}</b>` + list;
  }
  function toast(m) { const x = $('#toast'); x.textContent = m; x.style.display = 'block'; setTimeout(() => x.style.display = 'none', 1600); }

  // ---------------------------------------------------------------- path helpers
  const getp = (o, p) => p.split('.').reduce((a, k) => (a == null ? a : a[k]), o);
  function setp(o, p, v) { const ks = p.split('.'); const last = ks.pop(); const par = ks.reduce((a, k) => a[k], o); if (v === '' || v === undefined || v === null) { if (Array.isArray(par)) par[last] = v; else delete par[last]; } else par[last] = v; }

  // ---------------------------------------------------------------- field widgets
  function txt(p, ph = '') { const v = getp(M, p); return `<input type="text" data-p="${p}" value="${esc(v ?? '')}" placeholder="${esc(ph)}">`; }
  function area(p, rows = 3, ph = '') { return `<textarea data-p="${p}" rows="${rows}" placeholder="${esc(ph)}">${esc(getp(M, p) ?? '')}</textarea>`; }
  function num(p, ph = '') { const v = getp(M, p); return `<input type="number" step="any" data-p="${p}" data-num="1" value="${esc(v ?? '')}" placeholder="${esc(ph)}">`; }
  function chk(p, label, defTrue) { const v = getp(M, p); const on = defTrue ? v !== false : !!v; return `<label style="display:flex;gap:6px;align-items:center;flex:none"><input type="checkbox" data-p="${p}" data-chk="${defTrue ? 't' : '1'}" ${on ? 'checked' : ''}> ${esc(label)}</label>`; }
  const THEMES = ['auto', 'light', 'dark', 'classic', 'retro'];
  let SRV = {};   // server settings (default theme), loaded at start
  const thLabel = o => t({ auto: 'thAuto', light: 'thLight', dark: 'thDark', classic: 'thClassic', retro: 'thRetro' }[o]);
  function sel(p, opts, blank, lab = o => o) { const v = getp(M, p); return `<select data-p="${p}">${blank !== undefined ? `<option value="">${esc(blank)}</option>` : ''}${opts.map(o => `<option value="${esc(o)}" ${o === v ? 'selected' : ''}>${esc(lab(o))}</option>`).join('')}</select>`; }
  // text that can be plain or {en, es}
  function i18n(p, { area: isArea = false, ph = '' } = {}) {
    const v = getp(M, p), multi = v && typeof v === 'object';
    const one = (val, attr) => isArea ? `<textarea rows="2" ${attr}>${esc(val ?? '')}</textarea>` : `<input type="text" ${attr} value="${esc(val ?? '')}" placeholder="${esc(ph)}">`;
    if (!multi) return `<div class="i18n">${one(v, `data-p="${p}"`)}<button class="s" data-act="i18n-on" data-p="${p}" title="${esc(t('translations'))}" aria-label="${esc(t('translations'))}">${ico('globe')}</button></div>`;
    return `<div class="i18n"><div class="langs">${['en', 'es'].map(l => `<div><span>${l}</span>${one(v[l], `data-p="${p}.${l}"`)}</div>`).join('')}</div><button class="s" data-act="i18n-off" data-p="${p}" title="${esc(t('oneLang'))}" aria-label="${esc(t('oneLang'))}">${ico('x')}</button></div>`;
  }
  function condEditor(p, label) {
    const c = getp(M, p);
    if (!c) return `<div class="row"><label>${esc(label)}</label><span class="hint2" style="flex:1">${t('noCond')}</span><button class="s" data-act="cond-add" data-p="${p}">${t('addCond')}</button></div>`;
    const op = OPS.find(o => o in c);
    const fieldIds = allFieldIds();
    if (c.field && op && Object.keys(c).length === 2) {
      let val = c[op]; if (op === 'in' || op === 'not_in') val = (val || []).join(', ');
      return `<div class="row"><label>${esc(label)}</label><div class="cond">
        <select data-cond="${p}" data-k="field"><option value=""></option>${fieldIds.map(f => `<option ${f === c.field ? 'selected' : ''}>${esc(f)}</option>`).join('')}</select>
        <select data-cond="${p}" data-k="op">${OPS.map(o => `<option value="${o}" ${o === op ? 'selected' : ''}>${esc(t('op_' + o))}</option>`).join('')}</select>
        ${op === 'truthy' ? `<select data-cond="${p}" data-k="val"><option value="true" ${c.truthy ? 'selected' : ''}>${t('yes')}</option><option value="false" ${!c.truthy ? 'selected' : ''}>${t('no')}</option></select>` : `<input type="text" data-cond="${p}" data-k="val" value="${esc(val ?? '')}" placeholder="${op.includes('in') ? 'a, b, c' : t('value')}">`}
        </div>${btn('cond-del', `data-p="${p}"`, 'x', t('del'), 's d')}</div>`;
    }
    return `<div class="row"><label>${esc(label)}</label><textarea data-json="${p}" rows="3">${esc(JSON.stringify(c, null, 1))}</textarea>${btn('cond-del', `data-p="${p}"`, 'x', t('del'), 's d')}</div><div class="hint2">${t('condJson')}</div>`;
  }
  function allFieldIds() { return (M.steps || []).flatMap(s => (s.fields || []).filter(f => f.type !== 'info').map(f => f.id)); }
  const connsOf = type => Object.entries(SCHEMA.connections).filter(([, ty]) => ty === type).map(([n]) => n);

  // ---------------------------------------------------------------- builder render
  function fieldHtml(sp, fi) {
    const p = `${sp}.fields.${fi}`, f = getp(M, p), ty = f.type || 'text';
    let h = `<div class="field" draggable="false" data-drag="${sp}.fields" data-i="${fi}">
      <div class="head">${grip}<b>${esc(f.id)} <small style="color:var(--mut);font-weight:400">· ${esc(ty)}</small></b>
      ${mvBtns(sp + '.fields', fi)}${rmBtn(sp + '.fields', fi)}</div>
      <div class="row"><label>${t('fieldId')}</label>${txt(p + '.id')}<label>${t('type')}</label>${sel(p + '.type', TYPES, undefined, o => t('ty_' + o))}</div>
      <div class="row"><label>${t('label')}</label>${i18n(p + '.label')}</div>`;
    if (ty === 'toggle' || ty === 'info') h += `<div class="row"><label>${t('text')}</label>${i18n(p + '.text', { area: ty === 'info' })}</div>`;
    if (ty !== 'info') h += `<div class="row"><label>${t('hint')}</label>${i18n(p + '.hint')}</div><div class="row">${chk(p + '.required', t('required'))}</div>`;
    if (['number', 'slider'].includes(ty)) h += `<div class="row"><label>${t('min')}</label>${num(p + '.min')}<label>${t('max')}</label>${num(p + '.max')}<label>${t('step')}</label>${num(p + '.step')}<label>${t('unit')}</label>${i18n(p + '.unit')}</div>`;
    if (['text', 'textarea'].includes(ty)) h += `<div class="row"><label>${t('regex')}</label>${txt(p + '.pattern', t('eg') + ' [0-9]{4}')}</div>`;
    if (['select', 'chips', 'multichips', 'buttons'].includes(ty)) {
      h += `<div class="row"><label>${t('options')}</label><div style="flex:1">` + (f.options || []).map((o, oi) => `<div class="row opt" style="margin:3px 0" data-drag="${p}.options" data-i="${oi}">${grip}<input type="text" data-p="${p}.options.${oi}.value" data-auto="1" value="${esc(o.value ?? '')}" placeholder="${t('value')}" style="max-width:110px"><div style="flex:1">${i18n(p + '.options.' + oi + '.label')}</div>${rmBtn(p + '.options', oi)}</div>`).join('') + `<div class="row" style="margin-top:4px"><button class="s" data-act="opt-add" data-p="${p}.options">${t('addOpt')}</button>${(f.options || []).length > 1 ? `<span style="flex:1"></span><button class="s" data-act="opt-sort" data-d="1" data-p="${p}.options" title="${esc(t('sortAsc'))}">${ico('sortUp')} ${esc(t('sortAscS'))}</button><button class="s" data-act="opt-sort" data-d="-1" data-p="${p}.options" title="${esc(t('sortDesc'))}">${ico('sortDown')} ${esc(t('sortDescS'))}</button>` : ''}</div></div></div>`;
    }
    if (ty !== 'info') {
      const dv = f.default;
      h += `<div class="row"><label>${t('def')}</label>${ty === 'toggle' ? chk(p + '.default', t('on')) : `<input type="text" data-p="${p}.default" data-auto="1" value="${esc(dv ?? '')}">`}<label>${t('defTpl')}</label>${txt(p + '.default_template', "{{ state('ha','sensor.x') }}")}</div>`;
      const conns = Object.keys(SCHEMA.connections).filter(n => ['homeassistant', 'http'].includes(SCHEMA.connections[n]));
      if (conns.length) {
        const df = f.default_from;
        h += `<div class="row"><label>${t('defFrom')}</label><select data-df="${p}" data-k="connection"><option value="">—</option>${conns.map(c => `<option ${df?.connection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>` +
          (df ? (SCHEMA.connections[df.connection] === 'homeassistant' ? `<input type="text" data-df="${p}" data-k="entity" value="${esc(df.entity ?? '')}" placeholder="entity_id"><input type="text" data-df="${p}" data-k="attribute" value="${esc(df.attribute ?? '')}" placeholder="${t('attribute')}">` : `<input type="text" data-df="${p}" data-k="path" value="${esc(df.path ?? '')}" placeholder="/path"><input type="text" data-df="${p}" data-k="pick" value="${esc(df.pick ?? '')}" placeholder="json.key">`) : '') + `</div>`;
      }
    }
    h += condEditor(p + '.show_if', t('showIf'));
    return h + `</div>`;
  }
  // The address that opens a wizard, for notifications. Inside Home Assistant it is the panel's own address: the add-on
  // panel reads ?w= from it, a hass_ingress panel takes the page in ?index=. Elsewhere it is this server's address.
  function wizardLink(id) {
    const q = '?w=' + encodeURIComponent(id);
    try {
      if (window.parent !== window) {
        const p = window.parent.location.pathname;
        if (location.pathname.startsWith('/api/hassio_ingress/')) return p + q;
        if (location.pathname.startsWith('/api/ingress/')) return p + '?index=' + encodeURIComponent('/' + q);
      }
    } catch (e) { /* parent on another origin */ }
    return location.origin + location.pathname.replace(/editor\/?$/, '') + q;
  }
  function stepHtml(si) {
    const p = `steps.${si}`, s = M.steps[si];
    return `<div class="step" data-drag="steps" data-i="${si}">
      <div class="head">${grip}<b>${si + 1}. ${esc((typeof s.title === 'object' ? (s.title?.en || s.title?.es || '') : s.title || '') || s.id)}</b>
      ${btn('pv-step', `data-i="${si}"`, 'eye', t('pvStep'))}${mvBtns('steps', si)}${rmBtn('steps', si)}</div>
      <div class="row"><label>${t('stepId')}</label>${txt(p + '.id')}</div>
      <div class="row"><label>${t('title')}</label>${i18n(p + '.title', { ph: t('optional') })}</div>
      <div class="row"><label>${t('desc')}</label>${i18n(p + '.description', { area: true })}</div>
      ${condEditor(p + '.show_if', t('showIf'))}
      ${(s.fields || []).map((_, fi) => fieldHtml(p, fi)).join('')}
      <button class="s p" data-act="field-add" data-p="${p}">${t('addField')}</button></div>`;
  }
  function kv(obj) { return Object.entries(obj || {}).map(([k, v]) => `${k}: ${v}`).join('\n'); }
  function actHtml(ai) {
    const p = `on_submit.${ai}`, a = M.on_submit[ai], ty = a.type;
    let h = `<div class="step" data-drag="on_submit" data-i="${ai}"><div class="head">${grip}<b>${esc(a.name || ty)} <small style="color:var(--mut);font-weight:400">· ${ty}</small></b>
      ${mvBtns('on_submit', ai)}${rmBtn('on_submit', ai)}</div>
      <div class="row"><label>${t('name')}</label>${txt(p + '.name')}</div>`;
    if (ty === 'webhook') {
      h += `<div class="row"><label>${t('conn')}</label><select data-p="${p}.connection"><option value="">—</option>${connsOf('http').map(c => `<option ${a.connection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>${sel(p + '.method', ['POST', 'PUT', 'PATCH', 'GET', 'DELETE'])}</div>
        <div class="row"><label>URL</label>${txt(p + '.url', 'https://… or /path')}</div>
        <div class="row"><label>${t('headers')}</label><textarea data-kv="${p}.headers" rows="2" placeholder="Authorization: Bearer …">${esc(kv(a.headers))}</textarea></div>
        <div class="row"><label>${t('body')}</label><textarea data-bodyjson="${p}.body" rows="4" placeholder="${esc(t('emptyJson'))}  {&quot;days&quot;: &quot;{{ days }}&quot;}">${a.body == null ? '' : esc(typeof a.body === 'string' ? a.body : JSON.stringify(a.body, null, 1))}</textarea></div>
        <div class="row"><label>${t('format')}</label>${sel(p + '.body_format', ['json', 'form', 'raw'])}<label>${t('retries')}</label>${num(p + '.retries')}</div>`;
    } else if (ty === 'homeassistant') {
      const mode = a.script != null ? 'script' : a.service != null ? 'service' : 'event';
      h += `<div class="row"><label>${t('conn')}</label><select data-p="${p}.connection"><option value="">—</option>${connsOf('homeassistant').map(c => `<option ${a.connection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>
        <select data-hamode="${p}">${['script', 'service', 'event'].map(m => `<option value="${m}" ${m === mode ? 'selected' : ''}>${t('m_' + m)}</option>`).join('')}</select></div>
        <div class="row"><label>${t('m_' + mode)}</label>${txt(p + '.' + mode, mode === 'script' ? 'script_name' : mode === 'service' ? 'domain.service' : 'event_name')}</div>
        <div class="row"><label>${t('data')}</label><textarea data-bodyjson="${p}.data" rows="3" placeholder='${mode === 'script' ? esc(t('emptyVars')) : '{"entity_id": "light.x"}'}'>${a.data && Object.keys(a.data).length ? esc(JSON.stringify(a.data, null, 1)) : ''}</textarea></div>`;
    } else if (ty === 'mqtt') {
      h += `<div class="row"><label>${t('conn')}</label><select data-p="${p}.connection"><option value="">—</option>${connsOf('mqtt').map(c => `<option ${a.connection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select></div>
        <div class="row"><label>${t('topic')}</label>${txt(p + '.topic', 'home/wizard/{{ wizard.id }}')}</div>
        <div class="row"><label>${t('payload')}</label><textarea data-bodyjson="${p}.payload" rows="3" placeholder="${esc(t('emptyJson'))}">${a.payload == null ? '' : esc(typeof a.payload === 'string' ? a.payload : JSON.stringify(a.payload, null, 1))}</textarea></div>
        <div class="row">${chk(p + '.retain', t('retain'))}<label>QoS</label>${num(p + '.qos')}</div>`;
    } else if (ty === 'command') {
      h += `${SCHEMA.commands_allowed ? '' : `<div class="warn">${esc(t('cmdOff'))}</div>`}
        <div class="row"><label>argv</label><textarea data-lines="${p}.argv" rows="3" placeholder="${esc(t('argLine'))}">${esc((a.argv || []).join('\n'))}</textarea></div>
        <div class="row"><label>stdin</label>${sel(p + '.stdin', ['json', 'none'])}</div>`;
    }
    h += condEditor(p + '.when', t('when'));
    h += `<div class="row">${chk(p + '.continue_on_error', t('contErr'))}</div></div>`;
    return h;
  }
  function render() {
    if (!M) { $('#tab-b').innerHTML = ''; return; }
    const sc = window.scrollY;
    $('#tab-b').innerHTML = `
      <div class="panel"><h4>${t('general')}</h4>
        <div class="row"><label>ID</label><b style="flex:1">${esc(ID)}</b></div>
        <div class="row"><label>${t('link')}</label><input readonly data-link value="${esc(wizardLink(ID))}" onclick="this.select()"></div>
        <div class="hint2">${esc(t('linkHint'))}</div>
        <div class="row"><label>${t('title')}</label>${i18n('title')}</div>
        <div class="row"><label>${t('emoji')}</label>${txt('emoji')}<label>${t('accent')}</label><input type="color" data-p="accent" value="${esc(M.accent || '#4f9dff')}"></div>
        <div class="row"><label>${t('theme')}</label>${sel('theme', THEMES, `${t('thServer')} (${thLabel(SRV.theme || 'auto')})`, thLabel)}</div><div class="hint2">${esc(t('thHint'))}</div>
        <div class="row"><label>${t('desc')}</label>${i18n('description')}</div>
        <div class="row"><label>${t('submit')}</label>${i18n('submit_label')}</div>
        <div class="row"><label>${t('done')}</label>${i18n('done_message')}</div>
        <div class="row"><label>${t('finish')}</label>${sel('finish', ['stay', 'url', 'close'], undefined, o => t({ stay: 'finStay', url: 'finUrl', close: 'finClose' }[o]))}${(M.finish || 'stay') !== 'stay' ? `<label>${t('finDelay')}</label>${num('finish_delay', '3')}` : ''}</div>
        ${(M.finish || 'stay') !== 'stay' ? `<div class="row"><label>${t('finPage')}</label>${txt('finish_url', '/')}</div><div class="hint2">${esc(t('finHint'))}</div>` : ''}
        <div class="row"><label>${t('summary')}</label>${i18n('summary', { area: true })}</div>
        <div class="hint2">{{ field_id }} · {{ (now() + timedelta(days=days)).strftime('%d/%m') }} · {{ state('conn','entity') }}</div>
        <div class="row">${chk('show_title', t('showTitle'), true)}${chk('confirm', t('confirmStep'), true)}${chk('history', t('saveHistory'), true)}</div></div>
      <div class="panel"><h4>${t('steps')}</h4>${(M.steps || []).map((_, i) => stepHtml(i)).join('')}<button class="s p" data-act="step-add">${t('addStep')}</button></div>
      <div class="panel"><h4>${t('dest')}</h4>${(M.on_submit || []).map((_, i) => actHtml(i)).join('')}
        <div class="row">${['webhook', 'homeassistant', 'mqtt', 'command'].map(x => `<button class="s p" data-act="act-add" data-t="${x}">＋ ${x}</button>`).join('')}</div></div>`;
    window.scrollTo(0, sc);
    schedulePreview();
  }

  // ---------------------------------------------------------------- events
  function autoType(v) { if (v === 'true') return true; if (v === 'false') return false; if (v !== '' && !isNaN(Number(v)) && /^-?\d+(\.\d+)?$/.test(v)) return Number(v); return v; }
  document.addEventListener('input', e => {
    const x = e.target; if (!M || !x.closest('#tab-b')) return;
    const lm = /\.(en|es)$/.exec(x.dataset.p || ''); if (lm && $('#plang').value !== lm[1]) $('#plang').value = lm[1];
    if (x.dataset.p) { let v = x.value; if (x.dataset.chk === 't') v = x.checked ? undefined : false; else if (x.dataset.chk) v = x.checked || undefined; else if (x.dataset.num) v = v === '' ? undefined : Number(v); else if (x.dataset.auto) v = v === '' ? undefined : autoType(v); setp(M, x.dataset.p, v); mark(); }
    else if (x.dataset.cond) { condChange(x); }
    else if (x.dataset.df) { const p = x.dataset.df + '.default_from', cur = { ...(getp(M, p) || {}) }; cur[x.dataset.k] = x.value; if (!cur.connection) M_get_parent_del(p); else setp(M, p, clean(cur)); if (x.dataset.k === 'connection') { render(); return; } mark(); }
  });
  const clean = o => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== '' && v != null));
  function M_get_parent_del(p) { const ks = p.split('.'), last = ks.pop(); delete ks.reduce((a, k) => a[k], M)[last]; return 0; }
  document.addEventListener('change', e => {
    const x = e.target; if (!M || !x.closest('#tab-b')) return;
    if (x.dataset.p && (x.tagName === 'SELECT' || x.dataset.chk)) { const ty = x.dataset.p.endsWith('.type'); if (x.dataset.p === 'finish' && x.value === 'stay') setp(M, 'finish', undefined); if (x.dataset.p === 'theme' && !x.value) { setp(M, 'theme', undefined); mark(); } if (ty || x.dataset.p === 'finish' || x.dataset.p.endsWith('.default_template')) render(); }
    if (x.dataset.cond && x.dataset.k !== 'val') { condChange(x); render(); }
    if (x.dataset.hamode) { const p = x.dataset.hamode, a = getp(M, p); delete a.script; delete a.service; delete a.event; a[x.value] = ''; render(); }
    if (x.dataset.kv) { const o = {}; x.value.split('\n').forEach(l => { const i = l.indexOf(':'); if (i > 0) o[l.slice(0, i).trim()] = l.slice(i + 1).trim(); }); setp(M, x.dataset.kv, Object.keys(o).length ? o : undefined); mark(); }
    if (x.dataset.lines) { const arr = x.value.split('\n').map(s => s.trim()).filter(Boolean); setp(M, x.dataset.lines, arr); mark(); }
    if (x.dataset.bodyjson) { const v = x.value.trim(); if (!v) setp(M, x.dataset.bodyjson, undefined); else { try { setp(M, x.dataset.bodyjson, JSON.parse(v)); } catch { setp(M, x.dataset.bodyjson, v); } } mark(); }
    if (x.dataset.json) { try { setp(M, x.dataset.json, JSON.parse(x.value)); showErrors(null); mark(); render(); } catch (er) { showErrors([{ path: x.dataset.json, message: 'invalid JSON' }]); } }
  });
  function condChange(x) {
    const p = x.dataset.cond, cur = getp(M, p) || {}; let field = cur.field, op = OPS.find(o => o in cur) || 'equals', val = cur[op];
    if (x.dataset.k === 'field') field = x.value; if (x.dataset.k === 'op') { op = x.value; val = op === 'truthy' ? true : op.includes('in') ? [] : ''; }
    if (x.dataset.k === 'val') { val = x.value; if (op === 'truthy') val = x.value === 'true'; else if (op.includes('in')) val = x.value.split(',').map(s => autoType(s.trim())).filter(s => s !== ''); else if (['gt', 'lt'].includes(op)) val = x.value === '' ? '' : Number(x.value); else val = autoType(x.value); }
    setp(M, p, { field, [op]: val }); mark();
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-act]'); if (!b || !M) return;
    const a = b.dataset.act, p = b.dataset.p, i = Number(b.dataset.i);
    if (a === 'pv-step') { forceSel = String(i); $('#preview').classList.add('open'); schedulePreview(0); return; }
    if (a === 'rm') getp(M, p).splice(i, 1);
    else if (a === 'mv') { const arr = getp(M, p), j = i + Number(b.dataset.d); if (j < 0 || j >= arr.length) return; [arr[i], arr[j]] = [arr[j], arr[i]]; }
    else if (a === 'step-add') { const n = (M.steps || []).length + 1; (M.steps = M.steps || []).push({ id: 'step' + n, fields: [] }); forceSel = String(n - 1); }
    else if (a === 'field-add') { const m = /^steps\.(\d+)$/.exec(p); if (m) forceSel = m[1]; const arr = getp(M, p + '.fields') || (setp(M, p + '.fields', []), getp(M, p + '.fields')); let n = allFieldIds().length + 1, id; do { id = 'field' + n++; } while (allFieldIds().includes(id)); arr.push({ id, type: 'text', label: t('fieldWord') }); }
    else if (a === 'opt-add') { const arr = getp(M, p) || (setp(M, p, []), getp(M, p)); arr.push({ value: 'v' + (arr.length + 1), label: t('optWord') + ' ' + (arr.length + 1) }); }
    else if (a === 'opt-sort') {   // by the value sent: as numbers when every value is a number, else as text (2 before 10)
      const arr = getp(M, p) || [], d = Number(b.dataset.d), num = arr.every(o => o.value !== '' && o.value != null && !isNaN(Number(o.value)));
      const cmp = (x, y) => num ? Number(x.value) - Number(y.value) : String(x.value ?? '').localeCompare(String(y.value ?? ''), undefined, { numeric: true, sensitivity: 'base' });
      arr.sort((x, y) => d * cmp(x, y));
    }
    else if (a === 'act-add') { const ty = b.dataset.t; (M.on_submit = M.on_submit || []).push(ty === 'webhook' ? { type: ty, url: 'https://example.com/hook' } : ty === 'homeassistant' ? { type: ty, connection: connsOf('homeassistant')[0] || '', script: 'my_script' } : ty === 'mqtt' ? { type: ty, connection: connsOf('mqtt')[0] || '', topic: 'wizard/' + ID } : { type: ty, argv: ['echo', 'hello'] }); }
    else if (a === 'i18n-on') { const v = getp(M, p); setp(M, p, { en: v || '', es: v || '' }); }
    else if (a === 'i18n-off') { const v = getp(M, p); setp(M, p, v.en || v.es || ''); }
    else if (a === 'cond-add') { setp(M, p, { field: allFieldIds()[0] || '', equals: '' }); }
    else if (a === 'cond-del') { M_get_parent_del(p); }
    mark(); render();
  });
  // drag & drop (mouse); arrows cover touch
  let dragSrc = null;
  document.addEventListener('mousedown', e => { const h = e.target.closest('[data-handle]'); if (h) { const el = h.closest('[data-drag]'); el.draggable = true; } });
  document.addEventListener('dragstart', e => { const el = e.target.closest?.('[data-drag]'); if (!el) return; dragSrc = el; e.stopPropagation(); e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', ''); });
  document.addEventListener('dragover', e => { const el = e.target.closest?.('[data-drag]'); if (dragSrc && el && el !== dragSrc && el.dataset.drag === dragSrc.dataset.drag) { e.preventDefault(); $$('.dragover').forEach(x => x.classList.remove('dragover')); el.classList.add('dragover'); } });
  document.addEventListener('drop', e => { const el = e.target.closest?.('[data-drag]'); if (!dragSrc || !el || el === dragSrc || el.dataset.drag !== dragSrc.dataset.drag) return; e.preventDefault(); const arr = getp(M, el.dataset.drag), from = Number(dragSrc.dataset.i), to = Number(el.dataset.i); arr.splice(to, 0, arr.splice(from, 1)[0]); dragSrc = null; mark(); render(); });
  document.addEventListener('dragend', () => { if (dragSrc) dragSrc.draggable = false; dragSrc = null; $$('.dragover').forEach(x => x.classList.remove('dragover')); });

  // ---------------------------------------------------------------- preview
  // The preview shows ONE screen at a time (the step being edited, the summary, or the whole flow) so there is
  // no need to click through earlier steps. It follows whatever part of the builder has the focus.
  let pt = null, pseq = 0, forceSel = null, pvTypes = {}, pvMode = '';
  function mark(fromYaml) { dirty = true; ysrc = fromYaml ? 'yaml' : 'model'; schedulePreview(); }
  function schedulePreview(ms = 350) { clearTimeout(pt); pt = setTimeout(renderPreview, ms); }
  function fillPSel() {
    const s = $('#pstep'), lg = $('#plang').value;
    const nm = x => (x && typeof x === 'object') ? (x[lg] || x.en || x.es || '') : (x || '');
    const html = (M.steps || []).map((st, i) => `<option value="${i}">${i + 1}. ${esc(nm(st.title) || st.id || '')}</option>`).join('')
      + `<option value="__summary">${esc(t('pvSummary'))}</option><option value="__full">${esc(t('pvFull'))}</option>`;
    const cur = forceSel ?? s.value; forceSel = null;
    if (s.dataset.sig !== html) { s.innerHTML = html; s.dataset.sig = html; }
    const ok = [...s.options].map(o => o.value);
    s.value = ok.includes(cur) ? cur : ok[0];
  }
  function followTo(v) { const s = $('#pstep'); if (!M || s.value === '__full' || s.value === v) return; forceSel = v; schedulePreview(0); }
  document.addEventListener('focusin', e => {
    const x = e.target; if (!M || !x.closest || !x.closest('#tab-b')) return;
    const st = x.closest('[data-drag="steps"]');
    if (st) followTo(st.dataset.i); else if (/^(summary|submit_label|done_message)(\.|$)/.test(x.dataset?.p || '')) followTo('__summary');
  });
  async function renderPreview() {
    if (!M) return; const plang = $('#plang').value, box = $('#pv'), seq = ++pseq;
    fillPSel();
    const sel = $('#pstep').value, full = sel === '__full', summ = sel === '__summary', mode = full ? 'full' : summ ? 'summary' : 'step';
    $('#pallw').style.display = mode === 'step' ? '' : 'none';
    try {
      const view = await post('admin/preview-model?lang=' + plang, { model: M, id: ID });
      if (seq !== pseq) return;                       // a newer edit already asked for a newer preview
      showErrors(null); box.classList.remove('stale');
      // keep only what the person typed in the preview; defaults always come fresh from the model
      const types = {}; view.steps.forEach(st => st.fields.forEach(f => types[f.id] = f.type));
      const keep = {}, old = pv ? pv.getAnswers(true) : {};
      for (const k in old) if (types[k] && types[k] === pvTypes[k]) keep[k] = old[k];
      pvTypes = types;
      const startStep = mode === 'summary' ? 'summary' : (mode === 'full' && pv && pvMode === 'full') ? pv.getStep() : 0;
      const only = mode === 'step' ? (M.steps[Number(sel)] || {}).id : undefined, top = $('#preview').scrollTop;
      box.dataset.theme = $('#ptheme').value || view.theme || 'auto';
      pv = Wizard4All.mount(box, view, { lang: plang, dryRun: true, answers: keep, startStep, only, showAll: mode === 'step' && $('#pall').checked,
        preview: async a => (await post('admin/preview-model?lang=' + plang, { model: M, id: ID, answers: a })).summary,
        submit: async a => post('admin/dry-run?lang=' + plang, { model: M, id: ID, answers: a }) });
      pvMode = mode; $('#preview').scrollTop = top;
      $('#pnote').textContent = t('dryNote');
    } catch (e) { if (seq !== pseq) return; if (e.errors) { showErrors(e.errors); box.classList.add('stale'); } else console.error(e); }
  }
  $('#pstep').onchange = () => schedulePreview(0);
  $('#pall').onchange = () => schedulePreview(0);
  $('#pfab').onclick = () => $('#preview').classList.toggle('open');
  $('#pclose').onclick = () => $('#preview').classList.remove('open');
  function uiTexts() { $$('[data-t]').forEach(x => x.textContent = t(x.dataset.t)); $$('[data-tt]').forEach(x => { x.title = t(x.dataset.tt); x.setAttribute('aria-label', t(x.dataset.tt)); }); $('#ptitle').textContent = t('preview'); $('#pallt').textContent = t('ignoreCond'); const pth = $('#ptheme').value; $('#ptheme').innerHTML = `<option value="">${esc(t('thWizard'))}</option>` + THEMES.map(o => `<option value="${o}">${esc(thLabel(o))}</option>`).join(''); $('#ptheme').value = pth; $('#savet').textContent = t('save'); $('#pfabt').textContent = t('previewBtn'); $('#del').title = t('delWiz'); $('#del').setAttribute('aria-label', t('delWiz')); if (M) { $('#pstep').dataset.sig = ''; } }

  // ---------------------------------------------------------------- load / save
  async function loadList(select) {
    const l = await fetch('api/wizards').then(r => r.json());
    $('#sel').innerHTML = l.map(w => `<option value="${esc(w.id)}">${esc(w.emoji || '')} ${esc(w.id)}</option>`).join('') || '<option value="">—</option>';
    if (select) $('#sel').value = select;
  }
  async function open(id) {
    if (dirty && !confirm(t('discard'))) { $('#sel').value = ID; return; }
    pv = null; ID = id;
    if (!id) { M = null; render(); return; }
    try { const r = await api('admin/wizards/' + id); M = r.model; $('#ytext').value = r.yaml; ysrc = 'file'; $('#ymsg').textContent = t('yHint'); }
    catch (e) { M = null; showErrors(e.errors); return; }
    dirty = false; showErrors(null); history.replaceState(null, '', '?id=' + encodeURIComponent(id)); $('#home').href = './?w=' + encodeURIComponent(id); render();
  }
  async function save() {
    if (ysrc === 'yaml' && !(await yamlToModel())) return;   // the YAML has an error: nothing is saved
    const body = ysrc === 'yaml' ? { yaml: $('#ytext').value } : { model: M };
    try { const r = await api('admin/wizards/' + ID, { method: 'PUT', body: JSON.stringify(body) }); M = r.model; $('#ytext').value = r.yaml; ysrc = 'file'; dirty = false; showErrors(null); toast('✓ ' + t('saved')); render(); }
    catch (e) { showErrors(e.errors); }
  }
  $('#save').onclick = save;
  document.addEventListener('keydown', e => { if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); save(); } });
  $('#sel').onchange = () => open($('#sel').value);
  $('#new').onclick = async () => {
    const id = (prompt(t('newId')) || '').trim(); if (!id) return;
    const model = { title: id, emoji: '🧙', steps: [{ id: 'step1', title: t('stepWord') + ' 1', fields: [{ id: 'name', type: 'text', label: t('nameWord'), required: true }] }], on_submit: [] };
    try { await api('admin/wizards/' + id, { method: 'PUT', body: JSON.stringify({ model }) }); dirty = false; await loadList(id); open(id); } catch (e) { showErrors(e.errors); }
  };
  $('#del').onclick = async () => { if (!ID || !confirm(t('delQ') + ' ' + ID + '?')) return; await api('admin/wizards/' + ID, { method: 'DELETE' }); dirty = false; await loadList(); open($('#sel').value); };
  $$('.tabs button').forEach(b => b.onclick = async () => {
    $$('.tabs button').forEach(x => x.classList.toggle('on', x === b));
    for (const k of ['b', 'y', 'h']) $('#tab-' + k).style.display = k === b.dataset.tab ? '' : 'none';
    if (b.dataset.tab === 'y' && M && ysrc === 'model') { try { $('#ytext').value = (await post('admin/validate', { model: M })).yaml; ysrc = dirty ? 'model' : 'file'; } catch (e) { showErrors(e.errors); } }
    if (b.dataset.tab === 'y') $('#ymsg').textContent = t('yHint');
    if (b.dataset.tab === 'h') $('#tab-h').innerHTML = `<iframe src="history${ID ? '?wizard=' + encodeURIComponent(ID) : ''}" style="width:100%;height:calc(100vh - 90px);border:0;border-radius:16px;background:var(--bg)"></iframe>`;
  });
  // YAML tab: what you type goes to the builder and the preview by itself; the Save button saves it as typed
  async function yamlToModel() {
    try { const r = await post('admin/validate', { yaml: $('#ytext').value }); M = r.model; showErrors(null); $('#ymsg').textContent = '✓ ' + t('yOk'); render(); return true; }
    catch (e) { showErrors(e.errors); $('#ymsg').textContent = '⚠ ' + t('yErr'); return false; }
  }
  let yt;
  $('#ytext').addEventListener('input', () => { if (!M) return; mark(true); clearTimeout(yt); yt = setTimeout(yamlToModel, 600); });
  $('#uilang').value = lang; $('#uilang').onchange = () => { lang = $('#uilang').value; localStorage.setItem('wz_uilang', lang); $('#plang').value = lang; uiTexts(); render(); };
  uiTexts();
  const brand = () => $('#brand').href = './?lang=' + lang; brand(); $('#uilang').addEventListener('change', brand);
  api('admin/settings').then(s => {
    SRV = s;
    if (!localStorage.getItem('wz_uilang') && UI[s.language] && s.language !== lang) { lang = s.language; $('#uilang').value = lang; $('#plang').value = lang; uiTexts(); brand(); }
    if (M) render();
  }).catch(() => {});
  // ⚙ server settings (config.yaml) and About
  const REPO = 'https://github.com/gtrancillo/wizard4all';
  function settingsHtml(msg = {}) {
    const note = k => msg[k] ? `<span class="${msg[k].ok ? 'ok' : 'warn'}"> ${esc(msg[k].text)}</span>` : '';
    const langs = ['en', 'es'], docs = lang === 'es' ? REPO + '/blob/main/README.es.md' : REPO + '#readme';
    return `<h4><span>${esc(t('setTitle'))}</span><button class="s" id="setclose" title="${esc(t('close'))}" aria-label="${esc(t('close'))}">✕</button></h4>
      <div class="hint2">${esc(t('setHint'))}</div>
      <div class="row"><label>${t('srvTheme')}</label><select data-set="theme">${THEMES.map(o => `<option value="${o}" ${o === (SRV.theme || 'auto') ? 'selected' : ''}>${esc(thLabel(o))}</option>`).join('')}</select></div>
      <div class="hint2">${esc(t('srvThemeHint'))}${note('theme')}</div>
      <div class="row"><label>${t('srvLang')}</label><select data-set="language"><option value="">${esc(t('srvLangBrowser'))}</option>${langs.map(o => `<option value="${o}" ${o === SRV.language ? 'selected' : ''}>${o === 'es' ? 'Español' : 'English'}</option>`).join('')}</select></div>
      <div class="hint2">${esc(t('srvLangHint'))}${note('language')}</div>
      <div class="row"><label>${t('srvTz')}</label><input type="text" data-set="timezone" placeholder="${esc(SRV.timezone_env || 'Europe/Madrid')}" value="${esc(SRV.timezone || '')}"></div>
      <div class="hint2">${esc(t('srvTzHint'))}${SRV.timezone_env ? ' (' + esc(SRV.timezone_env) + ')' : ''}.${note('timezone')}</div>
      <h5>${esc(t('about'))}</h5>
      <div><b>🧙 Wizard4All</b> · ${esc(t('version'))} ${esc(SRV.version || '')}</div>
      <p class="hint2" style="font-size:13px">${esc(t('aboutText'))}</p>
      <div class="links"><a href="${REPO}" target="_blank" rel="noopener">${esc(t('repo'))}</a><a href="${docs}" target="_blank" rel="noopener">${esc(t('docs'))}</a><a href="${REPO}/issues" target="_blank" rel="noopener">${esc(t('issue'))}</a><a href="${REPO}/blob/main/LICENSE" target="_blank" rel="noopener">${esc(t('licence'))} MIT</a></div>`;
  }
  const showSettings = msg => { $('#setbody').innerHTML = settingsHtml(msg); $('#setclose').onclick = () => $('#settings').close(); };
  $('#gear').onclick = () => { showSettings(); $('#settings').showModal(); };
  $('#settings').addEventListener('click', e => { if (e.target.id === 'settings') $('#settings').close(); });   // click outside
  $('#settings').addEventListener('change', async e => {
    const k = e.target.dataset.set; if (!k) return;
    try { SRV = await api('admin/settings', { method: 'PUT', body: JSON.stringify({ [k]: e.target.value }) }); showSettings({ [k]: { ok: true, text: '✓ ' + t('srvSaved') } }); if (M) { render(); renderPreview(); } }
    catch (er) { const typed = e.target.value; showSettings({ [k]: { ok: false, text: (er.errors || []).map(x => x.message).join('; ') || er.message } }); $(`[data-set=${k}]`).value = typed; }
  });
  $('#plang').value = lang; $('#plang').onchange = () => { pv = null; renderPreview(); };
  $('#ptheme').onchange = () => renderPreview();
  window.addEventListener('beforeunload', e => { if (dirty) { e.preventDefault(); e.returnValue = ''; } });
  (async () => {
    try { INFO = await fetch('api/info').then(r => r.json()); SCHEMA = await api('admin/schema'); } catch (e) { showErrors(e.errors); return; }
    await loadList(); const id = new URLSearchParams(location.search).get('id') || $('#sel').value; if (id) { $('#sel').value = id; open(id); }
  })();
})();
