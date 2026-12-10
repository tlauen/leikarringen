"""Bygg den statiske førehandsvisinga. Køyr med python3 verktoy/bygg.py."""
from pathlib import Path
from html import escape
import json
import hashlib
from kalender import EVENTS, NAMES, filters, event_list, source_notes, time_label
from bygg_innhald import build_content
from bygg_dansetilbod import build_dance_page
from seo import SiteSEO
from sporsmal import faq_section
from bygg_arrangement import build_event_pages

ROOT = Path(__file__).resolve().parents[1]
SEO = SiteSEO()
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

def write_page(route, title, content, *, description=None, approved=False):
    depth = len(Path(route).parts) if route else 0
    prefix = '../' * depth or './'
    def nav():
        return ''.join(f'<a href="{prefix}{url}"' + (' class="nav-join"' if url == 'bli-med/' else '') + (' aria-current="page"' if route == url.rstrip('/') else '') + f'>{label}</a>' for url, label in NAV)
    metadata = SEO.metadata(route, title, content, description=description, approved=approved or SEO.config["sider"].get(route, {}).get("godkjend", False))
    html = f'''<!doctype html>
<html lang="nn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{metadata}
<link rel="icon" href="{prefix}assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="{asset_url(prefix, "site.css")}"><script src="{asset_url(prefix, "site.js")}" defer></script></head>
<body><a class="skip" href="#innhald">Hopp til innhaldet</a>
<div class="bul"><div class="wrap"><a href="https://www.bul.no/">← Til BUL Oslo<span class="long"> / Bondeungdomslaget i Oslo</span></a></div></div>
<div class="preview"><div class="wrap">Prototype · Dømeinnhald er merkt på dei aktuelle sidene.</div></div>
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


write_page('', 'Velkomen', f'''<section class="hero"><div><div class="hero-copy"><p class="eyebrow">Folkedans midt i Oslo</p><h1>Dans folkedans med oss!</h1><p class="lead">Me dansar, syng og lærer saman i Oslo sentrum. Her er det plass til nye og røynde dansarar.</p></div><div class="actions"><a class="button" href="ovingar/">Finn ei øving</a><a class="button secondary" href="bli-med/">Ny hos oss?</a></div></div>{photo()}</section>
<section><h2>{penpot_text("framside_ovingar")}</h2><p class="muted">{penpot_text("semester")}</p>{schedule()}<div class="actions"><a class="button" href="ovingar/">Sjå kalenderen</a></div><p class="muted">Tidene er den faste vekeplanen. I kalenderen finn du haustprogrammet for 2026 med datoar, tema og merknader.</p></section>
<section><h2>Finn din veg inn i folkedansen</h2><p>Vil du lære å danse? <a href="ovingar/grunnkurs/">Les om grunnkurset i folkedans i Oslo</a>, eller bli kjend med <a href="gammaldans/">gammaldans, vals, polka og reinlender</a>.</p></section>
<section class="columns"><div><h3><a href="medlemmar/">For medlemmar →</a></h3><p>Årsmøte, dokument og utlån.</p></div><div><h3><a href="medlemsfordelar/">Medlemsfordelar →</a></h3><p>Rabattar, kurs og opplevingar gjennom Noregs Ungdomslag.</p></div><div><h3><a href="arkiv/">Film og bilete →</a></h3><p>Opplev dansen og fellesskapet.</p></div></section>''')

write_page('ovingar', 'Kalender · Hausten 2026', f'''<p class="eyebrow">Kalender · semesterarkiv</p><h1>Hausten 2026</h1><p class="lead">{penpot_text("ovingar_innleiing")}</p><div class="notice">Dette er haustprogrammet for 2026. Finnskogpolslaget og Søndansen har <strong>dømedatoar</strong>. For dei andre gruppene skil me mellom publiserte datoar og datoar utleidde frå vekeplanen. Tema og skildringar for andre grupper enn Folkedans for alle er døme.</div>{filters()}{event_list()}{source_notes()}''')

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
<section class="two-columns membership-next"><div><h2>Slik melder du deg inn</h2><ol><li>Opne BUL sitt innmeldingsskjema og vel Leikarringen eller BULder, i tillegg til BUL Oslo.</li><li>Du får ein faktura når du melder deg inn. Medlemskapet følgjer kalenderåret og gjeld frå innmelding.</li></ol><a class="button" href="{escape(prices['innmelding'], quote=True)}">Gå til innmelding ↗</a></div><div><h2>Meir som følgjer med</h2><p>Rabattar, kurs og kulturopplevingar gjennom Noregs Ungdomslag.</p><p><a href="@@medlemsfordelar/">Sjå medlemsfordelane →</a></p><p>Spørsmål om medlemsavgift eller om å bli med? <a href="@@kontakt/">Ta kontakt med oss</a>.</p></div></section>{faq_section("bli-med")}<p class="price-source muted">Prisar henta frå <a href="{prices['kjelde']}">Leikarringen si medlemsside hos BUL</a>, kontrollerte 10. desember 2026.</p>''')

benefits = json.loads((ROOT / 'innhald/medlemsfordelar.json').read_text())
benefit_list = '<ul class="link-list">' + ''.join(
    f'<li><h2>{escape(name)}</h2><p>{escape(description)}</p><a href="{benefits["kjelde"]}/{slug}">Vilkår og framgangsmåte hos NU ↗</a></li>'
    for name, description, slug in benefits['fordelar']
) + '</ul>'
write_page('medlemsfordelar', 'Medlemsfordelar', f'''<p class="eyebrow">Medlemskap</p><h1>Meir å vere med på.</h1><p class="lead">Som medlem i Noregs Ungdomslag får du rabattar, kurs og kulturopplevingar. Her er fordelane NU tilbyr enkeltmedlemmar.</p><div class="panel"><h2>Slik brukar du fordelane</h2><p>Fleire avtalar krev gyldig medlemskort. Følg lenkja ved kvar fordel for vilkår og informasjon om bestilling.</p><a href="https://www.ungdomslag.no/ressursar/rettleiingar/medlemskort">Finn medlemskortet ditt ↗</a></div><section><h2>Fordelar for deg som medlem</h2>{benefit_list}</section><section><h2>Fordelar for laget</h2><p>NU har òg eigne avtalar og støtteordningar for lokallag.</p><a href="https://www.ungdomslag.no/fordeler-ved-lagsmedlemskap">Les om lagsfordelane hos NU ↗</a></section><section><p class="muted">Kjelde: <a href="{benefits["kjelde"]}">Noregs Ungdomslag</a>. Opplysningane er kontrollerte 10. desember 2026. Gjeldande vilkår finn du hos NU.</p><a class="button" href="@@bli-med/">Bli med i Leikarringen</a></section>''')
build_content(write_page, photo, penpot_text)
build_dance_page(write_page)

build_event_pages(write_page, SEO)
SEO.write_outputs()
print('Bygde den offentlege førehandsvisinga.')
