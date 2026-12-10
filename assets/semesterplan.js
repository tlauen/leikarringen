// Berre ei lokal prøve: ingen lagring, nettverkskall eller eksport av interne felt.
const planner = document.querySelector('[data-planner]');
if (planner) {
  const rows = [...planner.querySelectorAll('[data-plan-row]')];
  const groupFilter = planner.querySelector('[data-plan-group]');
  const statusFilter = planner.querySelector('[data-plan-status-filter]');
  const message = planner.querySelector('[data-plan-message]');
  const preview = planner.querySelector('[data-public-preview]');
  const version = planner.querySelector('[data-preview-version]');
  const agreementDialog = planner.querySelector('[data-agreements-dialog]');
  const publishDialog = planner.querySelector('[data-publish-dialog]');
  const agreementLabels = {instruktor: 'Instruktør', musikar: 'Musikar', honorar: 'Honorar', ansvar: 'Styreansvar'};
  const fieldOrder = ['dato', 'tema', 'instruktor', 'musikar', 'honorar', 'ansvar', 'kommentar', 'omtale'];
  const state = new Map();
  let agreementRow;
  let publishRows = [];
  const publishMode = planner.querySelector('[data-publish-mode]');

  function field(row, key) {
    return row.querySelector(`[data-plan-field="${key}"]`);
  }

  function validDate(year, month, day) {
    const text = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    const parsed = new Date(`${text}T12:00:00Z`);
    return !Number.isNaN(parsed.valueOf()) && parsed.toISOString().slice(0, 10) === text ? text : null;
  }

  function parseDate(value) {
    const text = value.trim();
    if (/^\d{4}-\d{2}-\d{2}$/.test(text)) {
      const [y, m, d] = text.split('-').map(Number);
      const start = validDate(y, m, d);
      return start ? {dato: start, sluttdato: start} : null;
    }
    const match = text.match(/^(\d{1,2})(?:[–-](\d{1,2}))?\.(\d{1,2})\.(\d{4})$/);
    if (!match) return null;
    const start = validDate(+match[4], +match[3], +match[1]);
    const end = validDate(+match[4], +match[3], +(match[2] || match[1]));
    return start && end && start <= end ? {dato: start, sluttdato: end} : null;
  }

  // Eksplisitt liste over offentlege felt. Send aldri heile arbeidsraden vidare.
  function publicFields(row, mode = 'full') {
    const dates = parseDate(field(row, 'dato').value);
    return {
      dato: dates?.dato || '',
      sluttdato: dates?.sluttdato || '',
      gruppenamn: groupFilter.querySelector(`option[value="${row.dataset.group}"]`).textContent,
      tema: mode === 'dates' ? '' : field(row, 'tema').value.trim(),
      instruktor: mode === 'dates' ? '' : field(row, 'instruktor').value.trim(),
      musikar: mode === 'dates' ? '' : field(row, 'musikar').value.trim(),
      omtale: mode === 'dates' ? '' : field(row, 'omtale').value.trim(),
    };
  }

  function readiness(row) {
    const info = state.get(row);
    if (info.pause) return 'pause';
    if (info.followup) return 'followup';
    const agreementsDone = Object.values(info.agreements).every(value => value !== 'pending');
    const agreedFieldsPresent = Object.entries(info.agreements).every(([key, value]) => value !== 'agreed' || field(row, key).value.trim());
    return agreementsDone && agreedFieldsPresent && parseDate(field(row, 'dato').value) && field(row, 'tema').value.trim() ? 'ready' : 'pending';
  }

  function updateRow(row) {
    const info = state.get(row);
    const current = readiness(row);
    row.dataset.state = current;
    row.querySelector('[data-open-agreements]').textContent = {ready: '✓ Klart', pending: '◷ Avtalar pågår', followup: '! Treng oppfølging', pause: 'Inga øving'}[current];
    const currentPublic = publicFields(row);
    const changed = Object.keys(currentPublic).some(key => currentPublic[key] !== info.published[key]);
    row.querySelector('[data-public-state]').textContent = changed ? info.mode === 'dates' ? 'Datoar i prøva · innhald i utkast' : 'Offentleg: endringar i utkast' : info.simulated ? 'Publisert i prøva' : 'Offentleg: uendra';
    field(row, 'dato').setCustomValidity(parseDate(field(row, 'dato').value) ? '' : 'Bruk dd.mm.åååå eller dd–dd.mm.åååå.');
  }

  function visibleRows() { return rows.filter(row => !row.hidden); }

  function filterRows() {
    planner.dataset.singleGroup = String(groupFilter.value !== 'alle');
    rows.forEach(row => {
      row.hidden = (groupFilter.value !== 'alle' && row.dataset.group !== groupFilter.value)
        || (statusFilter.value !== 'alle' && row.dataset.state !== statusFilter.value);
    });
    const visible = visibleRows();
    const selected = rows.filter(row => row.querySelector('[data-plan-select]').checked).length;
    planner.querySelector('[data-plan-count]').textContent = `Viser ${visible.length} av ${rows.length} rader · ${selected} valde`;
    planner.querySelector('[data-publish-scope=selected]').disabled = !visible.some(row => row.querySelector('[data-plan-select]').checked);
    renderPublicPreview();
  }

  function appendText(parent, tag, text, className = '') {
    const element = document.createElement(tag);
    element.textContent = text;
    if (className) element.className = className;
    parent.append(element);
    return element;
  }

  function renderPublic(target, publicRows) {
    target.replaceChildren();
    if (!publicRows.length) { appendText(target, 'p', 'Ingen øvingar i dette utvalet.'); return; }
    publicRows.forEach(data => {
      const article = document.createElement('article');
      article.className = 'public-plan-item';
      appendText(article, 'p', data.dato ? (data.dato === data.sluttdato ? data.dato : `${data.dato} – ${data.sluttdato}`) : 'Dato må rettast', 'public-date');
      appendText(article, 'h3', data.tema || data.gruppenamn);
      if (data.tema) appendText(article, 'p', data.gruppenamn);
      if (data.instruktor) appendText(article, 'p', `Instruktør: ${data.instruktor}`);
      if (data.musikar) appendText(article, 'p', `Musikar: ${data.musikar}`);
      if (data.omtale) appendText(article, 'p', data.omtale);
      target.append(article);
    });
  }

  function renderPublicPreview() {
    const publicRows = visibleRows().map(row => version.value === 'published' ? state.get(row).published : publicFields(row));
    renderPublic(preview, publicRows);
  }

  rows.forEach(row => {
    const phase = row.dataset.phase;
    const baseline = JSON.parse(row.dataset.baseline);
    // Normaliser manglande musikar frå den importerte planen.
    baseline.musikar ||= '';
    baseline.gruppenamn = groupFilter.querySelector(`option[value="${row.dataset.group}"]`).textContent;
    state.set(row, {
      published: baseline,
      simulated: false,
      pause: phase === 'pause',
      followup: phase === 'followup',
      agreements: {instruktor: 'agreed', musikar: phase === 'pending' ? 'pending' : 'agreed', honorar: 'agreed', ansvar: 'agreed'},
    });
    // Ei danseøving kan ha eit tema utan eigen instruktør.
    if (!field(row, 'instruktor').value.trim()) state.get(row).agreements.instruktor = 'na';
    updateRow(row);
    row.querySelectorAll('[data-plan-field]').forEach(input => {
      input.addEventListener('input', () => {
        const info = state.get(row);
        if (input.dataset.planField in info.agreements) info.agreements[input.dataset.planField] = 'pending';
        if (input.dataset.planField === 'dato') Object.keys(info.agreements).forEach(key => { info.agreements[key] = 'pending'; });
        updateRow(row);
        renderPublicPreview();
        message.textContent = 'Endra i denne nettlesarfana. Ingenting er lagra eller publisert.';
      });
    });
    row.querySelector('[data-plan-select]').addEventListener('change', filterRows);
    row.querySelector('[data-open-agreements]').addEventListener('click', () => openAgreements(row));
  });

  function openAgreements(row) {
    agreementRow = row;
    planner.querySelector('[data-agreements-event]').textContent = `${field(row, 'dato').value} · ${field(row, 'tema').value}`;
    const container = planner.querySelector('[data-agreement-fields]');
    container.replaceChildren();
    Object.entries(agreementLabels).forEach(([key, name]) => {
      const label = appendText(container, 'label', name);
      const select = document.createElement('select');
      select.dataset.agreement = key;
      [['pending', 'Ikkje avklart'], ['agreed', 'Avtalt'], ['na', 'Ikkje relevant']].forEach(([value, text]) => select.add(new Option(text, value)));
      select.value = state.get(row).agreements[key];
      label.append(select);
    });
    planner.querySelector('[data-followup]').checked = state.get(row).followup;
    agreementDialog.showModal();
  }

  planner.querySelector('[data-apply-agreements]').addEventListener('click', () => {
    const info = state.get(agreementRow);
    agreementDialog.querySelectorAll('[data-agreement]').forEach(select => { info.agreements[select.dataset.agreement] = select.value; });
    info.followup = planner.querySelector('[data-followup]').checked;
    updateRow(agreementRow);
    agreementDialog.close();
    filterRows();
  });

  groupFilter.addEventListener('change', filterRows);
  statusFilter.addEventListener('change', filterRows);
  version.addEventListener('change', renderPublicPreview);
  planner.querySelector('[data-select-ready]').addEventListener('click', () => {
    rows.forEach(row => { row.querySelector('[data-plan-select]').checked = !row.hidden && readiness(row) === 'ready'; });
    filterRows();
  });
  planner.querySelector('[data-clear-selection]').addEventListener('click', () => {
    rows.forEach(row => { row.querySelector('[data-plan-select]').checked = false; });
    filterRows();
  });

  planner.querySelectorAll('[data-plan-tab]').forEach(button => {
    button.addEventListener('click', () => {
      planner.querySelectorAll('[data-plan-tab]').forEach(tab => { tab.setAttribute('aria-selected', String(tab === button)); });
      planner.querySelector('#plan-work').hidden = button.dataset.planTab !== 'work';
      planner.querySelector('#plan-public').hidden = button.dataset.planTab !== 'public';
      renderPublicPreview();
    });
    button.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
      event.preventDefault();
      const tabs = [...planner.querySelectorAll('[data-plan-tab]')];
      const next = tabs[(tabs.indexOf(button) + 1) % tabs.length];
      next.focus(); next.click();
    });
  });

  function refreshPublishPreview() {
    const invalid = publishRows.filter(row => !parseDate(field(row, 'dato').value)).length;
    planner.querySelector('[data-publish-warning]').textContent = `${publishRows.length} oppføringar i utvalet. ${invalid ? `${invalid} har ugyldig dato og må rettast.` : 'Datoane er gyldige. Det er ikkje nødvendig å ha avklart avtalane eller fylt inn tema for å publisere.'}`;
    planner.querySelector('[data-confirm-publish]').disabled = !publishRows.length || invalid > 0;
    renderPublic(planner.querySelector('[data-publish-preview]'), publishRows.map(row => publicFields(row, publishMode.value)));
  }

  planner.querySelectorAll('[data-open-publish]').forEach(button => button.addEventListener('click', () => {
    const scope = button.dataset.publishScope;
    // «Valde» gjeld synlege val. «Heile semesteret» er eksplisitt uavhengig av filter.
    publishRows = scope === 'one' ? [button.closest('[data-plan-row]')]
      : scope === 'all' ? rows : visibleRows().filter(row => row.querySelector('[data-plan-select]').checked);
    publishMode.value = 'full';
    refreshPublishPreview();
    publishDialog.showModal();
  }));
  publishMode.addEventListener('change', refreshPublishPreview);
  planner.querySelector('[data-confirm-publish]').addEventListener('click', () => {
    if (!publishRows.length || publishRows.some(row => !parseDate(field(row, 'dato').value))) return;
    publishRows.forEach(row => {
      state.get(row).published = publicFields(row, publishMode.value);
      state.get(row).mode = publishMode.value;
      state.get(row).simulated = true;
      updateRow(row);
    });
    publishDialog.close();
    renderPublicPreview();
    message.textContent = `${publishRows.length} øvingar publiserte i prøva. Den verkelege nettsida er ikkje endra.`;
  });
  planner.querySelectorAll('[data-close-dialog]').forEach(button => button.addEventListener('click', () => button.closest('dialog').close()));

  const spondDialog = planner.querySelector('[data-spond-dialog]');
  const spondScope = planner.querySelector('[data-spond-scope]');
  const spondMode = planner.querySelector('[data-spond-mode]');
  const spondWarning = planner.querySelector('[data-spond-warning]');
  const spondDownload = planner.querySelector('[data-download-spond]');

  function spondRows() {
    const selected = spondScope.value === 'all' ? rows : spondScope.value === 'visible' ? visibleRows()
      : visibleRows().filter(row => row.querySelector('[data-plan-select]').checked);
    return {selected, exported: selected.filter(row => !state.get(row).pause)};
  }

  function spondEvents() {
    // Bygg eit nytt objekt: aldri serialiser arbeidsraden eller interne avtalar.
    return spondRows().exported.map(row => ({
      ...publicFields(row, spondMode.value),
      id: row.dataset.eventId,
      fra: row.dataset.startTime,
      til: row.dataset.endTime,
      stad: row.dataset.place,
    }));
  }

  function refreshSpond() {
    const {selected, exported} = spondRows();
    const events = spondEvents();
    let problem = '';
    try { SpondExport.calendar(events); } catch (error) { problem = error.message; }
    spondDownload.disabled = Boolean(problem);
    const untimed = events.filter(event => !event.fra && !event.til).length;
    const groups = new Set(events.map(event => event.gruppenamn)).size;
    spondWarning.textContent = `${events.length} øvingar i fila. ${selected.length - exported.length} rader med inga øving er utelatne.`
      + (untimed ? ` ${untimed} har ikkje klokkeslett og blir heildagar.` : '')
      + (groups > 1 ? ` Utvalet inneheld ${groups} grupper. Spond vel mottakargruppe ved import; bruk gruppefilteret om du vil ha separate filer.` : '')
      + (problem ? ` Kan ikkje eksportere: ${problem}` : ' Sjå over utvalet før nedlasting.');
    const container = planner.querySelector('[data-spond-preview]');
    renderPublic(container, events);
    events.forEach((event, index) => {
      const article = container.children[index];
      appendText(article, 'p', event.fra ? `${event.fra}–${event.til} · norsk tid` : 'Klokkeslett ikkje fastsett');
      appendText(article, 'p', event.stad);
    });
  }

  planner.querySelector('[data-open-spond]').addEventListener('click', () => {
    spondScope.value = visibleRows().some(row => row.querySelector('[data-plan-select]').checked) ? 'selected' : 'visible';
    spondMode.value = 'full';
    refreshSpond();
    spondDialog.showModal();
  });
  spondScope.addEventListener('change', refreshSpond);
  spondMode.addEventListener('change', refreshSpond);
  spondDownload.addEventListener('click', () => {
    try {
      const events = spondEvents();
      const calendar = SpondExport.calendar(events);
      const url = URL.createObjectURL(new Blob([calendar], {type: 'text/calendar;charset=utf-8'}));
      const link = document.createElement('a');
      link.href = url;
      link.download = `leikarringen-spond-${new Date().toISOString().slice(0, 10)}.ics`;
      document.body.append(link); link.click(); link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      spondDialog.close();
      message.textContent = `Kalenderfil med ${events.length} øvingar er lasta ned. Importer fila i Spond og sjå over før du lagrar. Ingenting er sendt automatisk.`;
    } catch (error) {
      spondWarning.textContent = `Kan ikkje eksportere: ${error.message}`;
      spondDownload.disabled = true;
    }
  });

  // TSV frå Excel/Sheets: støttar hermeteikn, doble hermeteikn og linjeskift i celler.
  function parseTsv(text) {
    const result = [], row = [];
    let cell = '', quoted = false;
    for (let i = 0; i < text.length; i++) {
      const char = text[i];
      if (char === '"') {
        if (quoted && text[i + 1] === '"') { cell += '"'; i++; }
        else if (quoted || !cell) quoted = !quoted;
        else cell += char;
      } else if (!quoted && (char === '\t' || char === '\n' || char === '\r')) {
        row.push(cell); cell = '';
        if (char !== '\t') {
          result.push([...row]); row.length = 0;
          if (char === '\r' && text[i + 1] === '\n') i++;
        }
      } else cell += char;
    }
    if (cell || row.length) { row.push(cell); result.push(row); }
    return result;
  }

  planner.addEventListener('paste', event => {
    const input = event.target.closest('[data-plan-field]');
    const text = event.clipboardData?.getData('text/plain');
    if (!input || !text || !/[\t\n\r]/.test(text)) return;
    const matrix = parseTsv(text);
    if (!matrix.length) return;
    event.preventDefault();
    const visible = visibleRows();
    const startRow = visible.indexOf(input.closest('[data-plan-row]'));
    const startCol = fieldOrder.indexOf(input.dataset.planField);
    if (startRow + matrix.length > visible.length || matrix.some(row => startCol + row.length > fieldOrder.length)) {
      message.textContent = 'Innliminga er større enn dei synlege radene eller kolonnane. Ingen celler vart endra. Tilpass utvalet eller opprett fleire øvingar først.';
      return;
    }
    let count = 0;
    matrix.forEach((values, rowIndex) => {
      const row = visible[startRow + rowIndex];
      values.forEach((value, colIndex) => {
        const key = fieldOrder[startCol + colIndex];
        const input = field(row, key);
        if (input.value !== value) {
          if (key in state.get(row).agreements) state.get(row).agreements[key] = 'pending';
          if (key === 'dato') Object.keys(state.get(row).agreements).forEach(key => { state.get(row).agreements[key] = 'pending'; });
        }
        input.value = value;
        count++;
      });
      updateRow(row);
    });
    renderPublicPreview();
    message.textContent = `${count} celler fylte frå utklippstavla. Endringane er berre i denne prøva.`;
  });

  planner.addEventListener('keydown', event => {
    const input = event.target.closest('[data-plan-field]');
    if (!input || event.key !== 'Enter' || event.altKey || event.isComposing) return;
    event.preventDefault();
    const visible = visibleRows();
    const index = visible.indexOf(input.closest('[data-plan-row]')) + (event.shiftKey ? -1 : 1);
    if (visible[index]) field(visible[index], input.dataset.planField).focus();
  });

  // Zoom gjeld berre tabellen. Verktøylinja og dialogane held vanleg storleik.
  const sheetScroll = planner.querySelector('.plan-sheet-scroll');
  const table = planner.querySelector('.plan-sheet');
  const horizontalScroll = planner.querySelector('[data-plan-horizontal]');
  const zoomOutput = planner.querySelector('[data-plan-zoom-value]');
  const zoomFit = planner.querySelector('[data-plan-zoom-fit]');
  const zoomOut = planner.querySelector('[data-plan-zoom-out]');
  const zoomIn = planner.querySelector('[data-plan-zoom-in]');
  let zoomMode = matchMedia('(min-width:1000px)').matches ? 'fit' : 'manual';
  let tableZoom = 1;

  function updateHorizontalScroll() {
    const width = Math.ceil(table.getBoundingClientRect().width);
    horizontalScroll.firstElementChild.style.width = `${width}px`;
    horizontalScroll.hidden = width <= sheetScroll.clientWidth + 1;
    if (document.body.classList.contains('planner-fullpage')) horizontalScroll.scrollLeft = sheetScroll.scrollLeft;
  }
  function applyTableZoom() {
    // Ein skjult arbeidsark blir rekna om når fana blir opna att.
    if (!sheetScroll.clientWidth || !table.offsetWidth) return;
    if (zoomMode === 'fit') tableZoom = Math.min(1, Math.max(0.1, (sheetScroll.clientWidth - 1) / table.offsetWidth));
    table.style.setProperty('--plan-zoom', tableZoom);
    zoomOutput.textContent = `${Math.round(tableZoom * 100)} %`;
    zoomOutput.title = zoomMode === 'fit' ? 'Tilpassar automatisk alle kolonnane til breidda' : 'Manuelt zoomnivå';
    zoomFit.setAttribute('aria-pressed', String(zoomMode === 'fit'));
    zoomOut.disabled = tableZoom <= 0.1;
    zoomIn.disabled = tableZoom >= 1.5;
    if (zoomMode === 'fit') sheetScroll.scrollLeft = 0;
    updateHorizontalScroll();
  }
  function changeTableZoom(step) {
    zoomMode = 'manual';
    tableZoom = Math.min(1.5, Math.max(0.1, (Math.round(tableZoom * 10) + step) / 10));
    applyTableZoom();
  }
  zoomOut.addEventListener('click', () => changeTableZoom(-1));
  zoomIn.addEventListener('click', () => changeTableZoom(1));
  zoomFit.addEventListener('click', () => { zoomMode = 'fit';applyTableZoom(); });
  planner.querySelector('[data-plan-zoom-reset]').addEventListener('click', () => { zoomMode = 'manual';tableZoom = 1;applyTableZoom(); });
  sheetScroll.addEventListener('scroll', () => { if (document.body.classList.contains('planner-fullpage')) horizontalScroll.scrollLeft = sheetScroll.scrollLeft; });
  horizontalScroll.addEventListener('scroll', () => { if (document.body.classList.contains('planner-fullpage')) sheetScroll.scrollLeft = horizontalScroll.scrollLeft; });
  new ResizeObserver(applyTableZoom).observe(sheetScroll);

  const expandButton = planner.querySelector('[data-plan-expand]');
  let scrollBeforeFullpage = 0;
  function setFullpage(expanded, updateAddress = true) {
    if (expanded && !document.body.classList.contains('planner-fullpage')) scrollBeforeFullpage = window.scrollY;
    document.body.classList.toggle('planner-fullpage', expanded);
    expandButton.setAttribute('aria-pressed', String(expanded));
    expandButton.textContent = expanded ? '← Vanleg vising' : 'Opne fullsidevising ↗';
    if (updateAddress) {
      const address = new URL(location.href);
      if (expanded) address.searchParams.set('vising', 'fullside'); else address.searchParams.delete('vising');
      history.replaceState(null, '', address);
    }
    if (expanded) { window.scrollTo(0, 0);sheetScroll.scrollLeft = 0;applyTableZoom(); }
    else requestAnimationFrame(() => window.scrollTo(0, scrollBeforeFullpage));
  }
  expandButton.addEventListener('click', () => setFullpage(expandButton.getAttribute('aria-pressed') !== 'true'));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && document.body.classList.contains('planner-fullpage') && !planner.querySelector('dialog[open]')) {
      setFullpage(false);expandButton.focus();
    }
  });
  if (new URL(location.href).searchParams.get('vising') === 'fullside') setFullpage(true, false);

  filterRows();
}
