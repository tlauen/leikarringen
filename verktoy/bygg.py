"""Bygg den statiske førehandsvisinga. Køyr med python3 verktoy/bygg.py."""
from pathlib import Path
from html import escape
import json
import hashlib
from kalender import EVENTS, NAMES, filters, event_list, source_notes

ROOT = Path(__file__).resolve().parents[1]
PENPOT = json.loads((ROOT / 'innhald/penpot-tekstar.json').read_text())

def penpot_text(key):
    return escape(PENPOT[key]['tekst']).replace('\n\n', '</p><p>').replace('\n', '<br>')

BUL = 'https://www.bul.no/leikarringen/'
FLICKR = 'https://www.flickr.com/photos/leikarringen/'
PHOTO = FLICKR + '54901411698/'
GROUPS = [
    ('bulder-og-brak', 'BULder og brak', 'Tysdagar', '17:30–19:00', 'Halling for ungdom. Ta kontakt før du kjem på prøvetime.'),
    ('songdansgruppa', 'Songdansgruppa', 'Tysdagar', '18:00–19:30', 'I songdansen er det songen som gir musikken til dansen. Me syng og dansar saman.'),
    ('folkedans-for-alle', 'Folkedans for alle', 'Tysdagar', '19:30–21:30', 'Folkedans for nye og røynde dansarar. Temaet varierer gjennom semesteret.'),
    ('grunnkurs', 'Grunnkurs i folkedans', 'Onsdagar', '19:30–21:00', 'Ein inngang til folkedansen for deg som vil lære grunnlaget.'),
    ('open-sal', 'Open sal', 'Onsdagar', '20:00–22:00', 'Open sal for medlemmar som vil danse og øve.'),
]
NAV = [('ovingar/', 'Kalender'), ('om/', 'Om oss'), ('bli-med/', 'Bli med'), ('medlemmar/', 'For medlemmar'), ('arkiv/', 'Arkiv'), ('kontakt/', 'Kontakt')]


def asset_url(prefix, name):
    digest = hashlib.sha256((ROOT / 'assets' / name).read_bytes()).hexdigest()[:12]
    return f'{prefix}assets/{name}?v={digest}'

def write_page(route, title, content):
    depth = len(Path(route).parts) if route else 0
    prefix = '../' * depth or './'
    def nav():
        return ''.join(f'<a href="{prefix}{url}"' + (' class="nav-join"' if url == 'bli-med/' else '') + (' aria-current="page"' if route == url.rstrip('/') else '') + f'>{label}</a>' for url, label in NAV)
    html = f'''<!doctype html>
<html lang="nn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Leikarringen i BUL Oslo</title>
<meta name="description" content="Folkedans, songdans og danseglede i Leikarringen i BUL Oslo. Finn øvingstider og gruppa som passar for deg.">
<meta name="robots" content="noindex"><link rel="icon" href="{prefix}assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="{asset_url(prefix, "site.css")}"><script src="{asset_url(prefix, "site.js")}" defer></script></head>
<body><a class="skip" href="#innhald">Hopp til innhaldet</a>
<div class="bul"><div class="wrap"><a href="https://www.bul.no/">← Til BUL Oslo<span class="long"> / Bondeungdomslaget i Oslo</span></a></div></div>
<div class="preview"><div class="wrap">Førehandsvising av ny nettstad · <a href="{BUL}">Sjå den noverande nettsida</a></div></div>
<header class="site-header"><div class="wrap header-inner"><a class="brand" href="{prefix}"><img src="{prefix}assets/logo-header.svg" alt="" width="90" height="90">Leikarringen</a>
<nav class="desktop-nav" aria-label="Hovudmeny">{nav()}</nav><details class="menu"><summary aria-label="Opne eller lukk menyen"></summary><nav aria-label="Mobilmeny">{nav()}</nav></details></div></header>
<main id="innhald" class="wrap">{content.replace('@@', prefix)}</main>
<footer class="site-footer"><div class="wrap"><div class="footer-identity"><img src="{prefix}assets/logo-footer.svg" alt="Logo for Leikarringen i Bondeungdomslaget i Oslo" width="132" height="132"><div><h2>Leikarringen i BUL Oslo</h2><p>Eit særlag i Bondeungdomslaget i Oslo</p></div></div><div class="footer-links"><a href="{prefix}kontakt/">Kontakt styret</a><a href="https://www.bul.no/">bul.no ↗</a><a href="{FLICKR}">Flickr ↗</a><a href="{prefix}redaksjon/">Sjå redaksjonspanelet</a></div></div></footer></body></html>'''
    dest = ROOT / route / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html)


