// Lokal redigeringsprøve. Ingen lagring, publisering eller skrivande nettverkskall.
const pageData = document.querySelector('#page-editor-data');
if (pageData) {
  const original = JSON.parse(pageData.textContent);
  let modules = structuredClone(original.modules);
  let selectedId = modules[0]?.id;
  let nextId = modules.length + 1;
  let dirty = false;
  const container = document.querySelector('[data-editor-modules]');
  const outline = document.querySelector('[data-module-outline]');
  const preview = document.querySelector('[data-editor-preview]');
  const scope = document.querySelector('[data-preview-scope]');
  const status = document.querySelector('[data-editor-status]');
  const siteBase = new URL('../../../', location.href).href;
  if (matchMedia('(max-width:650px)').matches) document.querySelector('[data-module-menu]').open = false;
  const stylesheet = new URL('assets/site.css', siteBase).href;
  const safeOptions = {USE_PROFILES: {html: true}, FORBID_TAGS: ['script', 'style', 'iframe', 'object', 'embed', 'form'], FORBID_ATTR: ['style', 'srcset']};

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }
  function markDirty() {
    dirty = true;
    status.textContent = 'Endringar i fana · ikkje lagra';
  }
  function clean(html) { return DOMPurify.sanitize(html, safeOptions); }
  function markdown(text) { return clean(marked.parse(text, {gfm: true, breaks: false})); }
  function escape(text) { return String(text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;'); }

  function moduleHTML(module) {
    if (module.hidden) return '';
    if (!module.changed || module.kind === 'collection') return clean(module.html);
    const anchor = module.anchor ? ` id="${escape(module.anchor)}"` : '';
    if (module.kind === 'faq') {
      const items = module.items.map(item => `<details><summary>${escape(item.question)}</summary>${markdown(item.answer)}</details>`).join('');
      return `<section class="dance-questions"${anchor}><h2>${escape(module.title)}</h2>${items}</section>`;
    }
    return `<section class="editor-text-preview"${anchor}>${markdown(module.markdown)}</section>`;
  }
  function renderPreview() {
    const chosen = scope.value === 'page' ? modules : modules.filter(module => module.id === selectedId);
    const body = chosen.map(moduleHTML).join('') || '<p>Modulen er skjult i denne prøva.</p>';
    // Iframe utan script/same-origin-tilgang, og sanitering også av Markdown-HTML.
    const origin = location.origin;
    const csp = `default-src 'none'; style-src 'unsafe-inline' ${origin} https://fonts.googleapis.com; font-src ${origin} https://fonts.gstatic.com; img-src ${origin} data:; media-src ${origin}; base-uri ${origin}; form-action 'none'`;
    preview.srcdoc = `<!doctype html><html lang="nn"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="Content-Security-Policy" content="${escape(csp)}"><base href="${escape(siteBase)}"><link rel="stylesheet" href="${escape(stylesheet)}"><style>body{background:#fafafa}main.wrap{width:calc(100% - 40px);padding:28px 0;min-height:0}h1{font-size:2rem}.editor-text-preview img{max-width:100%;height:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}table{max-width:100%;font-size:.85rem}td,th{padding:8px;border:1px solid #d8dfea}a{overflow-wrap:anywhere}section:empty{display:none}</style></head><body><main class="wrap">${body}</main></body></html>`;
  }
  function selectModule(module) {
    selectedId = module.id;
    outline.querySelectorAll('button').forEach(button => button.setAttribute('aria-current', String(button.dataset.moduleTarget === selectedId)));
    renderPreview();
  }
  function change(module) {
    module.changed = true;
    markDirty();
    renderPreview();
  }
  function button(label, action, className = '') {
    const node = element('button', label, className);
    node.type = 'button';
    node.addEventListener('click', action);
    return node;
  }
  function textField(label, value, onInput) {
    const wrapper = element('label', undefined, 'editor-field');
    wrapper.append(element('span', label));
    const input = element('input');
    input.value = value;
    input.addEventListener('input', () => onInput(input.value));
    wrapper.append(input);
    return wrapper;
  }
  function markdownField(label, value, onInput) {
    const wrapper = element('div', undefined, 'markdown-field');
    const field = element('label', undefined, 'editor-field');
    field.append(element('span', label));
    const input = element('textarea');
    input.value = value;
    input.spellcheck = true;
    input.addEventListener('input', () => onInput(input.value));
    field.append(input);
    const toolbar = element('div', undefined, 'markdown-toolbar');
    toolbar.setAttribute('role', 'group');
    toolbar.setAttribute('aria-label', `${label}: formatering`);
    const formats = [
      ['Feit', '**', '**', 'tekst'], ['Kursiv', '*', '*', 'tekst'],
      ['Overskrift', '## ', '', 'Overskrift'], ['Lenkje', '[', '](kontakt/)', 'lenkjetekst'],
      ['Liste', '- ', '', 'Punkt i lista'], ['Sitat', '> ', '', 'Sitat'],
    ];
    formats.forEach(([name, before, after, fallback]) => toolbar.append(button(name, () => {
      const start = input.selectionStart, end = input.selectionEnd;
      const text = input.value.slice(start, end) || fallback;
      input.setRangeText(before + text + after, start, end, 'end');
      input.focus();
      input.setSelectionRange(start + before.length, start + before.length + text.length);
      input.dispatchEvent(new Event('input', {bubbles: true}));
    })));
    wrapper.append(toolbar, field);
    return wrapper;
  }
  function redrawOutline() {
    outline.replaceChildren();
    modules.forEach((module, index) => {
      const node = button(`${index + 1}. ${module.title}${module.hidden ? ' · skjult' : ''}`, () => {
        const panel = container.querySelector(`[data-module-id="${module.id}"]`);
        panel.open = true;
        module.open = true;
        selectModule(module);
        panel.scrollIntoView({block: 'start', behavior: 'smooth'});
      });
      node.dataset.moduleTarget = module.id;
      node.setAttribute('aria-current', String(module.id === selectedId));
      outline.append(node);
    });
  }
  function renderModules() {
    container.replaceChildren();
    modules.forEach((module, index) => {
      const panel = element('details', undefined, 'editor-module');
      panel.dataset.moduleId = module.id;
      panel.open = module.open ?? (index === 0);
      const summary = element('summary');
      const name = element('span', module.title);
      const type = module.kind === 'collection' ? 'Frå felles innhald' : module.kind === 'faq' ? 'Spørsmål og svar' : 'Markdown';
      summary.append(name, element('small', type));
      const body = element('div', undefined, 'editor-module-body');
      panel.append(summary, body);
      panel.addEventListener('toggle', () => {
        module.open = panel.open;
        if (panel.open) selectModule(module);
      });
      body.addEventListener('focusin', () => { if (selectedId !== module.id) selectModule(module); });
      body.append(textField('Modulnamn (i redaksjonen)', module.title, value => {
        module.title = value;
        name.textContent = value || 'Utan namn';
        redrawOutline();
        // Berre FAQ brukar modulnamnet som synleg overskrift.
        if (module.kind === 'faq') change(module); else markDirty();
      }));
      if (module.kind === 'collection') {
        body.append(element('p', `Innhaldet blir henta frå «${module.source}». Rediger oppføringane der, slik at dei samsvarar over heile nettsida.`, 'collection-note'));
        const link = element('a', `Opne ${module.source} ↗`);
        link.href = `../../${module.source_route}/`;
        link.target = '_blank'; link.rel = 'noopener';
        body.append(link);
      } else if (module.kind === 'faq') {
        module.items.forEach((item, itemIndex) => {
          const faq = element('details', undefined, 'editor-faq');
          faq.open = item.open ?? (itemIndex === 0);
          faq.addEventListener('toggle', () => { item.open = faq.open; });
          const title = element('summary', item.question || 'Nytt spørsmål');
          faq.append(title);
          const fields = element('div', undefined, 'editor-faq-body');
          fields.append(textField('Spørsmål', item.question, value => {
            item.question = value; title.textContent = value || 'Nytt spørsmål'; change(module);
          }));
          fields.append(markdownField('Svar (Markdown)', item.answer, value => { item.answer = value; change(module); }));
          fields.append(button('Fjern spørsmålet', () => {
            module.items.splice(itemIndex, 1); change(module); renderModules();
          }, 'quiet-button'));
          faq.append(fields);body.append(faq);
        });
        body.append(button('+ Legg til spørsmål', () => {
          module.items.push({question: 'Nytt spørsmål', answer: '', open: true});
          module.open = true;change(module);renderModules();
        }));
      } else {
        body.append(markdownField('Innhald (Markdown)', module.markdown, value => { module.markdown = value; change(module); }));
        body.append(element('p', 'Lenkjer, lister, overskrifter og bilete kan redigerast i Markdown. Sjå resultatet i førehandsvisinga.', 'editor-help'));
      }
      const actions = element('div', undefined, 'module-actions');
      const visible = element('label', undefined, 'editor-check');
      const check = element('input');check.type = 'checkbox';check.checked = !module.hidden;
      check.addEventListener('change', () => { module.hidden = !check.checked; markDirty(); redrawOutline(); renderPreview(); });
      visible.append(check, document.createTextNode('Vis modulen på sida'));
      actions.append(visible);
      [-1, 1].forEach(offset => {
        const move = button(offset < 0 ? 'Flytt opp ↑' : 'Flytt ned ↓', () => {
          const other = index + offset;
          [modules[index], modules[other]] = [modules[other], modules[index]];
          markDirty();renderModules();renderPreview();
        });
        move.disabled = index + offset < 0 || index + offset >= modules.length;
        actions.append(move);
      });
      actions.append(button(module.added ? 'Fjern modulen' : 'Nullstill modulen', () => {
        if (module.added) modules = modules.filter(item => item !== module);
        else modules[index] = structuredClone(original.modules.find(item => item.id === module.id));
        selectedId = modules[Math.min(index, modules.length - 1)]?.id;
        markDirty();renderModules();renderPreview();
      }, 'quiet-button'));
      body.append(actions);
      container.append(panel);
    });
    redrawOutline();
  }

  document.querySelectorAll('[data-editor-mode]').forEach(control => control.addEventListener('click', () => {
    const mode = control.dataset.editorMode;
    document.querySelector('[data-editor-layout]').dataset.mode = mode;
    document.querySelectorAll('[data-editor-mode]').forEach(item => item.setAttribute('aria-pressed', String(item === control)));
    if (mode === 'preview') scope.value = 'page';
    renderPreview();
  }));
  scope.addEventListener('change', renderPreview);
  document.querySelector('[data-add-module]').addEventListener('click', () => {
    const module = {id: `ny-${nextId++}`, title: 'Ny tekstmodul', kind: 'text', markdown: '## Ny overskrift\n\nSkriv teksten din her.', html: '', changed: true, added: true, open: true};
    if (document.querySelector('[data-editor-layout]').dataset.mode === 'preview') document.querySelector('[data-editor-mode=split]').click();
    modules.push(module);selectedId = module.id;markDirty();renderModules();renderPreview();
    container.lastElementChild.scrollIntoView({block: 'start', behavior: 'smooth'});
  });
  document.querySelector('[data-reset-page]').addEventListener('click', () => {
    if (dirty && !confirm('Nullstille alle endringane i denne prøva? Ingenting er lagra.')) return;
    modules = structuredClone(original.modules);selectedId = modules[0]?.id;dirty = false;
    document.querySelectorAll('[data-seo-title], [data-seo-description]').forEach(input => {
      input.value = input.defaultValue;input.dispatchEvent(new Event('input'));
    });
    dirty = false;status.textContent = 'Visingsskisse · utan lagring';renderModules();renderPreview();
  });
  document.querySelectorAll('[data-seo-title], [data-seo-description]').forEach(input => input.addEventListener('input', markDirty));
  window.addEventListener('beforeunload', event => { if (dirty) { event.preventDefault();event.returnValue = ''; } });
  renderModules();
  renderPreview();
}
