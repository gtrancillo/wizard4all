/* Wizard4All no-code editor: edits a JSON model of the wizard, saves it as YAML via the API. */
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = Wizard4All.esc;
  const UI = {
    en: { general: 'General', steps: 'Steps', dest: 'Destinations (on submit)', addStep: '＋ Step', addField: '＋ Field', addAct: '＋ Destination', title: 'Title', emoji: 'Emoji', accent: 'Color', desc: 'Description', submit: 'Submit button', done: 'Done message', summary: 'Summary (template)', showIf: 'Show only if…', noCond: 'Always shown', addCond: '＋ condition', saved: 'Saved', type: 'Type', label: 'Label', hint: 'Hint', required: 'Required', def: 'Default value', defTpl: 'Default (template)', min: 'Min', max: 'Max', step: 'Step', unit: 'Unit', options: 'Options', addOpt: '＋ option', fieldId: 'Field id', stepId: 'Step id', remove: 'Remove', conn: 'Connection', preview: 'Live preview' },
    es: { general: 'General', steps: 'Pasos', dest: 'Destinos (al enviar)', addStep: '＋ Paso', addField: '＋ Campo', addAct: '＋ Destino', title: 'Título', emoji: 'Emoji', accent: 'Color', desc: 'Descripción', submit: 'Botón de envío', done: 'Mensaje final', summary: 'Resumen (plantilla)', showIf: 'Mostrar solo si…', noCond: 'Siempre visible', addCond: '＋ condición', saved: 'Guardado', type: 'Tipo', label: 'Etiqueta', hint: 'Ayuda', required: 'Obligatorio', def: 'Valor por defecto', defTpl: 'Defecto (plantilla)', min: 'Mín', max: 'Máx', step: 'Paso', unit: 'Unidad', options: 'Opciones', addOpt: '＋ opción', fieldId: 'Id del campo', stepId: 'Id del paso', remove: 'Quitar', conn: 'Conexión', preview: 'Vista previa en vivo' },
  };
  let lang = localStorage.getItem('wz_uilang') || (navigator.language || 'en').slice(0, 2); if (!UI[lang]) lang = 'en';
  const t = k => UI[lang][k] || k;
  const TYPES = ['text', 'textarea', 'number', 'slider', 'toggle', 'select', 'chips', 'multichips', 'date', 'time', 'info'];
  const OPS = ['equals', 'not_equals', 'in', 'not_in', 'gt', 'lt', 'truthy'];
  let M = null, ID = null, INFO = {}, SCHEMA = { connections: {} }, TOKEN = sessionStorage.getItem('wz_tok') || '', pv = null, dirty = false;

  // ---------------------------------------------------------------- api
  async function api(path, opt = {}) {
    const r = await fetch('api/' + path, { ...opt, headers: { 'Content-Type': 'application/json', 'X-Admin-Token': TOKEN, ...(opt.headers || {}) } });
    const j = await r.json().catch(() => ({}));
    if (r.status === 401) { TOKEN = prompt('Admin token') || ''; sessionStorage.setItem('wz_tok', TOKEN); return api(path, opt); }
    if (!r.ok) { const e = new Error('api'); e.errors = j.detail?.errors || [{ path: '', message: typeof j.detail === 'string' ? j.detail : r.statusText }]; throw e; }
    return j;
  }
  const post = (p, b) => api(p, { method: 'POST', body: JSON.stringify(b) });
  function showErrors(errs) { const b = $('#errs'); if (!errs || !errs.length) { b.style.display = 'none'; return; } b.style.display = 'block'; b.innerHTML = '<b>⚠️</b> ' + errs.map(e => `<div><code>${esc(e.path)}</code> ${esc(e.message)}</div>`).join(''); }
  function toast(m) { const x = $('#toast'); x.textContent = m; x.style.display = 'block'; setTimeout(() => x.style.display = 'none', 1600); }

  // ---------------------------------------------------------------- path helpers
  const getp = (o, p) => p.split('.').reduce((a, k) => (a == null ? a : a[k]), o);
  function setp(o, p, v) { const ks = p.split('.'); const last = ks.pop(); const par = ks.reduce((a, k) => a[k], o); if (v === '' || v === undefined || v === null) { if (Array.isArray(par)) par[last] = v; else delete par[last]; } else par[last] = v; }

  // ---------------------------------------------------------------- field widgets
  function txt(p, ph = '') { const v = getp(M, p); return `<input type="text" data-p="${p}" value="${esc(v ?? '')}" placeholder="${esc(ph)}">`; }
  function area(p, rows = 3, ph = '') { return `<textarea data-p="${p}" rows="${rows}" placeholder="${esc(ph)}">${esc(getp(M, p) ?? '')}</textarea>`; }
  function num(p) { const v = getp(M, p); return `<input type="number" step="any" data-p="${p}" data-num="1" value="${esc(v ?? '')}">`; }
  function chk(p, label, defTrue) { const v = getp(M, p); const on = defTrue ? v !== false : !!v; return `<label style="display:flex;gap:6px;align-items:center;flex:none"><input type="checkbox" data-p="${p}" data-chk="${defTrue ? 't' : '1'}" ${on ? 'checked' : ''}> ${esc(label)}</label>`; }
  function sel(p, opts, blank) { const v = getp(M, p); return `<select data-p="${p}">${blank !== undefined ? `<option value="">${esc(blank)}</option>` : ''}${opts.map(o => `<option ${o === v ? 'selected' : ''}>${esc(o)}</option>`).join('')}</select>`; }
  // text that can be plain or {en, es}
  function i18n(p, { area: isArea = false, ph = '' } = {}) {
    const v = getp(M, p), multi = v && typeof v === 'object';
    const one = (val, attr) => isArea ? `<textarea rows="2" ${attr}>${esc(val ?? '')}</textarea>` : `<input type="text" ${attr} value="${esc(val ?? '')}" placeholder="${esc(ph)}">`;
    if (!multi) return `<div class="i18n">${one(v, `data-p="${p}"`)}<button class="s" data-act="i18n-on" data-p="${p}" title="translations">🌐</button></div>`;
    return `<div class="i18n"><div class="langs">${['en', 'es'].map(l => `<div><span>${l}</span>${one(v[l], `data-p="${p}.${l}"`)}</div>`).join('')}</div><button class="s" data-act="i18n-off" data-p="${p}" title="single language">✕</button></div>`;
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
        <select data-cond="${p}" data-k="op">${OPS.map(o => `<option ${o === op ? 'selected' : ''}>${o}</option>`).join('')}</select>
        ${op === 'truthy' ? `<select data-cond="${p}" data-k="val"><option value="true" ${c.truthy ? 'selected' : ''}>true</option><option value="false" ${!c.truthy ? 'selected' : ''}>false</option></select>` : `<input type="text" data-cond="${p}" data-k="val" value="${esc(val ?? '')}" placeholder="${op.includes('in') ? 'a, b, c' : 'value'}">`}
        </div><button class="s d" data-act="cond-del" data-p="${p}">✕</button></div>`;
    }
    return `<div class="row"><label>${esc(label)}</label><textarea data-json="${p}" rows="3">${esc(JSON.stringify(c, null, 1))}</textarea><button class="s d" data-act="cond-del" data-p="${p}">✕</button></div><div class="hint2">all / any / not (JSON)</div>`;
  }
  function allFieldIds() { return (M.steps || []).flatMap(s => (s.fields || []).filter(f => f.type !== 'info').map(f => f.id)); }
  const connsOf = type => Object.entries(SCHEMA.connections).filter(([, ty]) => ty === type).map(([n]) => n);

  // ---------------------------------------------------------------- builder render
  function fieldHtml(sp, fi) {
    const p = `${sp}.fields.${fi}`, f = getp(M, p), ty = f.type || 'text';
    let h = `<div class="field" draggable="false" data-drag="${sp}.fields" data-i="${fi}">
      <div class="head"><span class="handle" data-handle="1">⠿</span><b>${esc(f.id)} <small style="color:var(--mut);font-weight:400">· ${esc(ty)}</small></b>
      <button class="s" data-act="mv" data-p="${sp}.fields" data-i="${fi}" data-d="-1">↑</button><button class="s" data-act="mv" data-p="${sp}.fields" data-i="${fi}" data-d="1">↓</button><button class="s d" data-act="rm" data-p="${sp}.fields" data-i="${fi}">✕</button></div>
      <div class="row"><label>${t('fieldId')}</label>${txt(p + '.id')}<label>${t('type')}</label>${sel(p + '.type', TYPES)}</div>
      <div class="row"><label>${t('label')}</label>${i18n(p + '.label')}</div>`;
    if (ty === 'toggle' || ty === 'info') h += `<div class="row"><label>Text</label>${i18n(p + '.text', { area: ty === 'info' })}</div>`;
    if (ty !== 'info') h += `<div class="row"><label>${t('hint')}</label>${i18n(p + '.hint')}</div><div class="row">${chk(p + '.required', t('required'))}</div>`;
    if (['number', 'slider'].includes(ty)) h += `<div class="row"><label>${t('min')}</label>${num(p + '.min')}<label>${t('max')}</label>${num(p + '.max')}<label>${t('step')}</label>${num(p + '.step')}<label>${t('unit')}</label>${i18n(p + '.unit')}</div>`;
    if (['text', 'textarea'].includes(ty)) h += `<div class="row"><label>Regex</label>${txt(p + '.pattern', 'e.g. [0-9]{4}')}</div>`;
    if (['select', 'chips', 'multichips'].includes(ty)) {
      h += `<div class="row"><label>${t('options')}</label><div style="flex:1">` + (f.options || []).map((o, oi) => `<div class="row" style="margin:3px 0"><input type="text" data-p="${p}.options.${oi}.value" data-auto="1" value="${esc(o.value ?? '')}" placeholder="value" style="max-width:110px"><div style="flex:1">${i18n(p + '.options.' + oi + '.label')}</div><button class="s d" data-act="rm" data-p="${p}.options" data-i="${oi}">✕</button></div>`).join('') + `<button class="s" data-act="opt-add" data-p="${p}.options">${t('addOpt')}</button></div></div>`;
    }
    if (ty !== 'info') {
      const dv = f.default;
      h += `<div class="row"><label>${t('def')}</label>${ty === 'toggle' ? chk(p + '.default', 'on') : `<input type="text" data-p="${p}.default" data-auto="1" value="${esc(dv ?? '')}">`}<label>${t('defTpl')}</label>${txt(p + '.default_template', "{{ state('ha','sensor.x') }}")}</div>`;
      const conns = Object.keys(SCHEMA.connections).filter(n => ['homeassistant', 'http'].includes(SCHEMA.connections[n]));
      if (conns.length) {
        const df = f.default_from;
        h += `<div class="row"><label>default_from</label><select data-df="${p}" data-k="connection"><option value="">—</option>${conns.map(c => `<option ${df?.connection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>` +
          (df ? (SCHEMA.connections[df.connection] === 'homeassistant' ? `<input type="text" data-df="${p}" data-k="entity" value="${esc(df.entity ?? '')}" placeholder="entity_id"><input type="text" data-df="${p}" data-k="attribute" value="${esc(df.attribute ?? '')}" placeholder="attribute">` : `<input type="text" data-df="${p}" data-k="path" value="${esc(df.path ?? '')}" placeholder="/path"><input type="text" data-df="${p}" data-k="pick" value="${esc(df.pick ?? '')}" placeholder="json.key">`) : '') + `</div>`;
      }
    }
    h += condEditor(p + '.show_if', t('showIf'));
    return h + `</div>`;
  }
  function stepHtml(si) {
    const p = `steps.${si}`, s = M.steps[si];
    return `<div class="step" data-drag="steps" data-i="${si}">
      <div class="head"><span class="handle" data-handle="1">⠿</span><b>${si + 1}. ${esc(typeof s.title === 'object' ? (s.title.en || s.title.es || '') : s.title || '')}</b>
      <button class="s" data-act="mv" data-p="steps" data-i="${si}" data-d="-1">↑</button><button class="s" data-act="mv" data-p="steps" data-i="${si}" data-d="1">↓</button><button class="s d" data-act="rm" data-p="steps" data-i="${si}">✕</button></div>
      <div class="row"><label>${t('stepId')}</label>${txt(p + '.id')}</div>
      <div class="row"><label>${t('title')}</label>${i18n(p + '.title')}</div>
      <div class="row"><label>${t('desc')}</label>${i18n(p + '.description', { area: true })}</div>
      ${condEditor(p + '.show_if', t('showIf'))}
      ${(s.fields || []).map((_, fi) => fieldHtml(p, fi)).join('')}
      <button class="s p" data-act="field-add" data-p="${p}">${t('addField')}</button></div>`;
  }
  function kv(obj) { return Object.entries(obj || {}).map(([k, v]) => `${k}: ${v}`).join('\n'); }
  function actHtml(ai) {
    const p = `on_submit.${ai}`, a = M.on_submit[ai], ty = a.type;
    let h = `<div class="step" data-drag="on_submit" data-i="${ai}"><div class="head"><span class="handle" data-handle="1">⠿</span><b>${esc(a.name || ty)} <small style="color:var(--mut);font-weight:400">· ${ty}</small></b>
      <button class="s" data-act="mv" data-p="on_submit" data-i="${ai}" data-d="-1">↑</button><button class="s" data-act="mv" data-p="on_submit" data-i="${ai}" data-d="1">↓</button><button class="s d" data-act="rm" data-p="on_submit" data-i="${ai}">✕</button></div>
      <div class="row"><label>Name</label>${txt(p + '.name')}</div>`;
    if (ty === 'webhook') {
      h += `<div class="row"><label>${t('conn')}</label><select data-p="${p}.connection"><option value="">—</option>${connsOf('http').map(c => `<option ${a.connection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>${sel(p + '.method', ['POST', 'PUT', 'PATCH', 'GET', 'DELETE'])}</div>
        <div class="row"><label>URL</label>${txt(p + '.url', 'https://… or /path')}</div>
        <div class="row"><label>Headers</label><textarea data-kv="${p}.headers" rows="2" placeholder="Authorization: Bearer …">${esc(kv(a.headers))}</textarea></div>
        <div class="row"><label>Body</label><textarea data-bodyjson="${p}.body" rows="4" placeholder="(empty = all answers as JSON)  {&quot;days&quot;: &quot;{{ days }}&quot;}">${a.body == null ? '' : esc(typeof a.body === 'string' ? a.body : JSON.stringify(a.body, null, 1))}</textarea></div>
        <div class="row"><label>Format</label>${sel(p + '.body_format', ['json', 'form', 'raw'])}<label>Retries</label>${num(p + '.retries')}</div>`;
    } else if (ty === 'homeassistant') {
      const mode = a.script != null ? 'script' : a.service != null ? 'service' : 'event';
      h += `<div class="row"><label>${t('conn')}</label><select data-p="${p}.connection"><option value="">—</option>${connsOf('homeassistant').map(c => `<option ${a.connection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>
        <select data-hamode="${p}">${['script', 'service', 'event'].map(m => `<option ${m === mode ? 'selected' : ''}>${m}</option>`).join('')}</select></div>
        <div class="row"><label>${mode}</label>${txt(p + '.' + mode, mode === 'script' ? 'script_name' : mode === 'service' ? 'domain.service' : 'event_name')}</div>
        <div class="row"><label>Data</label><textarea data-bodyjson="${p}.data" rows="3" placeholder='${mode === 'script' ? '(empty = all answers as variables)' : '{"entity_id": "light.x"}'}'>${a.data && Object.keys(a.data).length ? esc(JSON.stringify(a.data, null, 1)) : ''}</textarea></div>`;
    } else if (ty === 'mqtt') {
      h += `<div class="row"><label>${t('conn')}</label><select data-p="${p}.connection"><option value="">—</option>${connsOf('mqtt').map(c => `<option ${a.connection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select></div>
        <div class="row"><label>Topic</label>${txt(p + '.topic', 'home/wizard/{{ wizard.id }}')}</div>
        <div class="row"><label>Payload</label><textarea data-bodyjson="${p}.payload" rows="3" placeholder="(empty = all answers as JSON)">${a.payload == null ? '' : esc(typeof a.payload === 'string' ? a.payload : JSON.stringify(a.payload, null, 1))}</textarea></div>
        <div class="row">${chk(p + '.retain', 'retain')}<label>QoS</label>${num(p + '.qos')}</div>`;
    } else if (ty === 'command') {
      h += `${SCHEMA.commands_allowed ? '' : '<div class="warn">⚠ command actions are disabled on this server (WIZARD4ALL_ALLOW_COMMANDS=1)</div>'}
        <div class="row"><label>argv</label><textarea data-lines="${p}.argv" rows="3" placeholder="one argument per line">${esc((a.argv || []).join('\n'))}</textarea></div>
        <div class="row"><label>stdin</label>${sel(p + '.stdin', ['json', 'none'])}</div>`;
    }
    h += condEditor(p + '.when', 'when');
    h += `<div class="row">${chk(p + '.continue_on_error', 'continue on error')}</div></div>`;
    return h;
  }
  function render() {
    if (!M) { $('#tab-b').innerHTML = ''; return; }
    const sc = window.scrollY;
    $('#tab-b').innerHTML = `
      <div class="panel"><h4>${t('general')}</h4>
        <div class="row"><label>ID</label><b style="flex:1">${esc(ID)}</b></div>
        <div class="row"><label>${t('title')}</label>${i18n('title')}</div>
        <div class="row"><label>${t('emoji')}</label>${txt('emoji')}<label>${t('accent')}</label><input type="color" data-p="accent" value="${esc(M.accent || '#4f9dff')}"></div>
        <div class="row"><label>${t('desc')}</label>${i18n('description')}</div>
        <div class="row"><label>${t('submit')}</label>${i18n('submit_label')}</div>
        <div class="row"><label>${t('done')}</label>${i18n('done_message')}</div>
        <div class="row"><label>${t('summary')}</label>${i18n('summary', { area: true })}</div>
        <div class="hint2">{{ field_id }} · {{ (now() + timedelta(days=days)).strftime('%d/%m') }} · {{ state('conn','entity') }}</div>
        <div class="row">${chk('history', 'history', true)}</div></div>
      <div class="panel"><h4>${t('steps')}</h4>${(M.steps || []).map((_, i) => stepHtml(i)).join('')}<button class="s p" data-act="step-add">${t('addStep')}</button></div>
      <div class="panel"><h4>${t('dest')}</h4>${(M.on_submit || []).map((_, i) => actHtml(i)).join('')}
        <div class="row">${['webhook', 'homeassistant', 'mqtt', 'command'].map(x => `<button class="s p" data-act="act-add" data-t="${x}">＋ ${x}</button>`).join('')}</div></div>`;
    window.scrollTo(0, sc);
    $('#ytext').value = ''; schedulePreview();
  }

  // ---------------------------------------------------------------- events
  function autoType(v) { if (v === 'true') return true; if (v === 'false') return false; if (v !== '' && !isNaN(Number(v)) && /^-?\d+(\.\d+)?$/.test(v)) return Number(v); return v; }
  document.addEventListener('input', e => {
    const x = e.target; if (!M || !x.closest('#tab-b')) return;
    if (x.dataset.p) { let v = x.value; if (x.dataset.chk === 't') v = x.checked ? undefined : false; else if (x.dataset.chk) v = x.checked || undefined; else if (x.dataset.num) v = v === '' ? undefined : Number(v); else if (x.dataset.auto) v = v === '' ? undefined : autoType(v); setp(M, x.dataset.p, v); mark(); }
    else if (x.dataset.cond) { condChange(x); }
    else if (x.dataset.df) { const p = x.dataset.df + '.default_from', cur = { ...(getp(M, p) || {}) }; cur[x.dataset.k] = x.value; if (!cur.connection) M_get_parent_del(p); else setp(M, p, clean(cur)); if (x.dataset.k === 'connection') { render(); return; } mark(); }
  });
  const clean = o => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== '' && v != null));
  function M_get_parent_del(p) { const ks = p.split('.'), last = ks.pop(); delete ks.reduce((a, k) => a[k], M)[last]; return 0; }
  document.addEventListener('change', e => {
    const x = e.target; if (!M || !x.closest('#tab-b')) return;
    if (x.dataset.p && (x.tagName === 'SELECT' || x.dataset.chk)) { const ty = x.dataset.p.endsWith('.type'); if (ty || x.dataset.p.endsWith('.default_template')) render(); }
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
    if (a === 'rm') getp(M, p).splice(i, 1);
    else if (a === 'mv') { const arr = getp(M, p), j = i + Number(b.dataset.d); if (j < 0 || j >= arr.length) return; [arr[i], arr[j]] = [arr[j], arr[i]]; }
    else if (a === 'step-add') { const n = (M.steps || []).length + 1; (M.steps = M.steps || []).push({ id: 'step' + n, title: 'Step ' + n, fields: [] }); }
    else if (a === 'field-add') { const arr = getp(M, p + '.fields') || (setp(M, p + '.fields', []), getp(M, p + '.fields')); let n = allFieldIds().length + 1, id; do { id = 'field' + n++; } while (allFieldIds().includes(id)); arr.push({ id, type: 'text', label: 'Field' }); }
    else if (a === 'opt-add') { const arr = getp(M, p) || (setp(M, p, []), getp(M, p)); arr.push({ value: 'v' + (arr.length + 1), label: 'Option ' + (arr.length + 1) }); }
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
  let pt = null;
  function mark() { dirty = true; schedulePreview(); }
  function schedulePreview() { clearTimeout(pt); pt = setTimeout(renderPreview, 350); }
  async function renderPreview() {
    if (!M) return; const plang = $('#plang').value, box = $('#pv');
    try {
      const view = await post('admin/preview-model?lang=' + plang, { model: M, id: ID });
      showErrors(null);
      const keep = pv ? { startStep: pv.getStep(), answers: pv.getAnswers() } : {};
      pv = Wizard4All.mount(box, view, { lang: plang, dryRun: true, ...keep,
        preview: async a => (await post('admin/preview-model?lang=' + plang, { model: M, id: ID, answers: a })).summary,
        submit: async a => post('admin/dry-run?lang=' + plang, { model: M, id: ID, answers: a }) });
      $('#pnote').textContent = 'Dry-run: "Confirm" shows what would be sent, without sending.';
    } catch (e) { if (e.errors) showErrors(e.errors); }
  }

  // ---------------------------------------------------------------- load / save
  async function loadList(select) {
    const l = await fetch('api/wizards').then(r => r.json());
    $('#sel').innerHTML = l.map(w => `<option value="${esc(w.id)}">${esc(w.emoji || '')} ${esc(w.id)}</option>`).join('') || '<option value="">—</option>';
    if (select) $('#sel').value = select;
  }
  async function open(id) {
    if (dirty && !confirm('Discard unsaved changes?')) { $('#sel').value = ID; return; }
    pv = null; ID = id;
    if (!id) { M = null; render(); return; }
    try { const r = await api('admin/wizards/' + id); M = r.model; $('#ytext').value = r.yaml; }
    catch (e) { M = null; showErrors(e.errors); return; }
    dirty = false; showErrors(null); history.replaceState(null, '', '?id=' + encodeURIComponent(id)); $('#home').href = './?w=' + encodeURIComponent(id); render();
  }
  async function save() {
    try { const r = await api('admin/wizards/' + ID, { method: 'PUT', body: JSON.stringify({ model: M }) }); M = r.model; $('#ytext').value = r.yaml; dirty = false; showErrors(null); toast('✓ ' + t('saved')); render(); }
    catch (e) { showErrors(e.errors); }
  }
  $('#save').onclick = save;
  document.addEventListener('keydown', e => { if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); save(); } });
  $('#sel').onchange = () => open($('#sel').value);
  $('#new').onclick = async () => {
    const id = (prompt('ID (lowercase letters, digits, - _):') || '').trim(); if (!id) return;
    const model = { title: id, emoji: '🧙', steps: [{ id: 'step1', title: 'Step 1', fields: [{ id: 'name', type: 'text', label: 'Name', required: true }] }], on_submit: [] };
    try { await api('admin/wizards/' + id, { method: 'PUT', body: JSON.stringify({ model }) }); dirty = false; await loadList(id); open(id); } catch (e) { showErrors(e.errors); }
  };
  $('#del').onclick = async () => { if (!ID || !confirm('Delete ' + ID + '?')) return; await api('admin/wizards/' + ID, { method: 'DELETE' }); dirty = false; await loadList(); open($('#sel').value); };
  $$('.tabs button').forEach(b => b.onclick = async () => {
    $$('.tabs button').forEach(x => x.classList.toggle('on', x === b));
    for (const k of ['b', 'y', 'h']) $('#tab-' + k).style.display = k === b.dataset.tab ? '' : 'none';
    if (b.dataset.tab === 'y' && M) { try { $('#ytext').value = (await post('admin/validate', { model: M })).yaml; $('#ymsg').textContent = ''; } catch (e) { showErrors(e.errors); } }
    if (b.dataset.tab === 'h') { const h = await api('admin/history'); $('#tab-h').innerHTML = `<div class="panel"><h4>History</h4>` + (h.map(x => `<div class="field"><b>${esc(x.wizard)}</b> <small>${new Date(x.ts * 1000).toLocaleString()} ${x.ok ? '✅' : '⚠️'}</small><pre class="plan">${esc(JSON.stringify(x.answers))}</pre></div>`).join('') || '<div class="hint2">—</div>') + '</div>'; }
  });
  $('#yapply').onclick = async () => { try { const r = await post('admin/validate', { yaml: $('#ytext').value }); M = r.model; showErrors(null); mark(); render(); $('#ymsg').textContent = '✓ OK'; } catch (e) { showErrors(e.errors); } };
  $('#ysave').onclick = async () => { try { const r = await api('admin/wizards/' + ID, { method: 'PUT', body: JSON.stringify({ yaml: $('#ytext').value }) }); M = r.model; dirty = false; showErrors(null); toast('✓ ' + t('saved')); render(); } catch (e) { showErrors(e.errors); } };
  $('#uilang').value = lang; $('#uilang').onchange = () => { lang = $('#uilang').value; localStorage.setItem('wz_uilang', lang); $('#plang').value = lang; render(); };
  $('#plang').value = lang; $('#plang').onchange = () => { pv = null; renderPreview(); };
  window.addEventListener('beforeunload', e => { if (dirty) { e.preventDefault(); e.returnValue = ''; } });
  (async () => {
    try { INFO = await fetch('api/info').then(r => r.json()); SCHEMA = await api('admin/schema'); } catch (e) { showErrors(e.errors); return; }
    await loadList(); const id = new URLSearchParams(location.search).get('id') || $('#sel').value; if (id) { $('#sel').value = id; open(id); }
  })();
})();
