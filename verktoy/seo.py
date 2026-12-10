"""Felles metadata og kontrollert overgang frå prototype til søkbar nettstad."""
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class TextSummary(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'p':
            classes = dict(attrs).get('class', '').split()
            self.active = not self.parts and 'eyebrow' not in classes
        if self.active and tag == 'br':
            self.parts.append(' ')

    def handle_data(self, text):
        if self.active:
            self.parts.append(text)

    def handle_endtag(self, tag):
        if tag == 'p':
            self.active = False


def json_script(data):
    # Metadata kan innehalde redaksjonell tekst, også </script>.
    return json.dumps(data, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')


class SiteSEO:
    def __init__(self, config=None):
        self.config = config if config is not None else json.loads((ROOT/'innhald/seo.json').read_text())
        self.live = self.config['indeksering'] is True
        self.base = self.config['lanseringsadresse'] if self.live else self.config['prototypeadresse']
        parsed = urlsplit(self.base)
        if parsed.scheme != 'https' or not parsed.netloc or parsed.query or parsed.fragment or parsed.username:
            raise ValueError('SEO krev ei full HTTPS-adresse utan spørjestreng. Set lanseringsadresse før indeksering blir aktivert.')
        self.base = self.base.rstrip('/')+'/'
        self.records = []

    def url(self, route):
        return self.base + (route.strip('/')+'/' if route else '')

    def metadata(self, route, title, content, *, description=None, approved=False):
        custom = self.config['sider'].get(route, {})
        title = custom.get('tittel') or f'{title} · Leikarringen i BUL Oslo'
        parser = TextSummary()
        parser.feed(content)
        summary = ' '.join(''.join(parser.parts).split())
        description = custom.get('skildring') or description or summary
        if not description:
            description = f'{title}. Informasjon frå Leikarringen i BUL Oslo.'
        indexable = self.live and approved is True
        record = dict(route=route, tittel=title, skildring=description, url=self.url(route), robots='index, follow' if indexable else 'noindex, follow', godkjend=approved)
        self.records.append(record)
        head = f'<title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}"><meta name="robots" content="{record["robots"]}"><link rel="canonical" href="{escape(record["url"], quote=True)}">'
        head += ''.join(f'<meta property="{key}" content="{escape(value, quote=True)}">' for key,value in [('og:type','website'),('og:locale','nn_NO'),('og:site_name','Leikarringen i BUL Oslo'),('og:title',title),('og:description',description),('og:url',record['url'])])
        return head

    def event_ready(self, event):
        today = datetime.now(ZoneInfo('Europe/Oslo')).date().isoformat()
        confirmed = event.get('seo_godkjend') is True and event['status'] == 'planlagt' and event['datogrunnlag'] == 'datofesta' and not event.get('tema_dome')
        if not confirmed or not event['fra'] or not event['til']:
            return False
        try:
            start = datetime.fromisoformat(event['dato']+'T'+event['fra'])
            end = datetime.fromisoformat(event['sluttdato']+'T'+event['til'])
        except ValueError:
            return False
        return start.date().isoformat() >= today and end > start

    def event_schema(self, event, group):
        """Berre godkjende, framtidige arrangement med stadfesta dato og tid."""
        if not self.live or not self.event_ready(event):
            return ''
        def at(day, time):
            return datetime.fromisoformat(day+'T'+time).replace(tzinfo=ZoneInfo('Europe/Oslo')).isoformat()
        data = {'@context':'https://schema.org','@type':'Event','name': group['namn']+(' – '+event['tema'] if event['tema'] else ''),'startDate':at(event['dato'],event['fra']),'endDate':at(event['sluttdato'],event['til']),'eventStatus':'https://schema.org/EventScheduled','eventAttendanceMode':'https://schema.org/OfflineEventAttendanceMode','location':{'@type':'Place','name':group['stad'],'address':{'@type':'PostalAddress','streetAddress':'Rosenkrantz’ gate 8','postalCode':'0159','addressLocality':'Oslo','addressCountry':'NO'}},'description':event['omtale'],'url':self.url('arrangement/'+event['id']),'organizer':{'@type':'Organization','name':'Leikarringen i BUL Oslo','url':self.base}}
        return '<script type="application/ld+json">'+json_script(data)+'</script>'

    def write_outputs(self, root=ROOT):
        dest=root/'redaksjon/seo/oversikt.json'
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(self.records,ensure_ascii=False,indent=2)+'\n')
        sitemap=root/'sitemap.xml'
        if not self.live:
            # Ikkje annonser demosider til Google. noindex i HTML gjeld framleis.
            sitemap.unlink(missing_ok=True)
            return
        urlset=ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
        for record in self.records:
            if record['robots'].startswith('index'):
                ET.SubElement(ET.SubElement(urlset,'url'),'loc').text=record['url']
        ET.ElementTree(urlset).write(sitemap,encoding='utf-8',xml_declaration=True)
