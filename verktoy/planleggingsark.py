"""Visingsskisse av arbeidsarket. Interne verdiar er berre oppdikta døme."""
from html import escape
import json
from pathlib import Path


def build_planner(events, names):
    options = ''.join(f'<option value="{slug}">{name}</option>' for slug, name in names.items())
    groups = json.loads((Path(__file__).resolve().parents[1] / "innhald/grupper.json").read_text())
    places = {group["id"]: group["stad"] for group in groups}
    rows = []
    for index, event in enumerate(events):
        # Baseline inneheld berre informasjon som alt ligg i den offentlege planen.
        public = {key: event.get(key, '') for key in ('dato', 'sluttdato', 'tema', 'instruktor', 'musikar', 'omtale')}
        baseline = escape(json.dumps(public, ensure_ascii=False), quote=True)
        short_date = '.'.join(reversed(event['dato'].split('-')))
        if event['sluttdato'] != event['dato']:
            short_date = event['dato'][-2:] + '–' + '.'.join(reversed(event['sluttdato'].split('-')))
        values = [short_date, event['tema'], event['instruktor'], event.get('musikar', ''), 'Døme: avtale A', f'Dømeansvarleg {index % 4 + 1}', '', event['omtale']]
        fields = [('dato', 'Dato'), ('tema', 'Tema'), ('instruktor', 'Instruktør'), ('musikar', 'Musikar'), ('honorar', 'Avtalt honorar'), ('ansvar', 'Styreansvar'), ('kommentar', 'Kommentar'), ('omtale', 'Skildring')]
        cells = []
        for (key, label), value in zip(fields, values):
            attrs = f'data-plan-field="{key}" aria-label="{label}, {names[event["gruppe"]]}, {short_date}"'
            content = f'<textarea rows="2" {attrs}>{escape(value)}</textarea>' if key in ('kommentar', 'omtale') else f'<input {attrs} value="{escape(value, quote=True)}">'
            if key == 'dato':
                selection = f'<input type="checkbox" data-plan-select aria-label="Vel {names[event["gruppe"]]} {short_date}">'
                cells.append(f'<td class="plan-date-cell"><div class="plan-date-controls">{selection}<div>{content}<small class="plan-group-label">{names[event["gruppe"]]}</small></div></div></td>')
            else:
                cells.append(f'<td>{content}</td>')
        phase = 'pause' if event['status'] == 'ingen_oving' else 'followup' if index % 7 == 0 else 'pending' if index % 5 == 0 else 'ready'
        rows.append(f'''<tr data-plan-row data-group="{event['gruppe']}" data-event-id="{event['id']}" data-phase="{phase}" data-start-time="{escape(event['fra'] or '', quote=True)}" data-end-time="{escape(event['til'] or '', quote=True)}" data-place="{escape(places[event['gruppe']], quote=True)}" data-baseline="{baseline}">
{''.join(cells)}
<td class="plan-status"><button type="button" data-open-agreements>Avtalar</button><small data-public-state></small><button type="button" data-open-publish data-publish-scope="one">Publiser rada …</button></td></tr>''')

    headings = ''.join(f'<th scope="col">{title}<small>{"Internt" if private else "Offentleg"}</small></th>' for title, private in [('Dato',False),('Tema',False),('Instruktør',False),('Musikar',False),('Avtalt honorar',True),('Styreansvar',True),('Kommentar',True),('Skildring',False)])
    return f'''<div class="planner" data-planner>
<div class="plan-windowbar"><strong class="plan-full-title">Øvingar og semester · Hausten 2026</strong><button type="button" class="button secondary" data-plan-expand aria-pressed="false">Opne fullsidevising ↗</button></div>
<div class="plan-explanation"><strong>Arbeidsark med døme på interne avtalar.</strong><p>Honorar, styreansvar, avtalestatus og kommentarar er oppdikta i denne opne prototypen. Du kan prøve redigering og publiseringsstega, men ingenting blir lagra eller sendt til nettsida.</p></div>
<div class="planner-filters"><label>Gruppe<select aria-label="Gruppe" data-plan-group><option value="alle">Alle grupper</option>{options}</select></label><label>Avtalestatus<select aria-label="Avtalestatus" data-plan-status-filter><option value="alle">Alle statusar</option><option value="ready">Klart</option><option value="pending">Avtalar pågår</option><option value="followup">Treng oppfølging</option><option value="pause">Inga øving</option></select></label></div>
<div class="planner-tabs" role="tablist" aria-label="Vising av semesterplanen"><button role="tab" aria-selected="true" aria-controls="plan-work" id="tab-work" data-plan-tab="work">Arbeidsark</button><button role="tab" aria-selected="false" aria-controls="plan-public" id="tab-public" data-plan-tab="public">Offentleg førehandsvising</button></div>
<div id="plan-work" role="tabpanel" aria-labelledby="tab-work"><div class="plan-toolbar"><p data-plan-count aria-live="polite"></p><div><button type="button" class="button secondary" data-select-ready>Vel klare rader</button><button type="button" class="button secondary" data-clear-selection>Fjern val</button></div></div><p class="plan-help">Skriv rett i cellene. Tab går bortover, Enter går nedover. Alt+Enter gir linjeskift. Du kan lime inn fleire celler frå Excel. Skriveendringar blir ikkje borte når du filtrerer.</p>
<div class="plan-sheet-scroll" tabindex="0" role="region" aria-label="Semesterark med vassrett rulling"><table class="plan-sheet"><thead><tr>{headings}<th scope="col">Status<small>Avtalar og publisering</small></th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></div>
<div id="plan-public" role="tabpanel" aria-labelledby="tab-public" hidden><div class="plan-preview-controls"><label>Vis<select data-preview-version aria-label="Offentleg versjon"><option value="draft">Utkast med endringane dine</option><option value="published">Sist publiserte versjon i prøva</option></select></label><p>Berre dato, tema, instruktør, musikar og skildring blir viste her.</p></div><div data-public-preview></div></div>
<div class="plan-footer"><p data-plan-message role="status">Ingen endringar i denne prøva er lagra permanent.</p><div class="plan-publish-actions"><button type="button" class="button secondary" data-open-spond>Eksporter til Spond …</button><button type="button" class="button" data-open-publish data-publish-scope="selected" disabled>Publiser valde rader …</button><button type="button" class="button secondary" data-open-publish data-publish-scope="all">Publiser heile semesteret …</button></div></div>
<dialog class="plan-dialog" data-agreements-dialog aria-labelledby="agreements-title"><h2 id="agreements-title">Kva er avtalt?</h2><p data-agreements-event></p><div data-agreement-fields></div><label class="choice"><input type="checkbox" data-followup>Treng særskild oppfølging</label><p class="muted">Grøn rad betyr at alle avtalane er avklarte eller ikkje relevante. Publisering er eit eige steg.</p><div class="actions"><button type="button" class="button" data-apply-agreements>Bruk status i prøva</button><button type="button" class="button secondary" data-close-dialog>Lukk</button></div></dialog>
<dialog class="plan-dialog publish-dialog" data-publish-dialog aria-labelledby="publish-title"><h2 id="publish-title">Sjå over det offentlege innhaldet</h2><p>Honorar, styreansvar, interne kommentarar og avtalestatus er ikkje med.</p><label class="plan-publish-mode">Kva vil du publisere?<select data-publish-mode><option value="full">Datoar og det offentlege innhaldet som er fylt inn</option><option value="dates">Berre datoar og grupper – utan tema og annan omtale</option></select></label><p data-publish-warning class="notice"></p><div data-publish-preview></div><div class="actions"><button type="button" class="button" data-confirm-publish>Prøv publiseringssteget</button><button type="button" class="button secondary" data-close-dialog>Tilbake til arket</button></div><p class="muted">Dette endrar berre førehandsvisinga i denne nettlesarfana. Ingen data blir publiserte på GitHub Pages.</p></dialog>
<dialog class="plan-dialog publish-dialog" data-spond-dialog aria-labelledby="spond-title"><h2 id="spond-title">Eksporter til Spond</h2><p>Last ned ei kalenderfil (.ics) med dato, tid, stad og offentleg innhald frå arbeidsarket. Honorar, styreansvar, kommentarar og avtalestatus er ikkje med.</p><label class="plan-publish-mode">Kva øvingar?<select data-spond-scope><option value="selected">Valde synlege rader</option><option value="visible">Alle synlege rader</option><option value="all">Heile semesteret, uavhengig av filter</option></select></label><label class="plan-publish-mode">Innhald<select data-spond-mode><option value="full">Alt offentleg innhald som er fylt inn</option><option value="dates">Berre datoar, tider, grupper og stad</option></select></label><p class="notice" data-spond-warning></p><div data-spond-preview></div><div class="actions"><button type="button" class="button" data-download-spond>Last ned kalenderfil</button><button type="button" class="button secondary" data-close-dialog>Avbryt</button></div><h3>Slik importerer du</h3><ol><li>Opne rett gruppe i Spond på nett.</li><li>Vel Arrangement → Planlegg sesongen → Importer, og vel kalenderfila.</li><li>Sjå over datoar, tider og mottakarar før du lagrar.</li></ol><p>Filtrer gjerne på éi gruppe før eksport, så du får ei fil per Spond-gruppe. Rader med «Inga øving» blir utelatne. Datoar utan klokkeslett blir heildagar i fila; fastset tid i Spond før lagring.</p><p class="muted">Dette er ein eingongsimport. Seinare endringar blir ikkje synkroniserte. Ny import kan gi doble arrangement. Eksporten lastar ned ei faktisk fil, men sender ingenting til Spond.</p><p><a href="https://help.spond.com/app/nb/articles/133121-sesongplanlegger">Spond si rettleiing for sesongplanleggjaren ↗</a></p></dialog>
</div>'''
