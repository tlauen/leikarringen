"""Felles semesterdata og HTML for kalenderen og gruppesidene."""
from pathlib import Path
from datetime import date
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
SEMESTER = json.loads((ROOT / 'innhald/haust-2026.json').read_text())
EVENTS = SEMESTER['arrangement']
NAMES = {
    'bulder-og-brak': 'BULder og brak',
    'songdansgruppa': 'Songdansgruppa',
    'folkedans-for-alle': 'Folkedans for alle',
    'grunnkurs': 'Grunnkurs i folkedans',
    'open-sal': 'Open sal',
    'finnskogpolslaget': 'Finnskogpolslaget',
    'sondansen': 'Søndansen',
}
MONTHS = {8: 'august', 9: 'september', 10: 'oktober', 11: 'november', 12: 'desember'}
DAYS = ['Måndag', 'Tysdag', 'Onsdag', 'Torsdag', 'Fredag', 'Laurdag', 'Sundag']


def date_label(event):
    day = date.fromisoformat(event['dato'])
    last = date.fromisoformat(event['sluttdato'])
    number = str(day.day) if day == last else f'{day.day}–{last.day}'
    return f'{number}. {MONTHS[day.month]}'


def time_label(event):
    if event['fra']:
        return f"{event['fra']}–{event['til']}"
    return 'Klokkeslett ikkje fastsett' if event['datogrunnlag'] == 'dome' else 'Klokkeslett ikkje oppgjeve'


def filters(group=None):
    groups = ''.join(f'<option value="{slug}">{name}</option>' for slug, name in NAMES.items())
    months = ''.join(f'<option value="2026-{m:02}">{name.capitalize()}</option>' for m, name in MONTHS.items())
    group_filter = '' if group else f'<label>Gruppe<select data-group-filter><option value="alle">Alle grupper</option>{groups}</select></label>'
    return f'<div class="filters calendar-filters">{group_filter}<label>Månad<select data-month-filter><option value="alle">Heile semesteret</option>{months}</select></label></div>'


def event_list(group=None, events=None):
    events = [e for e in (EVENTS if events is None else events) if group is None or e['gruppe'] == group]
    output = [f'<p class="muted" data-count aria-live="polite">Viser {len(events)} oppføringar</p><div data-calendar>']
    for month in MONTHS:
        monthly = [e for e in events if date.fromisoformat(e['dato']).month == month]
        if not monthly:
            continue
        output.append(f'<section class="calendar-month"><h2>{MONTHS[month].capitalize()} 2026</h2>')
        for e in monthly:
            day = date.fromisoformat(e['dato'])
            theme = f'<span class="event-theme">{escape(e["tema"])}</span>' if e['tema'] else ''
            if e['status'] == 'ingen_oving':
                status = '<span class="event-status no-practice">Inga øving</span>'
            elif e['datogrunnlag'] == 'dome':
                status = '<span class="event-status example-date">Dømedato</span>'
            elif e['datogrunnlag'] == 'vekeplan':
                status = '<span class="event-status">Frå vekeplanen</span>'
            else:
                status = ''
            teacher = f'<p><strong>Instruktør:</strong> {escape(e["instruktor"])}</p>' if e['instruktor'] else ''
            musician = f'<p><strong>Musikar:</strong> {escape(e["musikar"])}</p>' if e.get('musikar') else ''
            provenance = {'datofesta': 'Dato og tema er henta frå den publiserte semesterplanen.', 'vekeplan': 'Datoen er utleidd frå vekeplanen. Sjå merknadene om oppstart, avslutning og unntak.', 'dome': 'Dømedato for vising av kalenderen. Dette er ikkje ein stadfesta historisk aktivitet.'}[e['datogrunnlag']]
            if e.get('tema_dome'):
                provenance += ' Tema og skildring er dømeinnhald til prototypen.'
            note = f'<p>{escape(e["omtale"])}</p>' if e['omtale'] else ''
            output.append(f'''<details class="event-item" id="{e['id']}" data-event data-group="{e['gruppe']}" data-month="{day:%Y-%m}">
<summary><span class="event-date"><time datetime="{e['dato']}">{date_label(e)}</time><small>{DAYS[day.weekday()]}</small></span><span class="event-title"><strong>{NAMES[e['gruppe']]}</strong>{theme}</span><span class="event-when">{time_label(e)}{status}</span><span class="event-expand" aria-hidden="true">+</span></summary>
<div class="event-description">{teacher}{musician}{note}<p><a href="@@arrangement/{e['id']}/">Eiga side for øvinga →</a></p><p><a href="@@ovingar/{e['gruppe']}/">Om gruppa og praktisk informasjon →</a></p><p class="muted">{provenance}</p></div></details>''')
        output.append('</section>')
    output.append('</div><p class="panel" data-calendar-empty hidden>Ingen oppføringar passar med valet. Prøv ei anna gruppe eller ein annan månad.</p>')
    return ''.join(output)


def source_notes():
    notes = ''.join(f'<li>{escape(note)}</li>' for note in SEMESTER['merknader'])
    return f'<details class="calendar-sources"><summary>Om datoane og kjeldene</summary><ul>{notes}</ul><p><a href="{SEMESTER["kjelde"]}">Semesterplanen hos BUL ↗</a> · <a href="{SEMESTER["skulerute"]}">Skuleruta i Oslo ↗</a></p></details>'
