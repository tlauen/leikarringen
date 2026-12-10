"""SEO-felt med faktisk metadata og ei praktisk redaksjonell rettleiing."""
from functools import lru_cache
from html import escape
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def records():
    return json.loads((ROOT/'redaksjon/seo/oversikt.json').read_text())


def seo_fields(route):
    item=next((item for item in records() if item['route']==route),None)
    if item is None:
        return ''
    return f'''<div class="seo-editor" data-seo-editor><h3>Vising i søk</h3><label class="field">Søketittel<input data-seo-title value="{escape(item['tittel'],quote=True)}"><span class="field-help" data-seo-title-count></span></label><label class="field">Søkeskildring<textarea data-seo-description>{escape(item['skildring'])}</textarea><span class="field-help" data-seo-description-count></span></label><div class="search-preview" aria-label="Døme på søkeresultat"><p class="search-url">{escape(item['url'])}</p><p class="search-title" data-search-title>{escape(item['tittel'])}</p><p data-search-description>{escape(item['skildring'])}</p></div><p class="field-help">Førehandsvising av tekst, utan lagring. Google kan velje ein annan tittel og tekst. Dette er ikkje ei rangering eller ein garanti for vising.</p></div>'''


def build_seo_page(page):
    items=records()
    configs=json.loads((ROOT/'innhald/seo.json').read_text())
    noindex=sum(item['robots'].startswith('noindex') for item in items)
    cards=''
    for item in items:
        name=item['route'] or 'Framsida'
        if item['route'].startswith('arrangement/'):
            edit_link = f'<a href="../ovingar/{escape(item["route"].split("/",1)[1],quote=True)}/">Rediger øvinga →</a>'
        elif item['route'].startswith('ovingar/'):
            edit_link = '<a href="../grupper/">Sjå grupperedigering →</a>'
        elif item['route'].startswith('medlemmar/dokument/'):
            edit_link = '<a href="../dokument/">Sjå dokumentredigering →</a>'
        else:
            edit_link = '<a href="../sider/">Sjå sideredigering →</a>'
        cards+=f'<details class="content-record" data-seo-record><summary>{escape(name)}</summary><div class="record-body"><p><a href="{escape(item["url"],quote=True)}">Sjå sida ↗</a> · <strong>{escape(item["robots"])}</strong></p><p>{edit_link}</p>{seo_fields(item["route"])}</div></details>'
    status='Prototypen er halden utanfor søk' if not configs['indeksering'] else 'Lanseringsmodus er aktiv – sjå status per side'
    body=f'''<div class="status-note"><strong>{status}</strong><p>{noindex} av {len(items)} offentlege sider har noindex. Redaksjonspanelet har alltid noindex. Ingen innstillingar på denne sida opnar for Google.</p></div>
<div class="section-links"><a href="#skriv">Skriv for nye dansarar ↓</a><a href="#semester">Nytt semester ↓</a><a href="#lansering">Før lansering ↓</a><a href="#metadata">Søketitlar og skildringar ↓</a></div>
<section id="skriv" class="box"><h2>Skriv for den som vil danse</h2><p>Start med kva de tilbyr, kven det passar for og kvar det skjer. Bruk vanlege ord og hald på nynorsken. Ikkje skriv ei liste med søkeord.</p><ul><li><strong>Framsida:</strong> folkedans i Oslo og Leikarringen som fellesskap.</li><li><strong>Grunnkurset:</strong> folkedanskurs og dansekurs for nybyrjarar i Oslo. Forklar nivå og kva ein lærer.</li><li><strong>Gammaldans:</strong> vals, polka og reinlender. Nemn gjerne at gammaldans òg blir skrive gammeldans. Bruk éi god side framfor kopiar med ulik stavemåte.</li><li><strong>Øvinga:</strong> den konkrete dansen, temaet, nivået og praktisk informasjon den aktuelle dagen.</li></ul><p>Ikkje lov valskurs dersom vals berre er eitt av fleire tema i ein variert semesterplan. «Kurs dans Oslo» er eit breitt søk; det viktigaste er å forklare kva de faktisk tilbyr.</p><p>Lenk frå presentasjonen til kalenderen, og frå øvinga til gruppa, prisane og vegvisinga. Svar på erfaring, partnar, pris og korleis ein blir med. Avklar med styret før de lovar at ein kan kome utan partnar eller påmelding.</p></section>
<section id="semester" class="box"><h2>Når de legg inn eit nytt semester</h2><ol><li><strong>Kontroller dato, klokkeslett og stad.</strong> Ta ut feriar og avlyste øvingar. Stadfest rom og adresse.</li><li><strong>Skriv eit konkret tema.</strong> Til dømes «Reinlender – grunnsteg og samdans» når det faktisk er innhaldet. Ikkje berre «Øving».</li><li><strong>Gi ein nyttig introduksjon.</strong> Kva lærer ein, kva nivå passar kvelden for, og treng ein særskild førebuing?</li><li><strong>Fyll inn stadfesta instruktør og musikar.</strong> Honorar, avtalar, styreansvar og interne kommentarar høyrer heime i arbeidsarket.</li><li><strong>Publiser datoar tidleg om de vil.</strong> Bruk gruppenamnet og skriv at tema kjem seinare. Ikkje dikt opp innhald. Fyll på og sjå over på nytt når programmet er klart.</li><li><strong>Les den offentlege øvingssida.</strong> Sjå både sjølve teksten og søketittel/skildring. Automatisk tekst er eit utgangspunkt.</li><li><strong>Behald adressa ved endringar.</strong> Oppdater dato og innhald på same øving i staden for å opprette ein kopi. Forklar avlysing tydeleg.</li><li><strong>Oppdater dei faste sidene.</strong> Framside, grunnkurs og kalender må vise rett semester. Eldre program skal vere tydeleg merkte som arkiv.</li></ol><h3>Døme på ei nyttig skildring</h3><p class="panel">Dømetekst: «Me øver på grunnsteg og samdans i reinlender. Kvelden passar for deg som vil repetere eller bli tryggare på dansen. Sjå øvingsinformasjonen for tidspunkt, stad og instruktør.»</p><p>Legg berre inn opplysningar de har stadfesta. Kvar øving har no si eiga side, lenkja frå kalenderen. Arrangementsmerking blir først brukt for godkjende, framtidige arrangement med stadfesta dato og klokkeslett, etter lansering. Det garanterer ikkje eit utvida søkeresultat.</p></section>
<section class="box"><h2>Titlar, skildringar og bilete</h2><p>Søketittelen bør seie kva sida handlar om, gjerne med Oslo der det er relevant. Søkeskildringa skal gi eit kort, konkret samandrag og ein grunn til å opne sida. Ikkje gjenta den same teksten på alle sider.</p><p>Om lag 50–65 teikn i tittelen og 140–160 i skildringa kan vere nyttige arbeidsmål. Dette er ikkje Google-grenser eller rangeringskrav; visinga varierer med skjerm, ord og søk.</p><p>Bruk ekte bilete frå aktivitetane, god kreditering og alternativ tekst som forklarer det biletet viser. Hald filene passe små. Ikkje fyll alternativ tekst med søkeord.</p></section>
<section id="lansering" class="box"><h2>Før me opnar for Google</h2><ul class="seo-checklist"><li>Vel endeleg nettadresse saman med BUL. Avtal kva gamle bul.no-sider som skal vidarekoplast permanent til nye sider.</li><li>Fjern eller ferdigstill dømetekstar, dømedatoar, døme-styre og ikkje stadfesta inventar. Kontroller prisar, kontakt og kursopplysningar.</li><li>Kontroller innhaldet side for side og godkjenn sidene som skal vere søkbare. Eit nytt semester krev òg redaksjonell kontroll av oppstart og feriar.</li><li>Set lanseringsadressa og aktiver indeksering ved ein eigen, avtalt lansering. Godkjende sider får då canonical til den endelege adressa og kjem med i automatisk sitemap.xml.</li><li>Behald noindex på redaksjonen og ikkje godkjende sider. Ikkje blokker prototypen i robots.txt slik at Google ikkje får lese noindex. noindex erstattar ikkje innlogging for interne data.</li><li>Kontroller mobilvising, lastetid, lenkjer, sidetitlar og strukturerte data. Test eit verkeleg arrangement i Google sitt verktøy.</li><li>Set opp Google Search Console, send inn nettstadskartet og kontroller representative sider. Oppdater lenkjer frå BUL og relevante lag. Avklar eventuell Google Maps-profil med BUL.</li></ul><p><strong>Etter lansering:</strong> Følg månadleg med på søk, visingar og klikk i Search Console. Sjå kva sider som hjelper folk å finne ei øving. Det finst ingen lovnad om førsteplass; juster innhald ut frå verkelege spørsmål og resultat.</p></section>
<section id="metadata"><h2>Slik ser metadataa ut no</h2><p>Desse felta kjem frå den same bygginga som nettsida. De kan prøve formuleringar og sjå dei i førehandsvisinga, men endringar blir ikkje lagra. Den opne prototypen har ingen knapp som fjernar noindex.</p><label class="field">Finn side<input type="search" data-seo-filter placeholder="Søk etter adresse eller tittel …"></label><p data-seo-count aria-live="polite">{len(items)} sider</p>{cards}</section>
<section class="box"><h2>Kjelder og vidare lesing</h2><ul><li><a href="https://developers.google.com/search/docs/fundamentals/seo-starter-guide">Google si SEO-rettleiing ↗</a></li><li><a href="https://developers.google.com/search/docs/appearance/structured-data/event">Arrangementsmerking ↗</a></li><li><a href="https://developers.google.com/search/docs/crawling-indexing/block-indexing">Slik verkar noindex ↗</a></li></ul></section>'''
    page('seo','SEO og synlegheit','Skriv nyttige tekstar no. Opne for søk når nettstaden er klar.',body)
