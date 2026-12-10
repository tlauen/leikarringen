"""Redaksjonsvisingar av dei same oppføringane som den offentlege prototypen."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json
from redaksjon_seo import seo_fields

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / 'innhald' / name).read_text())


class PageText(HTMLParser):
    """Hent overskrifter og avsnitt frå det publiserte hovudinnhaldet."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_main = False
        self.tag = None
        self.parts = []
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == 'main':
            self.in_main = True
        if self.in_main and tag in ('h1', 'h2', 'h3', 'p', 'figcaption', 'summary') and self.tag is None:
            self.tag = tag
            self.parts = []
        if self.tag and tag == 'br':
            self.parts.append('\n')

    def handle_data(self, data):
        if self.tag:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == self.tag:
            text = ''.join(self.parts).strip()
            if text:
                self.blocks.append((tag, text))
            self.tag = None
        if tag == 'main':
            self.in_main = False


def build_editor_content(page, field, disabled):
    def record(title, fields, public_url, note='', extra=''):
        return f'<details class="content-record"><summary>{escape(title)}</summary><div class="record-body"><p>{escape(note)}</p><p><a href="{escape(public_url, quote=True)}">Sjå på nettstaden ↗</a></p>{fields}{extra}<div class="actions">{disabled("Lagre endringar")}</div></div></details>'

    def collection(route, title, rows, intro):
        page(route, title, intro, f'<p class="status-note">{len(rows)} oppføringar · Same innhald som på nettstaden. Opne ei oppføring for å sjå redigeringsfelta. Endringar blir ikkje lagra i prototypen.</p>'+''.join(rows))

    docs = []
    for doc in load('dokument.json'):
        url = '../../medlemmar/dokument/'+Path(doc['fil']).stem+'/'
        fields = field('Tittel',doc['tittel'])+field('År',str(doc['ar']),'number')+field('Dokumenttype',doc['type'])+field('Kort omtale',doc['omtale'],'textarea')+field('Filnamn',doc['fil'])
        extra = f'<p><a href="../../dokument/{escape(doc["fil"],quote=True)}">Opne vedlagt PDF ↗</a></p>'
        docs.append(record(doc['tittel'],fields,url,'Dømedokument' if doc['dome'] else 'Publisert originaldokument',extra))
    collection('dokument','Medlemsdokument',docs,'Årsmøtepapir, referat og protokollar. Alle dokumenta er opne for alle.')

    loans=[]
    for item in load('utlan.json'):
        fields = ''.join(field(label,item[key],kind) for key,label,kind in [('namn','Namn','text'),('kategori','Kategori','text'),('omtale','Omtale','textarea'),('vilkar','Lånevilkår og framgangsmåte','textarea')])
        loans.append(record(item['namn'],fields,'../../utlan/','Dømeutstyr og dømevilkår – ikkje stadfesta inventar.'))
    collection('utlan','Utlån',loans,'Utstyr og lånevilkår frå den offentlege utlånsoversikta.')

    songs=[]
    for song in load('songdans.json'):
        fields=field('Songtittel',song['tittel'])+field('Songdanstekst',song['tekst'],'textarea','Songtekst er ikkje lagd inn for alle opptaka.')+field('Kjelde og merknader',song['omtale'],'textarea')+field('SoundCloud-lenkje',song['soundcloud'],'url')+field('Lokal lydfil',song['lydfil'])
        extra = f'<audio controls preload="none" src="../../{song["lydfil"]}"></audio>' if song['lydfil'] else f'<p><a href="{escape(song["soundcloud"],quote=True)}">Høyr opptaket på SoundCloud ↗</a></p>'
        songs.append(record(song['tittel'],fields,'../../songdans/#'+('domevise' if song['dome'] else 'opptak'),'Dømesong' if song['dome'] else 'Lydopptak frå songdansarkivet',extra))
    collection('songdans','Songdanstekst og lyd',songs,'Songtekstar og lydopptak frå songdanssida.')

    media=[]
    for item in load('arkiv.json'):
        fields=''.join(field(label,str(item.get(key,'')),kind) for key,label,kind in [('type','Type','text'),('tittel','Tittel','text'),('ar','År','number'),('lenkje','Kjeldelenkje','url'),('omtale','Omtale','textarea'),('kreditering','Kreditering','text')])
        extra=''
        if item.get('fil'):
            fields+=field('Biletfil',item['fil'])+field('Alternativ tekst',item['alt'])
            extra=f'<img class="thumb" src="../../{item["fil"]}" alt="{escape(item["alt"],quote=True)}">'
        media.append(record(item['tittel'],fields,'../../arkiv/',item['type'],extra))
    collection('arkiv','Film og bilete',media,'Filmar og bilete frå den offentlege arkivsida, med same lenkjer og kreditering.')

    contact=load('kontakt.json')
    board=[]
    for person in contact['styret']:
        fields=''.join(field(label,person[key],kind) for key,label,kind in [('verv','Verv','text'),('namn','Namn','text'),('epost','E-postadresse','email'),('ansvar','Ansvarsområde','text')])
        board.append(record(person['verv']+' · '+person['namn'],fields,'../../kontakt/','Døme-styre. Personane og adressene er oppdikta.'))
    page('kontakt','Styret og kontakt','Fellesadresse og dei same styremedlemmane som på kontaktsida.',f'<div class="box">{field("Felles e-postadresse",contact["epost"],"email")}{disabled("Lagre kontaktadresse")}</div><p class="status-note">{len(board)} styreoppføringar · Døme-styre</p>'+''.join(board))

    groups=[]
    for group in load('grupper.json'):
        fields=field('Namn',group['namn'])+field('Øvingstid / rytme',group['tid'])+field('Stad',group['stad'])+field('Presentasjon','\n\n'.join(group['avsnitt']),'textarea')+seo_fields('ovingar/'+group['id'])
        groups.append(record(group['namn'],fields,'../../ovingar/'+group['id']+'/','Dømetekst' if group['dome'] else 'Presentasjon frå nettsida'))
    collection('grupper','Grupper',groups,'Alle undergruppene, inkludert månadlege aktivitetar og det moglege spelemannslaget.')

    # These pages contain layout in the public builder. Read their generated text
    # so the editorial preview cannot silently drift from the published copy.
    pages=[]
    for route,title in [('', 'Framsida'),('om','Om oss'),('gammaldans','Gammaldans i Oslo'),('bli-med','Bli med'),('medlemsfordelar','Medlemsfordelar'),('medlemmar','For medlemmar'),('utlan','Utlån'),('arkiv','Film og bilete'),('songdans','Songdans'),('kontakt','Kontakt')]:
        source=ROOT/route/'index.html'
        if not source.exists():
            raise RuntimeError('Bygg den offentlege nettsida først: python3 verktoy/bygg.py')
        parser=PageText()
        parser.feed(source.read_text())
        fields=''.join(field('Overskrift' if tag.startswith('h') else 'Spørsmål / detaljoverskrift' if tag=='summary' else 'Tekst',text,'text' if tag.startswith('h') or tag=='summary' else 'textarea') for tag,text in parser.blocks)
        fields += seo_fields(route)
        pages.append(record(title,fields,'../../'+(route+'/' if route else ''),'Tekstfelta viser den bygde nettsida. Samlingar som grupper, dokument og songar har eigne oppføringar i menyen.'))
    collection('sider','Sider',pages,'Overskrifter og tekstar slik dei står på den offentlege nettsida.')