def schedule():
    return '<div class="schedule">' + ''.join(f'<a href="@@ovingar/{slug}/" data-group="{slug}"><span class="when">{day} {time}</span><strong>{name}</strong><span class="arrow" aria-hidden="true">→</span></a>' for slug, name, day, time, _ in GROUPS) + '</div>'


def photo():
    return f'<figure><img src="@@assets/leikfest-2025.jpg" alt="Dansarar held kvarandre i hendene i ein stor ring under Leikfest 2025" width="1024" height="683"><figcaption><a href="{PHOTO}">Leikfest 2025 · Leikarringen sitt Flickr-arkiv ↗</a></figcaption></figure>'


write_page('', 'Velkomen', f'''<section class="hero"><div><div class="hero-copy"><p class="eyebrow">Folkedans midt i Oslo</p><h1>Dans folkedans med oss!</h1><p class="lead">Me dansar, syng og lærer saman. Her er det plass til nye og røynde dansarar.</p></div><div class="actions"><a class="button" href="ovingar/">Finn ei øving</a><a class="button secondary" href="bli-med/">Ny hos oss?</a></div></div>{photo()}</section>
<section><h2>{penpot_text("framside_ovingar")}</h2><p class="muted">{penpot_text("semester")}</p>{schedule()}<div class="actions"><a class="button" href="ovingar/">Sjå kalenderen</a></div><p class="muted">Tidene er den faste vekeplanen. I kalenderen finn du haustprogrammet for 2026 med datoar, tema og merknader.</p></section>
<section class="columns"><div><h3><a href="medlemmar/">For medlemmar →</a></h3><p>Årsmøte, dokument og utlån.</p></div><div><h3><a href="medlemsfordelar/">Medlemsfordelar →</a></h3><p>Rabattar, kurs og opplevingar gjennom Noregs Ungdomslag.</p></div><div><h3><a href="arkiv/">Film og bilete →</a></h3><p>Opplev dansen og fellesskapet.</p></div></section>''')

write_page('ovingar', 'Kalender · Hausten 2026', f'''<p class="eyebrow">Kalender · semesterarkiv</p><h1>Hausten 2026</h1><p class="lead">{penpot_text("ovingar_innleiing")}</p><div class="notice">Dette er haustprogrammet for 2026. Finnskogpolslaget og Søndansen har <strong>dømedatoar</strong>. For dei andre gruppene skil me mellom publiserte datoar og datoar utleidde frå vekeplanen.</div>{filters()}{event_list()}{source_notes()}''')

for slug, name, day, time, description in GROUPS:
    group_intro = penpot_text("leikarring_forklaring").split("</p><p>")[0] if slug == "folkedans-for-alle" else escape(description)
    write_page('ovingar/' + slug, name, f'''<a class="back" href="@@ovingar/">← Alle øvingane</a><p class="eyebrow">Øvingar</p><h1>{name}</h1><p class="lead">{day} {time}</p><div class="two-columns"><section><h2>Kom og dans med oss</h2><p>{group_intro}</p><p>Vårsemesteret går frå januar til byrjinga av juni. Haustsemesteret går frå slutten av august til byrjinga av desember.</p><p><a href="@@ovingar/">Sjå heile haustprogrammet for 2026 →</a></p></section><aside class="panel"><h2>Før du kjem</h2><p><strong>Tid:</strong> {day.lower()} {time}</p><p><strong>Stad og datoar:</strong> Sjå semesterplanen hos BUL.</p><a class="button" href="@@bli-med/">Pris og innmelding</a></aside></div><section><h2>Hausten 2026</h2><p class="muted">Historisk semesterplan. Datoar merkte «Frå vekeplanen» må kontrollerast mot eventuelle endringar i Spond.</p>{filters(slug)}{event_list(slug)}{source_notes()}</section>''')

