"""Innhaldssider for prototypen. Kjeldeinnhald og døme er merkte kvar for seg."""
from pathlib import Path
from html import escape
import json
from kalender import filters, event_list, source_notes

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / 'innhald' / name).read_text())


def paragraphs(texts):
    return ''.join(f'<p>{escape(text)}</p>' for text in texts)


def build_content(write_page, photo, penpot_text):
    groups = load('grupper.json')
    docs = load('dokument.json')
    loans = load('utlan.json')
    presentations = ''
    for group in groups:
        slug, name = group['id'], group['namn']
        badge = '<span class="content-label">Dømetekst</span>' if group['dome'] else ''
        presentations += f'''<article class="group-presentation" id="{slug}"><div><h3>{name}</h3><p class="group-time">{escape(group['tid'])}</p>{badge}</div><div>{paragraphs(group['avsnitt'])}<a href="@@ovingar/{slug}/">Om gruppa og øvingane →</a></div></article>'''
        intro = paragraphs(group['avsnitt'])
        if slug == 'folkedans-for-alle':
            intro = '<p>' + penpot_text('leikarring_forklaring').split('</p><p>')[0] + '</p>' + intro
        calendar = ''
        if slug != 'kjellarstova-spelemannslag':
            calendar = f'<section><h2>Hausten 2026</h2>{filters(slug)}{event_list(slug)}{source_notes()}</section>'
        else:
            calendar = '<section><h2>Eit mogleg nytt tilbod</h2><p>Det er ikkje oppretta arrangement for denne gruppa. Presentasjonen viser korleis eit nytt tilbod kan få plass på nettsida.</p><a class="button" href="@@kontakt/">Meld interesse</a></section>'
        write_page('ovingar/' + slug, name, f'''<a class="back" href="@@om/#gruppene">← Alle gruppene</a><p class="eyebrow">Gruppene våre</p><h1>{name}</h1><p class="lead">{escape(group['tid'])}</p>{badge}<div class="two-columns"><div>{intro}</div><aside class="panel"><h2>Før du kjem</h2><p><strong>Stad:</strong> {escape(group['stad'])}</p><p><a href="@@bli-med/#finn-fram">Kart og vegvising →</a></p><p><a href="@@bli-med/">Prisar og innmelding →</a></p><p><a href="@@kontakt/">Kontakt oss →</a></p></aside></div>{calendar}''')

    write_page('om', 'Om oss', f'''<p class="eyebrow">Om oss</p><h1>Kva er ein leikarring?</h1><p class="lead">Eit fellesskap for dans, song, musikk og tradisjonar.</p><div class="two-columns"><div><p>Ein leikarring er ei gruppe som møtest for å danse folkedans. Hos oss kan du lære og danse saman med andre, anten du er ny eller har dansa lenge.</p><p>Me dansar runddans, turdansar, bygdedans og songdans, og 1900-talsdansar som swing og tango. Dansekveldar, framsyningar og kappleikar er òg ein del av lagslivet.</p><p>Leikarringen er eit særlag i Bondeungdomslaget i Oslo. Me held til i Rosenkrantz’ gate 8, midt i Oslo sentrum.</p><a href="@@bli-med/">Bli med i ringen →</a></div>{photo()}</div><section id="gruppene"><h2>Finn di gruppe</h2><p>Frå dei første dansestega til fordjuping i ein tradisjon – me har fleire måtar å vere med på.</p>{presentations}</section><details class="calendar-sources"><summary>Om tekstane</summary><p>Presentasjonane er bygde på den gamle nettsida og semesterplanen. Utkast utan ei utfyllande kjeldeskildring er merkte «Dømetekst».</p><ul><li>BULder og brak: eiga gruppeside.</li><li>Songdans: songdanssida og omtale av aktiviteten i laget.</li><li>Open sal, øvingstider og aldersgrupper: semesterplanen.</li><li>Søndansen: omtalen av kontradans og balldans på «Om oss».</li><li>Finnskogpolslaget og Kjellarstova Spelemannslag: dømetekstar til prototypen.</li></ul></details>''')

    doc_sections = ''
    for year in sorted({d['ar'] for d in docs}, reverse=True):
        entries = ''
        for doc in [d for d in docs if d['ar'] == year]:
            slug = Path(doc['fil']).stem
            size = round((ROOT / 'dokument' / doc['fil']).stat().st_size / 1024)
            badge = '<span class="content-label">Dømedokument</span>' if doc['dome'] else '<span class="document-type">Publisert dokument</span>'
            entries += f'''<li>{badge}<h3><a href="@@medlemmar/dokument/{slug}/">{doc['tittel']}</a></h3><p>{doc['omtale']}</p><div class="document-actions"><a href="@@medlemmar/dokument/{slug}/">Les dokumentet →</a><a href="@@dokument/{doc['fil']}" download>Last ned PDF · {size} kB ↓</a></div></li>'''
            provenance = '<p class="notice"><strong>Dømedokument.</strong> Dette dokumentet er oppdikta for prototypen og inneheld ingen verkelege vedtak.</p>' if doc['dome'] else '<p class="muted">Originaldokument frå det publiserte årsmøtematerialet. Fila er kopiert uendra til dokumentarkivet.</p>'
            write_page('medlemmar/dokument/' + slug, doc['tittel'], f'''<a class="back" href="@@medlemmar/">← Dokumentoversikta</a><p class="eyebrow">{year} · {doc['type']}</p><h1>{doc['tittel']}</h1><p class="lead">{doc['omtale']}</p>{provenance}<div class="actions"><a class="button" href="@@dokument/{doc['fil']}" download>Last ned PDF ↓</a><a class="button secondary" href="@@dokument/{doc['fil']}">Opne PDF i eiga fane ↗</a></div><object class="document-preview" data="@@dokument/{doc['fil']}" type="application/pdf" aria-label="{escape(doc['tittel'],quote=True)}"><p><a href="@@dokument/{doc['fil']}">Opne dokumentet som PDF</a></p></object>''')
        doc_sections += f'<section data-document-year="{year}"><h2>{year}</h2><ul class="document-list">{entries}</ul></section>'
    write_page('medlemmar', 'For medlemmar', f'''<p class="eyebrow">For medlemmar</p><h1>{penpot_text('medlemmar_overskrift')}</h1><p class="lead">Årsmøtepapir, protokollar og referat. Dokumenta er opne for alle.</p><div class="section-links"><a href="#dokument">Årsmøte og dokument ↓</a><a href="@@utlan/">Utlånsoversikta →</a><a href="@@medlemsfordelar/">Medlemsfordelar →</a></div><section id="dokument"><h2>Årsmøte og dokument</h2><p>Årsmøtet vel styret og legg føringar for aktiviteten i laget. Her kan du lese sakspapir, arbeidsplanar og møteprotokollar.</p><div class="filters"><label>År<select aria-label="År" data-document-filter><option value="alle">Alle år</option><option>2026</option><option>2025</option></select></label></div></section>{doc_sections}''')

    loan_entries = ''
    for item in loans:
        loan_entries += f'''<article class="loan-entry"><div><span class="content-label">Dømeutstyr</span><h2>{item['namn']}</h2><p class="muted">{item['kategori']}</p></div><div><p>{item['omtale']}</p><details><summary>Vilkår for lån</summary><p>{item['vilkar']}</p></details><a href="@@kontakt/">Spør om å låne →</a></div></article>'''
    write_page('utlan', 'Utlån', f'''<p class="eyebrow">For medlemmar · Utlån</p><h1>Det me kan dele.</h1><p class="lead">Finn utstyr, les vilkåra og avtal lån med laget.</p><p class="notice">Utstyret og lånevilkåra nedanfor er døme til prototypen, ikkje ei stadfesta inventarliste.</p><ol class="borrowing-steps"><li><strong>Finn det du treng.</strong> Les omtalen og vilkåra.</li><li><strong>Avtal lånet.</strong> Oppgi dato, bruk og korleis du kan kontaktast.</li><li><strong>Hent og lever.</strong> Avtal tid og stad, og lever alt tilbake samla.</li></ol>{loan_entries}''')

    film = '''<article class="film-entry"><p class="eyebrow">Turdans · 2022</p><h2>Rugen frå Søgne</h2><p>Leikarringen dansar Rugen frå Søgne. Film: Thor Hauknes, Kulturfotografen AS.</p><div class="media-player" data-provider="youtube" data-media="fYCDx91giEE"><button class="button" data-load-media>Spel av film frå YouTube</button></div></article>'''
    gallery = ''.join(f'''<figure><a href="{url}"><img src="@@assets/{file}" alt="{alt}" loading="lazy" width="640" height="427"></a><figcaption>{caption} · Leikarringen sitt Flickr-arkiv</figcaption></figure>''' for file, alt, caption, url in [
        ('leikfest-2025.jpg', 'Dansarar løftar armane i ein stor ring', 'Leikfest 2025', 'https://www.flickr.com/photos/leikarringen/54901411698/'),
        ('bilete/leikfest-musikk.jpg', 'Ein spelemann spelar medan eit par dansar i salen', 'Musikk og dans på Leikfest 2025', 'https://www.flickr.com/photos/leikarringen/54901179426/'),
        ('bilete/leikfest-ring.jpg', 'Dansarar samla i ein ring i teatersalen', 'Ringen på Leikfest 2025', 'https://www.flickr.com/photos/leikarringen/54901411703/'),
    ])
    write_page('arkiv', 'Film og bilete', f'''<p class="eyebrow">Arkiv</p><h1>Dansen lever vidare.</h1><p class="lead">Film, bilete og songar frå Leikarringen.</p><div class="section-links"><a href="#film">Film ↓</a><a href="#bilete">Bilete ↓</a><a href="@@songdans/">Songtekst og lyd →</a></div><section id="film">{film}<p class="muted">Filmen blir lasta frå YouTube når du trykkjer på spel av.</p></section><section id="bilete"><h2>Leikfest 2025</h2><div class="photo-gallery">{gallery}</div><p><a href="https://www.flickr.com/photos/leikarringen/">Sjå fleire album på Flickr ↗</a></p></section>''')

    recordings = [
        ('Bind deg ein blomekrans', 'bind-deg-ein-blomekrans'), ('Lars Lenkelifot', 'lars-lenkelifot'),
        ('Nøringen', 'noringen'), ('E gjekk me opp til sæterli', 'e-gjekk-me-opp-te-saeterli'),
        ('E tenkjer så tidt', 'e-tenkjer-sa-tidt'),
    ]
    tracks = ''.join(f'''<article class="song-recording" data-song-search="{escape(name.lower())}"><h3>{name}</h3><div class="media-player" data-provider="soundcloud" data-media="https://soundcloud.com/tlauen/{slug}"><button class="button secondary" data-load-media>Høyr {name}</button></div></article>''' for name, slug in recordings)
    write_page('songdans', 'Songtekst og lyd', f'''<p class="eyebrow">Songdans</p><h1>Syng og dans saman.</h1><p class="lead">Songdansen har ein eigen plass i Leikarringen – på øving, på 17. mai og på leikfestar og stordanskveldar.</p><div class="section-links"><a href="#domevise">Les tekst og høyr melodi ↓</a><a href="#opptak">Lydarkivet ↓</a><a href="@@ovingar/songdansgruppa/">Om Songdansgruppa →</a></div><section id="domevise" class="song-reading"><div><span class="content-label">Dømesong</span><h2>Kom inn i ringen</h2><p>Ny dømetekst og ein enkel instrumentalmelodi laga til prototypen. Dette er ikkje ein tradisjonell song eller eit opptak av Leikarringen.</p><audio controls preload="none" src="@@assets/lyd/domemelodi.wav">Nettlesaren din kan ikkje spele av lyd. <a href="@@assets/lyd/domemelodi.wav">Last ned melodien</a>.</audio></div><div class="song-verses"><p>Kom inn i ringen, gje handa di hit,<br>me finn oss ein rytme og følgjer eit steg.<br>Her er det plass til ein dansar til,<br>og ringen blir større når du blir med.</p><p>Syng over golvet, lat tonen gå,<br>frå hand og til hand gjennom heile vår ring.<br>Me lærer i lag og me prøver på nytt,<br>så finn me vår dans og vår song i lag.</p></div></section><section id="opptak"><h2>Lyd frå songdansarkivet</h2><p>Desse opptaka er henta frå songdanssida til Leikarringen. Spelarane blir lasta frå SoundCloud når du vel eit opptak.</p><label class="song-search">Finn eit opptak<input type="search" placeholder="Søk etter songtittel …" data-song-filter></label><div class="recording-list">{tracks}</div><p data-song-empty hidden>Ingen opptak passar med søket.</p></section>''')

    board = [('Leiar','Kari Dømesen','Overordna spørsmål om laget','leiar@example.invalid'),('Nestleiar','Ola Eksempel','Øvingar og aktivitet','nestleiar@example.invalid'),('Kasserar','Ingrid Dømesen','Medlemskap og kontingent','kasserar@example.invalid'),('Styremedlem','Per Eksempel','Arrangement og dugnad','styret@example.invalid'),('Styremedlem','Liv Dømesen','Informasjon og arkiv','informasjon@example.invalid'),('Varamedlem','Jon Eksempel','Vara for styret','vara@example.invalid')]
    cards = ''.join(f'<article class="board-person"><p class="eyebrow">{role}</p><h3>{name}</h3><p>{responsibility}</p><p class="demo-email">{email}</p></article>' for role,name,responsibility,email in board)
    write_page('kontakt', 'Kontakt', f'''<p class="eyebrow">Kontakt</p><h1>Ta kontakt med oss.</h1><p class="lead">Spørsmål om ei øving, medlemskap eller noko du vil bidra med?</p><div class="contact-real"><div><h2>Skriv til Leikarringen</h2><p>Fortel gjerne kva gruppe eller aktivitet det gjeld.</p></div><a class="button" href="mailto:leikarringen@bul.no">leikarringen@bul.no</a></div><section><h2>Styret</h2><p class="notice"><strong>Døme-styre.</strong> Namna, ansvarsområda og adressene nedanfor er oppdikta for å vise utforminga. Bruk fellesadressa over for verkelege førespurnader.</p><div class="board-grid">{cards}</div></section><section><h2>Her finn du oss</h2><p>Rosenkrantz’ gate 8, 0159 Oslo.</p><a href="@@bli-med/#finn-fram">Kart og kollektivtransport →</a></section>''')
