// Lokal redigeringsprøve. Ingen lagring, publisering eller skrivande nettverkskall.
const pageData = document.querySelector('#page-editor-data');
if (pageData) {
  const original = JSON.parse(pageData.textContent);
  let modules = structuredClone(original.modules);
  let selectedId = modules[0]?.id;
  let nextId = modules.length + 1;
  let dirty = false;
  const removedModules = [];
  let pickedKind = "text";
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
    if (module.kind === 'image') {
      const image = module.image;
      return clean(`<figure><img src="${escape(image.src)}" alt="${escape(image.alt)}"><figcaption>${escape(image.caption)}</figcaption></figure>`);
    }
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
    const body = chosen.map(moduleHTML).join('') || (modules.length ? '<p>Ingen synleg modul i dette utvalet.</p>' : '<p>Sida har ingen modular enno. Vel «Legg til modul» for å begynne.</p>');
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
    if (!modules.length) outline.append(element('p', 'Ingen modular på sida.'));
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
    if (!modules.length) container.append(element('p', 'Sida er tom i denne prøva. Legg til ein modul eller angre fjerninga.', 'empty-modules'));
    modules.forEach((module, index) => {
      const panel = element('details', undefined, 'editor-module');
      panel.dataset.moduleId = module.id;
      panel.open = module.open ?? (index === 0);
      const summary = element('summary');
      const name = element('span', module.title);
      const type = module.kind === 'collection' ? 'Frå felles innhald' : module.kind === 'faq' ? 'Spørsmål og svar' : module.kind === 'image' ? 'Bilete' : 'Markdown';
      summary.append(name, element('small', type));
      const body = element('div', undefined, 'editor-module-body');
      panel.append(summary, body);
      panel.addEventListener('toggle', () => {
        module.open = panel.open;
      });
      summary.addEventListener('click', () => selectModule(module));
      body.addEventListener('focusin', () => { if (selectedId !== module.id) selectModule(module); });
      body.append(textField(module.kind === 'faq' ? 'Overskrift på sida' : 'Modulnamn (i redaksjonen)', module.title, value => {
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
      } else if (module.kind === 'image') {
        const label = element('label', undefined, 'editor-field');
        label.append(element('span', 'Vel bilete frå arkivet'));
        const select = element('select');
        select.append(new Option('Bruk adressa i feltet nedanfor', ''));
        original.images.forEach((image, i) => select.append(new Option(image.caption, String(i))));
        const current = original.images.findIndex(image => image.src === module.image.src);
        select.value = current < 0 ? '' : String(current);
        select.addEventListener('change', () => {
          if (select.value === '') return;
          module.image = structuredClone(original.images[Number(select.value)]);
          change(module);renderModules();
        });
        label.append(select);body.append(label);
        [['Biletadresse', 'src'], ['Alternativ tekst', 'alt'], ['Bilettekst og kreditering', 'caption']].forEach(([label, key]) => {
          body.append(textField(label, module.image[key], value => { module.image[key] = value;change(module); }));
        });
        body.append(element('p', 'Bruk eit bilete de har rett til å bruke, og ta vare på krediteringa. Alternativ tekst skal forklare det biletet viser.', 'editor-help'));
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
      if (!module.added) actions.append(button('Nullstill modulen', () => {
        modules[index] = structuredClone(original.modules.find(item => item.id === module.id));
        selectedId = module.id;markDirty();renderModules();renderPreview();
      }, 'quiet-button'));
      actions.append(button('Fjern modulen', () => {
        removedModules.push({module: structuredClone(module), index});
        modules.splice(index, 1);
        selectedId = modules[Math.min(index, modules.length - 1)]?.id;
        markDirty();renderModules();renderPreview();
        const feedback = document.querySelector('[data-module-feedback]');
        feedback.hidden = false;
        document.querySelector('[data-module-feedback-text]').textContent = `«${module.title}» er fjerna frå sida.` + (module.kind === 'collection' ? ' Oppføringane i felles innhald blir ikkje sletta.' : '');
        container.querySelector(`[data-module-id="${selectedId}"] summary`)?.focus();
        if (!modules.length) document.querySelector('[data-add-module]').focus();
      }, 'remove-module'));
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
  const picker = document.querySelector('[data-module-picker]');
  const position = document.querySelector('[data-module-position]');
  const collectionSelect = document.querySelector('[data-collection-select]');
  original.collections.forEach((collection, index) => collectionSelect.append(new Option(collection.title, String(index))));
  document.querySelector('[data-add-module]').addEventListener('click', () => {
    position.replaceChildren(new Option('Sist på sida', 'end'), new Option('Først på sida', 'start'));
    modules.forEach((module, index) => position.append(new Option(`Etter ${index + 1}. ${module.title}`, module.id)));
    position.value = selectedId || 'end';
    pickedKind = 'text';
    document.querySelectorAll('[data-module-kind]').forEach(control => control.setAttribute('aria-pressed', String(control.dataset.moduleKind === pickedKind)));
    document.querySelector('[data-collection-choice]').hidden = true;
    picker.showModal();
  });
  document.querySelectorAll('[data-module-kind]').forEach(control => control.addEventListener('click', () => {
    pickedKind = control.dataset.moduleKind;
    document.querySelectorAll('[data-module-kind]').forEach(item => item.setAttribute('aria-pressed', String(item === control)));
    document.querySelector('[data-collection-choice]').hidden = pickedKind !== 'collection';
  }));
  document.querySelector('[data-cancel-module]').addEventListener('click', () => picker.close());
  document.querySelector('[data-confirm-module]').addEventListener('click', () => {
    const module = {id: `ny-${nextId++}`, kind: pickedKind, html: '', changed: true, added: true, open: true};
    if (pickedKind === 'collection') {
      Object.assign(module, structuredClone(original.collections[Number(collectionSelect.value)]));
      // Ein innsett samlingsmodul får ikkje ID-ar som kolliderer med andre modular.
      const template = document.createElement('template');template.innerHTML = clean(module.html);
      template.content.querySelectorAll('[id]').forEach(node => node.removeAttribute('id'));
      module.html = template.innerHTML;
    } else if (pickedKind === 'faq') {
      Object.assign(module, {title: 'Ofte stilte spørsmål', items: [{question:'Nytt spørsmål', answer:'Skriv svaret her.', open:true}]});
    } else if (pickedKind === 'image') {
      Object.assign(module, {title:'Bilete', image:structuredClone(original.images[0])});
    } else {
      Object.assign(module, {title:'Ny tekstmodul', markdown:'## Ny overskrift\n\nSkriv teksten din her.'});
    }
    const index = position.value === 'end' ? modules.length : position.value === 'start' ? 0 : modules.findIndex(item => item.id === position.value) + 1;
    picker.close();
    if (document.querySelector('[data-editor-layout]').dataset.mode === 'preview') document.querySelector('[data-editor-mode=split]').click();
    modules.splice(index, 0, module);selectedId = module.id;scope.value = 'module';
    markDirty();renderModules();renderPreview();
    const panel = container.querySelector(`[data-module-id="${module.id}"]`);
    panel.scrollIntoView({block:'start', behavior:'smooth'});panel.querySelector('input,textarea')?.focus({preventScroll:true});
  });
  document.querySelector('[data-undo-remove]').addEventListener('click', () => {
    const last = removedModules.pop();
    if (!last) return;
    modules.splice(Math.min(last.index, modules.length), 0, last.module);selectedId = last.module.id;
    last.module.open = true;markDirty();renderModules();renderPreview();
    document.querySelector('[data-module-feedback]').hidden = !removedModules.length;
    if (removedModules.length) document.querySelector('[data-module-feedback-text]').textContent = 'Du kan òg angre den førre fjerninga.';
    const panel = container.querySelector(`[data-module-id="${last.module.id}"]`);
    panel.scrollIntoView({block:'start',behavior:'smooth'});panel.querySelector('summary').focus();
  });
  document.querySelector('[data-reset-page]').addEventListener('click', () => {
    if (dirty && !confirm('Nullstille alle endringane i denne prøva? Ingenting er lagra.')) return;
    modules = structuredClone(original.modules);selectedId = modules[0]?.id;dirty = false;
    removedModules.length = 0;document.querySelector('[data-module-feedback]').hidden = true;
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
