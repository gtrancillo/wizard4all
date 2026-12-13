/* Wizard4All runner: renders a wizard "view" (from /api/wizards/<id>) and collects answers.
   Wizard4All.mount(el, view, {lang, submit(answers)->Promise, preview(answers)->Promise<string>, dryRun,
     only: '<step id>'   (editor: render just that step, whatever its show_if says),
     showAll: true       (editor: ignore show_if of steps and fields),
     startStep: n | 'summary', answers: {...}}) */
(function (g) {
  const T = {
    en: { next: 'Next →', back: '← Back', step: (a, b) => `Step ${a} of ${b}`, summary: 'Summary', review: 'Review and confirm.',
      sending: 'Sending…', required: 'Required', done: 'Done', close: 'You can close this screen.', logRef: 'History entry:', again: 'Start over', home: 'Home',
      failed: 'Some destinations failed', calc: 'Calculating…', yes: 'Yes', no: 'No', min: 'Minimum', max: 'Maximum', invalid: 'Invalid value',
      confirm: 'Confirm', send: 'Send', goingIn: n => `Going on in ${n} s…`, closingIn: n => `Closing in ${n} s…`, goNow: 'Continue', stay: 'Stay here' },
    es: { next: 'Siguiente →', back: '← Atrás', step: (a, b) => `Paso ${a} de ${b}`, summary: 'Resumen', review: 'Revisá y confirmá.',
      sending: 'Enviando…', required: 'Obligatorio', done: 'Listo', close: 'Ya podés cerrar esta pantalla.', logRef: 'Registro en el historial:', again: 'Empezar de nuevo', home: 'Inicio',
      failed: 'Algunos destinos fallaron', calc: 'Calculando…', yes: 'Sí', no: 'No', min: 'Mínimo', max: 'Máximo', invalid: 'Valor inválido',
      confirm: 'Confirmar', send: 'Enviar', goingIn: n => `Continuando en ${n} s…`, closingIn: n => `Cerrando en ${n} s…`, goNow: 'Continuar', stay: 'Quedarme acá' },
  };
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function cond(c, A) {
    if (!c) return true;
    if (c.all) return c.all.every(x => cond(x, A));
    if (c.any) return c.any.some(x => cond(x, A));
    if (c.not) return !cond(c.not, A);
    // same canonical text and truthiness as conditions.py: null→'', true→'true', 2.0→'2', [] is falsy
    const v = A[c.field], S = x => x == null ? '' : String(x), T = x => Array.isArray(x) ? x.length > 0 : !!x;
    if ('equals' in c) return S(v) === S(c.equals);
    if ('not_equals' in c) return S(v) !== S(c.not_equals);
    if ('in' in c) return c.in.map(S).includes(S(v));
    if ('not_in' in c) return !c.not_in.map(S).includes(S(v));
    const N = x => x == null || x === '' || typeof x === 'object' ? NaN : Number(x);
    if ('gt' in c) return N(v) > N(c.gt);
    if ('lt' in c) return N(v) < N(c.lt);
    if ('truthy' in c) return T(v) === T(c.truthy);
    return true;
  }

  function mount(el, view, opts = {}) {
    const lang = opts.lang || 'en', t = T[lang] || T.en;
    const A = {}, touched = new Set(); let shown = '', idx = typeof opts.startStep === 'number' ? opts.startStep : 0, busy = false;
    el.style.setProperty('--acc', view.accent || '#4f9dff');
    for (const s of view.steps) for (const f of s.fields) if (f.default != null) A[f.id] = f.default;
    Object.assign(A, opts.answers || {}); Object.keys(opts.answers || {}).forEach(k => touched.add(k));

    const vis = c => opts.showAll || cond(c, A);
    const only = opts.only ? view.steps.find(s => s.id === opts.only) : null;
    const steps = () => only ? [only] : view.steps.filter(s => vis(s.show_if));
    const fieldsOf = s => s.fields.filter(f => vis(f.show_if));
    const confirmStep = view.confirm !== false;              // false: no summary screen, the last step submits
    const lastIdx = () => steps().length - (confirmStep ? 0 : 1);   // index of the screen that submits
    if (opts.startStep === 'summary' && !only) idx = lastIdx();
    const cleanA = () => { const o = {}; for (const s of steps()) for (const f of fieldsOf(s)) if (f.type !== 'info' && A[f.id] != null && A[f.id] !== '' && !(Array.isArray(A[f.id]) && !A[f.id].length)) o[f.id] = A[f.id]; return o; };

    function fieldHtml(f) {
      const v = A[f.id], id = 'f_' + f.id;
      let h = `<div class="field" data-f="${esc(f.id)}">`;
      if (f.type !== 'info' && f.label) h += `<label for="${id}">${esc(f.label)}${f.required ? ' <i class="req">*</i>' : ''}</label>`;
      switch (f.type) {
        case 'slider': h += `<div class="big" id="${id}_v">${esc(v ?? f.min ?? 0)}<small>${esc(f.unit)}</small></div><input type="range" id="${id}" min="${f.min ?? 0}" max="${f.max ?? 100}" step="${f.step ?? 1}" value="${esc(v ?? f.min ?? 0)}">`; break;
        case 'number': h += `<input type="number" inputmode="decimal" id="${id}" ${f.min != null ? `min="${f.min}"` : ''} ${f.max != null ? `max="${f.max}"` : ''} step="${f.step ?? 'any'}" value="${esc(v ?? '')}" placeholder="${esc(f.placeholder)}">`; break;
        case 'toggle': h += `<div class="tog ${v ? 'on' : ''}" id="${id}" role="switch" aria-checked="${!!v}" tabindex="0"><span>${esc(f.text || '')}</span><div class="sw"></div></div>`; break;
        case 'buttons': h += `<div class="btns" id="${id}">` + f.options.map(o => `<button type="button" class="opt ${v != null && String(o.value) === String(v) ? 'on' : ''}" aria-pressed="${v != null && String(o.value) === String(v)}" data-v="${esc(o.value)}">${esc(o.label)}</button>`).join('') + `</div>`; break;
        case 'chips': case 'multichips': {
          const sel = f.type === 'multichips' ? (v || []).map(String) : [String(v)];
          h += `<div class="chips" id="${id}">` + f.options.map(o => `<div class="chip ${sel.includes(String(o.value)) ? 'on' : ''}" data-v="${esc(o.value)}">${esc(o.label)}</div>`).join('') + `</div>`; break; }
        case 'select': h += `<select id="${id}"><option value=""></option>` + f.options.map(o => `<option value="${esc(o.value)}" ${String(o.value) === String(v) ? 'selected' : ''}>${esc(o.label)}</option>`).join('') + `</select>`; break;
        case 'textarea': h += `<textarea id="${id}" rows="${f.rows || 4}" placeholder="${esc(f.placeholder)}">${esc(v ?? '')}</textarea>`; break;
        case 'date': case 'time': h += `<input type="${f.type}" id="${id}" value="${esc(v ?? '')}">`; break;
        case 'info': h += `<div class="info">${esc(f.text || f.label)}</div>`; break;
        default: h += `<input type="text" id="${id}" value="${esc(v ?? '')}" placeholder="${esc(f.placeholder)}">`;
      }
      if (f.hint) h += `<div class="hint">${esc(f.hint)}</div>`;
      return h + `<div class="ferr"></div></div>`;
    }

    function bind(f) {
      const x = el.querySelector('#f_' + CSS.escape(f.id)); if (!x) return;
      const set = val => { A[f.id] = val; touched.add(f.id); };
      // a field's show_if may depend on another field of the same step: re-render the step when the visible set changes
      const refresh = () => { const vs = steps(); if (idx < vs.length && vs.length + ':' + fieldsOf(vs[idx]).map(f => f.id).join() !== shown) render(); else progress(); };
      if (f.type === 'slider') { x.oninput = () => { set(Number(x.value)); el.querySelector('#f_' + f.id + '_v').firstChild.nodeValue = x.value;  }; x.onchange = refresh; }
      else if (f.type === 'toggle') { const flip = () => { x.classList.toggle('on'); set(x.classList.contains('on')); x.setAttribute('aria-checked', x.classList.contains('on')); refresh(); }; x.onclick = flip; x.onkeydown = e => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); flip(); } }; }
      else if (f.type === 'chips') x.onclick = e => { const c = e.target.closest('.chip'); if (!c) return; x.querySelectorAll('.chip').forEach(n => n.classList.remove('on')); c.classList.add('on'); set(f.options.find(o => String(o.value) === c.dataset.v).value); refresh(); };
      else if (f.type === 'buttons') x.onclick = e => {
        const c = e.target.closest('.opt'); if (!c || busy) return;
        x.querySelectorAll('.opt').forEach(n => n.classList.remove('on')); c.classList.add('on');
        const s = steps()[idx];
        if (s) for (const g of fieldsOf(s)) if (g.type === 'buttons' && g.id !== f.id) A[g.id] = null;
        set(f.options.find(o => String(o.value) === c.dataset.v).value);
        render();                                                // only picks: Next/Send stays the one action
      };
      else if (f.type === 'multichips') x.onclick = e => { const c = e.target.closest('.chip'); if (!c) return; c.classList.toggle('on'); set([...x.querySelectorAll('.chip.on')].map(n => f.options.find(o => String(o.value) === n.dataset.v).value)); refresh(); };
      else if (f.type === 'select') x.onchange = () => { const o = f.options.find(o => String(o.value) === x.value); set(o ? o.value : null); refresh(); };
      else if (f.type === 'number') { x.oninput = () => set(x.value === '' ? null : Number(x.value)); x.onchange = refresh; }
      else if (f.type !== 'info') { x.oninput = () => set(x.value); x.onchange = refresh; }
    }

    function validate(s) {
      let ok = true;
      for (const f of fieldsOf(s)) {
        const box = el.querySelector(`[data-f="${CSS.escape(f.id)}"] .ferr`); if (!box) continue;
        const v = A[f.id]; let msg = '';
        const empty = v == null || v === '' || (Array.isArray(v) && !v.length);
        if (f.type !== 'info') {
          if (f.required && empty) msg = t.required;
          else if (!empty && (f.type === 'number' || f.type === 'slider')) { if (f.min != null && v < f.min) msg = `${t.min}: ${f.min}`; if (f.max != null && v > f.max) msg = `${t.max}: ${f.max}`; }
          else if (!empty && f.pattern && !new RegExp('^(?:' + f.pattern + ')$').test(String(v))) msg = t.invalid;
        }
        box.textContent = msg; if (msg) ok = false;
      }
      return ok;
    }

    function progress() {
      let total = steps().length + (confirmStep ? 1 : 0), pos = Math.min(idx, total - 1) + 1;
      if (only) { total = view.steps.length + (confirmStep ? 1 : 0); pos = view.steps.indexOf(only) + 1; }
      const b = el.querySelector('.bar > i'); if (b) b.style.width = (pos / total * 100) + '%';
      const c = el.querySelector('.count'); if (c) c.textContent = t.step(pos, total);
    }

    // validate the current step, then go to the next screen or, if this screen is the last one, submit
    function advance(btn) {
      const vs = steps(); if (idx >= vs.length || !validate(vs[idx])) return;
      if (idx >= lastIdx()) return submit(btn);
      idx++; render();
    }

    async function render() {
      const vs = steps(), onSummary = confirmStep && idx >= vs.length; let body = '';
      // the screen that sends says so: summary → "Confirm", last step without summary → "Send" (or submit_label)
      const lastHere = !onSummary && !confirmStep && (only ? only === view.steps[view.steps.length - 1] : idx >= lastIdx());
      const submitsHere = lastHere && !only;
      const sendLabel = esc(view.submit_label || (onSummary ? t.confirm : t.send));
      const mainBtn = onSummary || submitsHere ? `<button class="btn-ok" id="ok">${sendLabel}</button>`
        : `<button class="btn-next" id="next">${lastHere ? sendLabel : t.next}</button>`;
      shown = onSummary ? '' : vs.length + ':' + fieldsOf(vs[idx]).map(f => f.id).join();   // step count changes the Next/Send label
      if (!onSummary) { const s = vs[idx]; body = `${s.title ? `<h2>${esc(s.title)}</h2>` : ''}${s.description ? `<p class="d">${esc(s.description)}</p>` : ''}` + fieldsOf(s).map(fieldHtml).join(''); }
      else body = `<h2>${t.summary}</h2><p class="d">${t.review}</p><div class="sum" id="sum">${t.calc}</div><div id="res"></div>`;
      el.innerHTML = `<div class="wz">${view.show_title === false ? '' : `<h1>${esc(view.emoji || '')} ${esc(view.title)}</h1>`}<div class="bar"><i></i></div><div class="count"></div>
        <div class="card">${body}<div class="nav">${idx > 0 && !only ? `<button class="btn-back" id="back">${t.back}</button>` : ''}
        ${mainBtn}</div><div class="err" id="err"></div>${onSummary ? '' : '<div id="res"></div>'}</div></div>`;
      progress();
      if (!onSummary) fieldsOf(vs[idx]).forEach(bind);
      el.querySelector('#back')?.addEventListener('click', () => { idx--; render(); });
      el.querySelector('#next')?.addEventListener('click', e => {
        if (!validate(vs[idx])) return;
        if (only) { const b = e.currentTarget, old = b.textContent; b.textContent = '✓'; setTimeout(() => { if (b.isConnected) b.textContent = old; }, 700); return; }  // editor: just check the step
        idx++; render();
      });
      if (submitsHere) el.querySelector('#ok').onclick = e => advance(e.currentTarget);
      if (onSummary) {
        try { const s = opts.preview ? await opts.preview(cleanA()) : ''; el.querySelector('#sum').textContent = s || autoSummary(); }
        catch (e) { el.querySelector('#sum').textContent = autoSummary(); }
        el.querySelector('#ok').onclick = e => submit(e.currentTarget);
      }
    }

    function autoSummary() {
      const lab = {}; view.steps.forEach(s => s.fields.forEach(f => lab[f.id] = f));
      return Object.entries(cleanA()).map(([k, v]) => {
        const f = lab[k]; let x = v;
        const lbl = val => (f.options.find(o => String(o.value) === String(val)) || { label: val }).label;
        if (Array.isArray(v)) x = v.map(lbl).join(', '); else if (f.options?.length) x = lbl(v); else if (typeof v === 'boolean') x = v ? t.yes : t.no;
        return `${f.label || k}: ${x}`;
      }).join('\n');
    }

    async function submit(b) {
      if (busy) return; busy = true;
      const label = b.textContent; b.disabled = true; b.textContent = t.sending; el.querySelector('#err').textContent = '';
      try {
        const r = await opts.submit(cleanA());
        if (opts.dryRun) { el.querySelector('#res').innerHTML = `<pre class="plan">${esc(JSON.stringify(r, null, 2))}</pre>`; b.disabled = false; b.textContent = label; busy = false; return; }
        const fin = r.ok && view.finish && view.finish !== 'stay' ? view.finish : '';
        el.innerHTML = `<div class="wz"><div class="card done"><div class="e">${r.ok ? '✅' : '⚠️'}</div><h2>${r.ok ? esc(r.message || t.done) : esc(t.failed)}</h2>
          ${r.ok ? `${r.summary ? `<div class="sum">${esc(r.summary)}</div>` : ''}<p class="d" id="fin">${t.close}</p>` : `<div class="sum">${esc([r.error, ...(r.results || []).filter(x => !x.ok).map(x => x.name + ': ' + x.error)].filter(Boolean).join('\n'))}</div>${r.log_id ? `<p class="d">${t.logRef} ${esc(r.log_id)}</p>` : ''}`}
          <div class="nav">${fin ? `<button class="btn-back lnk" id="stay">${t.stay}</button><button class="btn-next" id="gonow">${t.goNow}</button>`
            : `<a class="btn-next lnk" href="${opts.homeHref || './'}">${t.home}</a>`}</div></div></div>`;
        if (fin) countdown(fin);
      } catch (e) { b.disabled = false; b.textContent = label; el.querySelector('#err').textContent = e.message; busy = false; }
    }
    // ---- after a successful submit: go to view.finish_url or close, after view.finish_delay seconds
    function countdown(fin) {
      let left = Math.max(0, Math.round(Number(view.finish_delay ?? 3))), timer = null, over = false;
      const msg = el.querySelector('#fin'), stop = () => { over = true; clearInterval(timer); };
      const go = () => { if (over) return; stop(); finishNow(fin, msg); };
      const tick = () => { if (left <= 0) return go(); msg.textContent = (fin === 'url' ? t.goingIn : t.closingIn)(left); left--; };
      el.querySelector('#gonow').onclick = go;
      el.querySelector('#stay').onclick = () => { stop(); msg.textContent = t.close; el.querySelector('.nav').innerHTML = `<a class="btn-next lnk" href="${opts.homeHref || './'}">${t.home}</a>`; };
      tick(); if (!over) timer = setInterval(tick, 1000);
    }
    function finishNow(fin, msg) {
      const url = (view.finish_url || '').trim();
      if (fin === 'url') return navigate(url);
      try { window.close(); } catch { /* not ours to close */ }
      setTimeout(() => {          // still here: the browser refused (tab not opened by a script, app webview, HA panel…)
        const top = topWin();
        if (url) navigate(url);
        else if (top.history.length > 1) top.history.back();
        else msg.textContent = t.close;
      }, 300);
    }
    render();
    // getAnswers(true) -> only what the person typed/picked (not the defaults), so the editor can re-mount without freezing old defaults
    return { getStep: () => idx, getAnswers: onlyTouched => onlyTouched ? Object.fromEntries([...touched].filter(k => k in A).map(k => [k, A[k]])) : ({ ...A }) };
  }
  // the page that holds us: inside a Home Assistant panel (same-origin iframe) that is HA itself, so "/" is HA's home
  function topWin() { try { return window.top.location.href ? window.top : window; } catch { return window; } }
  function navigate(url) {
    const top = topWin(), dest = new URL(url || '/', top.location.href);
    const inHA = top !== window && top.document.querySelector('home-assistant');
    if (inHA && dest.origin === top.location.origin) {   // HA's own router: no page reload
      top.history.pushState(null, '', dest.pathname + dest.search + dest.hash);
      top.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: false } }));
    } else top.location.href = dest.href;
  }
  g.Wizard4All = { mount, cond, esc, navigate };
})(window);
