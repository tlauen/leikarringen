"""Felles spørsmål og svar. Prisar og innmeldingslenkje blir ikkje dupliserte."""
from html import escape
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


def faq_section(page):
    questions = json.loads((ROOT/'innhald/sporsmal.json').read_text())[page]
    prices = json.loads((ROOT/'innhald/prisar.json').read_text())
    entries = []
    for item in questions:
        answer = item['svar'].format(enkeltoving=prices['utan_medlemskap'])
        links = []
        for link in item['lenkjer']:
            address = link['adresse'].format(innmelding=prices['innmelding'])
            if not address.startswith('https://'):
                address = '@@'+address
            links.append(f'<a href="{escape(address, quote=True)}">{escape(link["tekst"])} →</a>')
        actions = '<p>'+' · '.join(links)+'</p>' if links else ''
        entries.append(f'<details><summary>{escape(item["sporsmal"])}</summary><p>{escape(answer)}</p>{actions}</details>')
    return '<section class="dance-questions" id="sporsmal"><h2>Ofte stilte spørsmål</h2>'+''.join(entries)+'</section>'