for slug, name, day in [('finnskogpolslaget', 'Finnskogpolslaget', 'onsdag'), ('sondansen', 'Søndansen', 'sundag')]:
    write_page('ovingar/' + slug, name, f'''<a class="back" href="@@ovingar/">← Kalenderen</a><p class="eyebrow">Månadlege øvingar</p><h1>{name}</h1><p class="lead">Éin {day} i månaden.</p><div class="notice">Datoane nedanfor er døme for å vise korleis ei månadleg øving kan sjå ut i kalenderen. Dei er ikkje historisk stadfesta. Klokkeslett er ikkje fastsette.</div>{filters(slug)}{event_list(slug)}''')

write_page('om', 'Om oss', f'''<p class="eyebrow">Om oss</p><h1>Kva er ein leikarring?</h1><p class="lead">Eit fellesskap for dans, song, musikk og tradisjonar.</p><div class="two-columns"><div><h2>Folkedans for fleire</h2><p>Ein leikarring er ei gruppe som møtest for å danse folkedans. Hos oss kan du lære og danse saman med andre, anten du er ny eller har dansa lenge.</p><p>Me dansar det meste av norsk folkedans: runddans (gammaldans), turdansar, bygdedans og songdans, men òg 1900-talsdansar som swing og tango.</p><p>Du treng ikkje melde ifrå før ei vanleg øving – det er berre å møte opp. Sjå kalenderen for tidspunkt.</p><p>I tillegg til øvingane arrangerer me dansekveldar og deltek på kappleik, mellom anna Oslokappleiken og Landskappleiken.</p><section><h2>Ein del av BUL Oslo</h2><p>Leikarringen er eit særlag i Bondeungdomslaget i Oslo. Medlemskap og innmelding høyrer til BUL.</p><a class="button secondary" href="https://www.bul.no/">Les om BUL Oslo ↗</a></section></div>{photo()}</div>''')

prices = json.loads((ROOT / 'innhald/prisar.json').read_text())
def price_cards(rows):
    cards = []
    for category, amount in rows:
        label = 'Honnør' if category.startswith('Honnør') else category
        note = 'På førespurnad' if category.startswith('Honnør') else 'Per kalenderår'
        cards.append(f'<div class="price-card"><h3>{escape(label)}</h3><p class="price-amount">{amount}<span> kr</span></p><p class="price-note">{note}</p></div>')
    return '<div class="price-cards">' + ''.join(cards) + '</div>'

reduced_prices = '<dl class="reduced-prices">' + ''.join(
    f'<div><dt>{escape(category)}</dt><dd>{amount}<span> kr</span></dd></div>'
    for category, amount in prices['etter_1_juli']
) + '</dl>'
location = '''<aside class="find-us" id="finn-fram" aria-labelledby="finn-fram-tittel"><p class="eyebrow">Her dansar me</p><h2 id="finn-fram-tittel">Rosenkrantz’ gate 8</h2><address>BUL Oslo · 0159 Oslo</address><p class="location-hint">Midt i sentrum, ved Bondeheimen og Kaffistova.</p><div class="location-links"><a href="https://www.google.com/maps/search/?api=1&amp;query=Rosenkrantz%27+gate+8%2C+Oslo">Opne i kart ↗</a><a href="https://ruter.no/">Finn reisa hos Ruter ↗</a></div><div class="travel-short"><p><strong>T-bane</strong> Stortinget eller Nationaltheatret</p><p><strong>Tog</strong> Nationaltheatret</p></div><details class="travel-details"><summary>Meir om å finne fram</summary><p>Frå stasjonen går du til Rosenkrantz’ gate 8. Kartlenkja viser adressa. Sjå informasjonen for øvinga di om kva sal de skal vere i.</p></details></aside>'''

