// Call history: filterable table of history.jsonl (submits, page loads with failed reads, connection tests).
// A row expands to show what was sent to each destination and what it answered; ?id=<entry> opens one entry alone.
(function () {
  const LANG = localStorage.getItem('wz_uilang') || ((navigator.language || 'en').startsWith('es') ? 'es' : 'en');
  const T = {
    en: { title: 'Call history', back: '← Wizards', editor: 'Editor', refresh: 'Refresh', test: 'Test connections', testing: 'Testing…',
      wizard: 'Wizard', kind: 'Type', result: 'Result', from: 'From', to: 'To', search: 'Search', perPage: 'Per page', all: 'All', clear: 'Clear',
      ok: 'OK', error: 'Error', date: 'Date', actions: 'Destinations', time: 'Time', detail: 'Detail', none: 'No calls match these filters.',
      k_submit: 'Submit', k_load: 'Page load (read failed)', k_test: 'Connection test', of: 'of', prev: '‹ Prev', next: 'Next ›',
      open: 'Open alone ↗', id: 'Id', lang: 'Language', client: 'Browser', user: 'User', answers: 'Answers', summary: 'Summary', reads: 'Failed reads',
      request: 'Sent', response: 'Answer', noResp: '(no answer: the request did not complete)', raw: 'Raw entry (JSON)', copy: 'Copy JSON', copied: 'Copied',
      skipped: 'skipped (when: false)', checks: 'Connections', notFound: 'Entry not found.', attempts: 'Attempts', loading: 'Loading…', ms: 'ms' },
    es: { title: 'Historial de llamados', back: '← Wizards', editor: 'Editor', refresh: 'Actualizar', test: 'Probar conexiones', testing: 'Probando…',
      wizard: 'Wizard', kind: 'Tipo', result: 'Resultado', from: 'Desde', to: 'Hasta', search: 'Buscar', perPage: 'Por página', all: 'Todos', clear: 'Limpiar',
      ok: 'OK', error: 'Error', date: 'Fecha', actions: 'Destinos', time: 'Duración', detail: 'Detalle', none: 'Ningún llamado coincide con los filtros.',
      k_submit: 'Envío', k_load: 'Carga (lectura fallida)', k_test: 'Prueba de conexión', of: 'de', prev: '‹ Anterior', next: 'Siguiente ›',
      open: 'Abrir aparte ↗', id: 'Id', lang: 'Idioma', client: 'Navegador', user: 'Usuario', answers: 'Respuestas', summary: 'Resumen', reads: 'Lecturas fallidas',
      request: 'Enviado', response: 'Respuesta', noResp: '(sin respuesta: el pedido no se completó)', raw: 'Registro completo (JSON)', copy: 'Copiar JSON', copied: 'Copiado',
      skipped: 'omitido (when: false)', checks: 'Conexiones', notFound: 'Registro no encontrado.', attempts: 'Intentos', loading: 'Cargando…', ms: 'ms' },
  }[LANG];
  const app = document.getElementById('app');
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const qs = new URLSearchParams(location.search);
  let TOKEN = sessionStorage.getItem('wz_tok') || '';
  const F = { wizard: qs.get('wizard') || '', kind: qs.get('kind') || '', result: qs.get('result') || '', q: qs.get('q') || '',
    from: qs.get('from') || '', to: qs.get('to') || '', order: qs.get('order') || 'desc', limit: +(qs.get('limit') || 50), offset: 0 };
  let openId = null;

  async function api(path, opt = {}) {
    const r = await fetch('api/' + path, { ...opt, headers: { 'Content-Type': 'application/json', 'X-Admin-Token': TOKEN } });
    if (r.status === 401) { const t = prompt('Admin token'); if (t === null) throw Object.assign(new Error('admin token required'), { errors: [{ path: '', message: 'admin token required' }] }); TOKEN = t; sessionStorage.setItem('wz_tok', TOKEN); return api(path, opt); }
    const text = await r.text(); let j;
    try { j = JSON.parse(text); } catch (e) { throw new Error(`HTTP ${r.status}: ${text.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 200)}`); }
    if (!r.ok) throw new Error(typeof j.detail === 'string' ? j.detail : JSON.stringify(j.detail));
    return j;
  }
  const fmtTs = ts => ts ? new Date(ts * 1000).toLocaleString(LANG, { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }) : '';
  const badge = ok => `<span class="b ${ok ? 'ok' : 'bad'}">${ok ? '✓ ' + T.ok : '✗ ' + T.error}</span>`;
  const kindLbl = k => T['k_' + k] || k;
  const json = v => esc(typeof v === 'string' ? v : JSON.stringify(v, null, 2));
  const dayTs = (d, end) => d ? new Date(d + 'T00:00:00').getTime() / 1000 + (end ? 86400 : 0) : 0;

  function syncUrl() {
    const p = new URLSearchParams();
    for (const k of ['wizard', 'kind', 'result', 'q', 'from', 'to']) if (F[k]) p.set(k, F[k]);
    if (F.order !== 'desc') p.set('order', F.order); if (F.limit !== 50) p.set('limit', F.limit);
    history.replaceState(null, '', p.toString() ? '?' + p : location.pathname);
  }

  function shell(inner) {
    app.innerHTML = `<div class="top"><h1>🧾 ${esc(T.title)}</h1><a href="./">${esc(T.back)}</a><a href="editor">${esc(T.editor)}</a>
      <button id="test">${esc(T.test)}</button><button id="refresh">↻ ${esc(T.refresh)}</button></div>${inner}`;
    app.querySelector('#refresh').onclick = () => qs.get('id') ? one(qs.get('id')) : list();
    app.querySelector('#test').onclick = async e => {
      const b = e.currentTarget; b.disabled = true; b.textContent = T.testing;
      try { const r = await api('admin/test-connections', { method: 'POST' }); openId = r.log_id; F.offset = 0; await list(); }
      catch (err) { alert(err.message); } finally { b.disabled = false; b.textContent = T.test; }
    };
  }

  async function list() {
    let data;
    const p = new URLSearchParams({ order: F.order, limit: F.limit, offset: F.offset });
    for (const k of ['wizard', 'kind', 'result', 'q']) if (F[k]) p.set(k, F[k]);
    if (F.from) p.set('since', dayTs(F.from)); if (F.to) p.set('until', dayTs(F.to, true));
    try { data = await api('admin/history?' + p); } catch (e) { shell(`<div class="empty er">${esc(e.message)}</div>`); return; }
    syncUrl();
    const opt = (v, l, cur) => `<option value="${esc(v)}" ${v === cur ? 'selected' : ''}>${esc(l)}</option>`;
    const filters = `<div class="flt">
      <label>${T.wizard}<select data-f="wizard">${opt('', T.all, F.wizard)}${data.wizards.map(w => opt(w, w, F.wizard)).join('')}</select></label>
      <label>${T.kind}<select data-f="kind">${opt('', T.all, F.kind)}${['submit', 'load', 'test'].map(k => opt(k, kindLbl(k), F.kind)).join('')}</select></label>
      <label>${T.result}<select data-f="result">${opt('', T.all, F.result)}${opt('ok', T.ok, F.result)}${opt('error', T.error, F.result)}</select></label>
      <label>${T.from}<input type="date" data-f="from" value="${esc(F.from)}"></label>
      <label>${T.to}<input type="date" data-f="to" value="${esc(F.to)}"></label>
      <label>${T.search}<input type="search" data-f="q" value="${esc(F.q)}" placeholder="script.x, 401, timeout…"></label>
      <label>${T.perPage}<select data-f="limit">${[25, 50, 100, 200].map(n => opt(String(n), String(n), String(F.limit))).join('')}</select></label>
      <button id="clr">${T.clear}</button></div>`;
    const arrow = F.order === 'desc' ? '▼' : '▲';
    const rows = data.items.map(e => `<tr class="r ${e.id === openId ? 'open' : ''}" data-id="${esc(e.id)}">
        <td class="nw">${esc(fmtTs(e.ts))}</td><td>${esc(e.wizard || '—')}</td><td><span class="b k">${esc(kindLbl(e.kind))}</span></td>
        <td>${badge(e.ok)}</td><td>${e.kind === 'submit' ? e.actions : ''}</td><td class="nw">${e.ms != null ? e.ms + ' ' + T.ms : ''}</td>
        <td class="inf" title="${esc(e.info)}">${esc(e.info)}</td></tr>${e.id === openId ? `<tr class="dt"><td colspan="7"><div class="det" id="det">${T.loading}</div></td></tr>` : ''}`).join('');
    const end = Math.min(F.offset + F.limit, data.total);
    shell(filters + `<table><thead><tr><th class="sort" id="sortTs">${T.date} ${arrow}</th><th>${T.wizard}</th><th>${T.kind}</th><th>${T.result}</th>
      <th>${T.actions}</th><th>${T.time}</th><th>${T.detail}</th></tr></thead><tbody>${rows || `<tr><td colspan="7" class="empty">${T.none}</td></tr>`}</tbody></table>
      <div class="pg">${data.total ? `${F.offset + 1}–${end} ${T.of} ${data.total}` : ''}
      <button id="prev" ${F.offset ? '' : 'disabled'}>${T.prev}</button><button id="next" ${end < data.total ? '' : 'disabled'}>${T.next}</button></div>`);
    app.querySelectorAll('[data-f]').forEach(x => {
      const go = () => { F[x.dataset.f] = x.dataset.f === 'limit' ? +x.value : x.value; F.offset = 0; openId = null; list(); };
      if (x.type === 'search') { let tm; x.oninput = () => { clearTimeout(tm); tm = setTimeout(go, 350); }; } else x.onchange = go;
    });
    app.querySelector('#clr').onclick = () => { Object.assign(F, { wizard: '', kind: '', result: '', q: '', from: '', to: '', offset: 0 }); list(); };
    app.querySelector('#sortTs').onclick = () => { F.order = F.order === 'desc' ? 'asc' : 'desc'; F.offset = 0; list(); };
    app.querySelector('#prev').onclick = () => { F.offset = Math.max(0, F.offset - F.limit); list(); };
    app.querySelector('#next').onclick = () => { F.offset += F.limit; list(); };
    app.querySelectorAll('tr.r').forEach(tr => tr.onclick = () => { openId = openId === tr.dataset.id ? null : tr.dataset.id; list(); });
    if (openId && app.querySelector('#det')) {
      try { app.querySelector('#det').innerHTML = detail(await api('admin/history/' + encodeURIComponent(openId)), true); bindCopy(); }
      catch (e) { app.querySelector('#det').innerHTML = `<div class="er">${esc(e.message)}</div>`; }
    }
  }

  function exchange(tr) {
    if (!tr || (!tr.request && !tr.response)) return '';
    const req = tr.request ? `${tr.request.method ? esc(tr.request.method) + ' ' : ''}${esc(tr.request.url || tr.request.broker || '')}` : '';
    const res = tr.response;
    return `<div class="cols"><div><h4>${T.request}</h4>${req ? `<div><code>${req}</code></div>` : ''}<pre>${json(tr.request)}</pre></div>
      <div><h4>${T.response}${res && res.status != null ? ` · HTTP ${esc(res.status)} ${esc(res.reason || '')}` : ''}</h4>
      ${res ? `<pre>${json(res)}</pre>` : `<pre>${T.noResp}</pre>`}${tr.attempts?.length > 1 ? `<div class="hint">${T.attempts}: ${esc(tr.attempts.join(' → '))}</div>` : ''}</div></div>`;
  }

  function detail(e, inline) {
    const meta = [[T.id, e.id], [T.date, fmtTs(e.ts)], [T.kind, kindLbl(e.kind)], [T.wizard, e.wizard], [T.lang, e.lang],
      [T.time, e.ms != null ? e.ms + ' ' + T.ms : ''], [T.user, e.user], [T.client, e.client]].filter(x => x[1]);
    let h = `<div class="meta">${meta.map(([k, v]) => `<b>${esc(k)}</b><span>${esc(v)}</span>`).join('')}<b>${T.result}</b><span>${badge(e.ok)}</span></div>`;
    if (inline) h += `<div style="margin-top:6px"><a class="lnk" href="?id=${encodeURIComponent(e.id)}" target="_blank">${T.open}</a></div>`;
    if (e.error) h += `<h3>${T.error}</h3><div class="er">${esc(e.error)}</div>`;
    if (e.answers) h += `<h3>${T.answers}</h3><pre>${json(e.answers)}</pre>`;
    if (e.summary) h += `<h3>${T.summary}</h3><pre>${esc(e.summary)}</pre>`;
    for (const r of e.results || []) {
      h += `<div class="act"><div class="hd">${badge(r.ok)} ${esc(r.name)} <span class="b k">${esc(r.type)}</span>
        ${r.trace?.ms != null ? `<span class="hint">${r.trace.ms} ${T.ms}</span>` : ''}${r.skipped ? `<span class="hint">${T.skipped}</span>` : ''}</div>
        ${r.error ? `<div class="er">${esc(r.error)}</div>` : r.detail ? `<div class="hint">${esc(r.detail)}</div>` : ''}${exchange(r.trace)}</div>`;
    }
    if (e.reads?.length) h += `<h3>${T.reads}</h3><pre>${json(e.reads)}</pre>`;
    if (e.checks) h += `<h3>${T.checks}</h3>` + e.checks.map(c => `<div class="act"><div class="hd">${badge(c.ok)} ${esc(c.connection)} <span class="b k">${esc(c.type)}</span> <code>${esc(c.url || '')}</code>${c.status ? ` · HTTP ${esc(c.status)}` : ''}</div>${c.error ? `<div class="er">${esc(c.error)}</div>` : ''}${c.body ? `<pre>${esc(c.body)}</pre>` : ''}</div>`).join('');
    h += `<details><summary>${T.raw}</summary><button class="copy" data-j="${esc(JSON.stringify(e, null, 2))}">${T.copy}</button><pre>${json(e)}</pre></details>`;
    return h;
  }
  function bindCopy() {
    app.querySelectorAll('.copy').forEach(b => b.onclick = async ev => { ev.stopPropagation(); try { await navigator.clipboard.writeText(b.dataset.j); b.textContent = T.copied; } catch (e) { } });
  }

  async function one(id) {
    try { const e = await api('admin/history/' + encodeURIComponent(id)); shell(`<div class="act det">${detail(e, false)}</div>`); bindCopy(); document.title = `${e.wizard || e.kind} · ${e.id}`; }
    catch (e) { shell(`<div class="empty er">${esc(e.message === 'entry not found' ? T.notFound : e.message)}</div>`); }
  }

  document.title = 'Wizard4All · ' + T.title;
  qs.get('id') ? one(qs.get('id')) : list();
})();
