"""Ei samla, nyttig inngangsside for gammaldans og nybyrjarar."""
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import json
import re
from pathlib import Path
from kalender import EVENTS, event_list

ROOT=Path(__file__).resolve().parents[1]


def build_dance_page(write_page):
    data=json.loads((ROOT/'innhald/gammaldans.json').read_text())
    paragraphs=''.join('<p>'+escape(text)+'</p>' for text in data['avsnitt'])
    dances=''.join(f'<article id="{item["id"]}"><h3>{escape(item["namn"])}</h3><p>{escape(item["omtale"])}</p></article>' for item in data['dansar'])
    questions=''.join(f'<details><summary>{escape(item["sporsmal"])}</summary><p>{escape(item["svar"])}</p></details>' for item in data['sporsmal'])
    relevant=[event for event in EVENTS if event['status'] != 'ingen_oving' and re.search(r'\b(vals|polka|reinlend|runddans|gammaldans|gammeldans)',event['tema'],re.I)]
    today=datetime.now(ZoneInfo('Europe/Oslo')).date().isoformat()
    upcoming=[event for event in relevant if event['sluttdato'] >= today]
    calendar=event_list(events=upcoming) if upcoming else '<p>Det er ikkje lagt inn komande øvingar med desse dansane som tema enno. Sjå kalenderen for semesterplanen, eller spør oss om kva som er planlagt.</p>'
    write_page('gammaldans',data['tittel'],f'''<p class="eyebrow">Vals, polka og reinlender</p><h1>{escape(data['tittel'])}</h1><p class="lead">{escape(data['innleiing'])}</p><div class="two-columns"><div>{paragraphs}</div><aside class="panel"><h2>Finn ei øving som passar</h2><p><a href="@@ovingar/grunnkurs/">Grunnkurs i folkedans →</a></p><p><a href="@@ovingar/folkedans-for-alle/">Folkedans for alle →</a></p><p><a href="@@bli-med/">Prisar, innmelding og vegvising →</a></p></aside></div><section><h2>Tre av dansane du kan bli kjend med</h2><div class="columns">{dances}</div></section><section><h2>Komande øvingar med gammaldans som tema</h2>{calendar}<p><a href="@@ovingar/">Sjå heile kalenderen →</a></p></section><section class="dance-questions"><h2>Før første øving</h2>{questions}<p><a href="@@kontakt/">Spør oss om å bli med →</a></p></section>''')