write_page('bli-med', 'Bli med', f'''<div class="membership-welcome"><div class="membership-intro"><p class="eyebrow">Bli med</p><h1>Du er velkomen i ringen.</h1><p class="lead">Møt opp på ei øving i Rosenkrantz’ gate 8. Med medlemskap går du gratis på alle øvingane.</p><div class="actions"><a class="button" href="{escape(prices['innmelding'], quote=True)}">Meld deg inn ↗</a><a class="button secondary" href="#arsprisar">Sjå prisane ↓</a></div></div>{location}</div>
<section class="membership-prices" aria-labelledby="arsprisar"><div class="price-heading"><h2 id="arsprisar">Medlemskap</h2><p class="muted">Medlemskontingent per kalenderår</p></div>{price_cards(prices['arsprisar'])}<div class="included"><span aria-hidden="true">✓</span><p>Alle øvingane er inkluderte. Du kan òg bli med på andre aktivitetar gjennom året.</p></div></section>
<section class="reduced-price-band" aria-labelledby="haustprisar"><div><p class="eyebrow">For nye medlemmar</p><h2 id="haustprisar">Blir du med etter 1. juli?</h2><p>Då betaler du redusert kontingent for resten av året.</p></div>{reduced_prices}</section>
<section class="trial-price" aria-labelledby="provetittel"><div><h2 id="provetittel">Vil du prøve ei øving først?</h2><p>Du kan vere med utan å melde deg inn.</p></div><p class="trial-amount">{prices['utan_medlemskap']}<span> kr <small>/ øving</small></span></p></section>
<section class="two-columns membership-next"><div><h2>Slik melder du deg inn</h2><ol><li>Opne BUL sitt innmeldingsskjema og vel Leikarringen eller BULder, i tillegg til BUL Oslo.</li><li>Du får ein faktura når du melder deg inn. Medlemskapet følgjer kalenderåret og gjeld frå innmelding.</li></ol><a class="button" href="{escape(prices['innmelding'], quote=True)}">Gå til innmelding ↗</a></div><div><h2>Meir som følgjer med</h2><p>Rabattar, kurs og kulturopplevingar gjennom Noregs Ungdomslag.</p><p><a href="@@medlemsfordelar/">Sjå medlemsfordelane →</a></p><p>Spørsmål om medlemsavgift eller om å bli med? <a href="{prices['kjelde']}">Finn kontaktinformasjon hos BUL</a>.</p></div></section><p class="price-source muted">Prisar henta frå <a href="{prices['kjelde']}">Leikarringen si medlemsside hos BUL</a>, kontrollerte 10. desember 2026.</p>''')

