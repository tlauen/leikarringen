"""Offentleg detaljside per øving, med eventuell godkjend Event-merking."""
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from html import escape
import json
from kalender import EVENTS, date_label, time_label

ROOT = Path(__file__).resolve().parents[1]


def build_event_pages(write_page, seo):
    groups = {group['id']: group for group in json.loads((ROOT/'innhald/grupper.json').read_text())}
    today = datetime.now(ZoneInfo('Europe/Oslo')).date().isoformat()
    for event in EVENTS:
        group = groups[event['gruppe']]
        title = group['namn'] + (' – '+event['tema'] if event['tema'] else '')
        when = date_label(event)+' '+event['dato'][:4]
        people = ''.join(f'<p><strong>{label}:</strong> {escape(event[key])}</p>' for key,label in [('instruktor','Instruktør'),('musikar','Musikar')] if event.get(key))
        notes = []
        if event['status'] == 'ingen_oving':
            notes.append('Inga øving denne dagen.')
        if event['sluttdato'] < today:
            notes.append('Dette er ei oppføring frå eit tidlegare semester, ikkje ei komande øving.')
        if event['datogrunnlag'] == 'dome':
            notes.append('Dømedato til prototypen. Arrangementet er ikkje stadfesta.')
        elif event['datogrunnlag'] == 'vekeplan':
            notes.append('Datoen er utleidd frå vekeplanen. Sjå kjeldemerknadene i kalenderen.')
        if event.get('tema_dome'):
            notes.append('Tema og skildring er dømeinnhald.')
        notice = '<p class="notice">'+escape(' '.join(notes))+'</p>' if notes else ''
        body = f'''<a class="back" href="@@ovingar/">← Kalenderen</a><p class="eyebrow">{escape(group['namn'])}</p><h1>{escape(title)}</h1><p class="lead"><time datetime="{event['dato']}">{when}</time> · {escape(time_label(event))}</p>{notice}<p><strong>Stad:</strong> {escape(group['stad'])}</p>{people}<p>{escape(event['omtale'])}</p><div class="actions"><a class="button" href="@@ovingar/{event['gruppe']}/">Om gruppa</a><a class="button secondary" href="@@bli-med/">Prisar og vegvising</a></div>{seo.event_schema(event, group)}'''
        desc = f'{title} i Oslo, {when}. {time_label(event)}. {event["omtale"]}'
        write_page('arrangement/'+event['id'], title+' · '+when, body, description=desc, approved=seo.event_ready(event))