write_page('medlemmar', 'For medlemmar', f'''<p class="eyebrow">For medlemmar</p><h1>{penpot_text("medlemmar_overskrift")}</h1><p class="lead">Årsmøte, dokument og det du kan låne av laget. Informasjonen er open for alle.</p><div class="two-columns"><section><h2>Årsmøte og dokument</h2><p>Her skal innkallingar, sakspapir, referat og protokollar samlast etter år.</p><a class="button secondary" href="{BUL}">Finn årsmøtestoff hos BUL ↗</a></section><section class="panel"><h2>Utlån</h2><p>Utstyr, vilkår og korleis du avtalar eit lån.</p><a href="@@utlan/">Sjå informasjon om utlån →</a></section></div>''')
write_page('utlan', 'Utlån', '''<a class="back" href="@@medlemmar/">← For medlemmar</a><p class="eyebrow">Utlån</p><h1>Lån av Leikarringen</h1><p class="lead">Oversikta er open for alle.</p><div class="panel"><h2>Utlånsoversikta kjem her</h2><p>Me må gå gjennom kva laget har til utlån og legge inn vilkår og kontaktperson før oversikta er klar.</p><p><a href="@@kontakt/">Finn kontaktinformasjon til laget →</a></p></div>''')
write_page('arkiv', 'Film og bilete', f'''<p class="eyebrow">Arkiv</p><h1>Dansen lever vidare.</h1><p class="lead">Film, bilete og songar frå Leikarringen.</p><div class="two-columns">{photo()}<div><section><h2>Bilete frå Leikarringen</h2><p>Dans, fest og fellesskap i biletarkivet vårt.</p><a class="button" href="{FLICKR}">Opne biletarkivet på Flickr ↗</a></section><section><h2>Film og songdans</h2><p>Filmoversikta og songdansarkivet er ikkje flytta til denne førehandsvisinga enno.</p><a href="@@songdans/">Les om songdans →</a></section></div></div>''')
write_page('songdans', 'Songdans', '''<p class="eyebrow">Songdans</p><h1>Når songen ber dansen.</h1><p class="lead">I songdansen er det stemmene våre som gir musikken. Me syng og dansar saman.</p><div class="two-columns"><div><h2>Songdansgruppa</h2><p>Me øver tysdagar kl. 18:00–19:30 i semesteret.</p><a class="button" href="@@ovingar/songdansgruppa/">Sjå øvingstidene</a></div><aside class="panel"><h2>Tekst og lyd</h2><p>Songdanstekstar og lydopptak frå SoundCloud skal samlast her. Arkivet er ikkje lagt inn i førehandsvisinga enno.</p></aside></div>''')
benefits = json.loads((ROOT / 'innhald/medlemsfordelar.json').read_text())
benefit_list = '<ul class="link-list">' + ''.join(
    f'<li><h2>{escape(name)}</h2><p>{escape(description)}</p><a href="{benefits["kjelde"]}/{slug}">Vilkår og framgangsmåte hos NU ↗</a></li>'
    for name, description, slug in benefits['fordelar']
) + '</ul>'
write_page('medlemsfordelar', 'Medlemsfordelar', f'''<p class="eyebrow">Medlemskap</p><h1>Meir å vere med på.</h1><p class="lead">Som medlem i Noregs Ungdomslag får du rabattar, kurs og kulturopplevingar. Her er fordelane NU tilbyr enkeltmedlemmar.</p><div class="panel"><h2>Slik brukar du fordelane</h2><p>Fleire avtalar krev gyldig medlemskort. Følg lenkja ved kvar fordel for vilkår og informasjon om bestilling.</p><a href="https://www.ungdomslag.no/ressursar/rettleiingar/medlemskort">Finn medlemskortet ditt ↗</a></div><section><h2>Fordelar for deg som medlem</h2>{benefit_list}</section><section><h2>Fordelar for laget</h2><p>NU har òg eigne avtalar og støtteordningar for lokallag.</p><a href="https://www.ungdomslag.no/fordeler-ved-lagsmedlemskap">Les om lagsfordelane hos NU ↗</a></section><section><p class="muted">Kjelde: <a href="{benefits["kjelde"]}">Noregs Ungdomslag</a>. Opplysningane er kontrollerte 10. desember 2026. Gjeldande vilkår finn du hos NU.</p><a class="button" href="@@bli-med/">Bli med i Leikarringen</a></section>''')
demo_board = [
    ('Leiar', 'Kari Dømesen', 'Overordna spørsmål om laget', 'leiar@example.invalid'),
    ('Nestleiar', 'Ola Eksempel', 'Øvingar og aktivitet', 'nestleiar@example.invalid'),
    ('Kasserar', 'Ingrid Dømesen', 'Medlemskap og kontingent', 'kasserar@example.invalid'),
    ('Styremedlem', 'Per Eksempel', 'Arrangement og dugnad', 'styret@example.invalid'),
    ('Styremedlem', 'Liv Dømesen', 'Informasjon og arkiv', 'informasjon@example.invalid'),
    ('Varamedlem', 'Jon Eksempel', 'Vara for styret', 'vara@example.invalid'),
]
board_cards = '<div class="board-grid">' + ''.join(
    f'<article class="board-person"><p class="eyebrow">{role}</p><h3>{name}</h3><p>{responsibility}</p><p class="demo-email">{email}</p></article>'
    for role, name, responsibility, email in demo_board
) + '</div>'
write_page('kontakt', 'Kontakt', f'''<p class="eyebrow">Kontakt</p><h1>Ta kontakt med oss.</h1><p class="lead">Spørsmål om øvingar, medlemskap eller laget?</p><div class="contact-real"><div><h2>Vil du kontakte Leikarringen?</h2><p>Bruk den oppdaterte kontaktinformasjonen på BUL si nettside.</p></div><a class="button" href="{BUL}blimedlem/">Kontakt Leikarringen hos BUL ↗</a></div><section aria-labelledby="styret-tittel"><h2 id="styret-tittel">Slik kan styret presenterast</h2><div class="notice"><strong>Døme-styre – ikkje det verkelege styret.</strong><br>Alle namn, ansvarsområde og e-postadresser nedanfor er oppdikta. Adressene kan ikkje brukast.</div>{board_cards}</section><section><h2>Her finn du oss</h2><p>BUL Oslo, Rosenkrantz’ gate 8, 0159 Oslo.</p><a href="@@bli-med/#finn-fram">Sjå vegvising og kollektivtransport →</a></section>''')
print('Bygde den offentlege førehandsvisinga.')
