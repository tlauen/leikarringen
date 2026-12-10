"""Statisk designvising. Ingen innlogging, database eller lagring."""
from pathlib import Path
from html import escape
import json
import hashlib
from kalender import SEMESTER, EVENTS, NAMES, date_label, time_label

ROOT = Path(__file__).resolve().parents[1]
NAV = [('','Oversikt'),('ovingar/','Øvingar og semester'),('grupper/','Grupper'),('sider/','Sider'),('prisar/','Prisar og innmelding'),('dokument/','Medlemsdokument'),('utlan/','Utlån'),('arkiv/','Film og bilete'),('songdans/','Songdans'),('kontakt/','Styret og kontakt')]
GROUPS = [('BULder og brak','Tysdag','17:30–19:00'),('Songdansgruppa','Tysdag','18:00–19:30'),('Folkedans for alle','Tysdag','19:30–21:30'),('Grunnkurs i folkedans','Onsdag','19:30–21:00'),('Open sal','Onsdag','20:00–22:00')]


def field(label, value='', kind='text', help_text=''):
    if kind == 'textarea':
        widget = f'<textarea>{escape(value)}</textarea>'
    elif kind == 'select':
        widget = '<select>' + ''.join(f'<option>{escape(x)}</option>' for x in value.split('|')) + '</select>'
    else:
        widget = f'<input type="{kind}" value="{escape(value, quote=True)}">'
    return f'<label class="field">{label}{widget}' + (f'<span class="field-help">{help_text}</span>' if help_text else '') + '</label>'


def disabled(label):
    return f'<button class="button" disabled title="Visingsskisse: ingen lagring eller publisering">{label}</button>'


def page(route, title, sub, body, active=None):
    depth = len(Path(route).parts) if route else 0
    prefix = '../' * depth or './'
    site = prefix + '../'
    current = active if active is not None else route + ('/' if route else '')
    links = ''.join(f'<a href="{prefix}{url}"' + (' aria-current="page"' if url == current else '') + f'>{label}</a>' for url,label in NAV)
    filter_script = ''
    if route == 'ovingar':
        version = hashlib.sha256((ROOT / 'assets/redaksjon-filter.js').read_bytes()).hexdigest()[:12]
        filter_script = f'<script src="{site}assets/redaksjon-filter.js?v={version}" defer></script>'
    html = f'''<!doctype html><html lang="nn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{escape(title)} · Redaksjon · Leikarringen</title><link rel="icon" href="{site}assets/logo.svg"><link rel="stylesheet" href="{site}assets/redaksjon.css?v={hashlib.sha256((ROOT / "assets/redaksjon.css").read_bytes()).hexdigest()[:12]}">{filter_script}</head><body><a class="skip" href="#innhald">Hopp til innhaldet</a><div class="admin-layout"><aside class="sidebar"><a class="admin-brand" href="{prefix}">Leikarringen</a><p class="eyebrow">Redaksjon · visingsskisse</p><nav aria-label="Redaksjon">{links}</nav><details class="admin-mobile-nav"><summary>Opne redaksjonsmenyen</summary><nav aria-label="Redaksjon på mobil">{links}</nav></details><a class="return" href="{site}">← Til nettstaden</a></aside><main class="admin-main" id="innhald"><div class="demo"><strong>Dette er ei visingsskisse utan lagring.</strong>Ingen innlogging. Du kan sjå skjermbileta og prøve skrivefelta, men ingenting blir lagra eller publisert. <a href="{site}">Til nettstaden →</a></div><header><h1>{title}</h1><p class="muted">{sub}</p></header>{body.replace('@@',prefix)}</main></div></body></html>'''
    dest=ROOT/'redaksjon'/route/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(html)


def steps(current):
    return '<ol class="steps">'+''.join(f'<li><a href="@@{url}"'+(' aria-current="step"' if i==current else '')+f'>{i}. {name}</a></li>' for i,url,name in [(1,'semester/','Periode og grupper'),(2,'datoar/','Datoar og unntak'),(3,'stadfest/','Sjå over')])+'</ol>'


page('', 'Velkomen til redaksjonen', 'Øvingar, innhald og arkiv på ein stad.', f'''<p class="sample">Hausten 2026 · importert semesterplan</p><div class="stats"><div class="stat"><strong>{len(NAMES)}</strong>grupper</div><div class="stat"><strong>{len(EVENTS)}</strong>oppføringar, inkludert to utan øving</div><div class="stat"><strong>10</strong>tydeleg merkte dømedatoar</div></div><div class="box"><h2>Haustprogrammet er lagt inn</h2><p>Folkedans for alle har datoar, tema og instruktørar frå BUL. Andre datoar følgjer vekeplanen, med kjende unntak. Finnskogpolslaget og Søndansen har dømedatoar.</p><a class="button" href="ovingar/">Sjå semesterlista →</a></div><div class="columns"><div><h2>Nytt semester</h2><p>Vel periode, grupper og rytme.</p><a href="semester/">Sjå semesteroppretting →</a></div><div><h2>Sider</h2><p>Rediger tekstinnhaldet.</p><a href="sider/">Sjå sideredigering →</a></div><div><h2>Dokument</h2><p>Årsmøtepapir og protokollar.</p><a href="dokument/">Sjå dokumentoversikta →</a></div></div>''')

optional_rows = ''.join(f'<div class="check-row"><input type="checkbox" id="mogleg-{slug}"><label for="mogleg-{slug}">{name}</label><span class="day">{day}</span><span class="time">Tid ikkje avklart</span><a class="rhythm-link" href="@@{slug}/">Éin gong i månaden · vel datoar →</a></div>' for slug,name,day in [('rytme-finnskog','Finnskogpolslaget','Onsdag'),('rytme-sondans','Søndansen','Sundag')])

rows=''.join(f'<div class="check-row"><input type="checkbox" id="gruppe-{i}" checked><label for="gruppe-{i}">{n}</label><span class="day">{d}</span><span class="time">{t}</span><a class="rhythm-link" href="@@rytme/">Kvar veke · endre rytme →</a></div>' for i,(n,d,t) in enumerate(GROUPS))
page('semester','Opprett eit semester','Opprett mange øvingar i éin operasjon.',steps(1)+f'''<p class="sample">Døme · Våren 2027 · ikkje publisert</p><div class="box"><h2>1. Vel perioden</h2><div class="field-grid">{field('Semesternamn','Våren 2027')}{field('Frå dato','2027-01-12','date')}{field('Til dato','2027-06-02','date')}</div><h2>2. Vel grupper og øvingsrytme</h2><p>Kvar gruppe kan ha sin eigen rytme. Dei fem vekentlege gruppene er valde i dette dømet.</p>{rows}<h3>Fleire grupper de vurderer å ta med</h3>{optional_rows}<div class="actions"><a class="button secondary" href="@@ny-gruppe/">+ Legg til ny gruppe</a></div><p class="field-help">Til dømes Kjellarstova Spelemannslag på torsdagar. Aktiviteten er ikkje stadfesta.</p></div><p>Stad og standardomtale blir henta frå gruppa. Kvar øving kan få eige tema og eiga skildring.</p><div class="toolbar"><a href="@@ovingar/">Avbryt</a><a class="button" href="@@datoar/">Sjå neste skjerm: datoar →</a></div>''',active='ovingar/')

date_rows=''.join(f'<tr><td>{d}</td><td>{n}</td><td>{t}</td><td><input type="checkbox" checked aria-label="Ta med {n} {d}"></td></tr>' for d,n,t in [('12. jan.',n,t) for n,_,t in GROUPS[:3]]+[('13. jan.',n,t) for n,_,t in GROUPS[3:]])
page('datoar','Vel kva datoar som skal vere med','Førehandsvising med faste eksempeldata.',steps(2)+f'''<p class="sample">Døme · 105 øvingar før unntak</p><div class="box"><h2>Ta ut feriar og fridagar</h2><div class="check"><input id="paske" type="checkbox" checked><label for="paske"><strong>Påskeferie: 23.–24. mars 2027</strong><br>5 øvingar tekne ut i dette dømet.</label></div><div class="field-grid">{field('Frå dato','2027-03-23','date')}{field('Til dato','2027-03-24','date')}{field('Grunn','Påskeferie')}</div>{disabled('+ Legg til unntaksperiode')}</div><div class="notice">Rytmen lagar eit forslag til datoar. Du skal kunne flytte, ta ut og legge til enkeltdatoar før du opprettar utkast. Manuelle endringar skal bli tekne vare på ved seinare serieendringar.</div><h2>Sjå over datoane</h2><p>Viser første veka i dømesemesteret. Datoane blir ikkje rekna om i denne skissa.</p><div class="table-scroll"><table><thead><tr><th>Dato</th><th>Gruppe</th><th>Tid</th><th>Med?</th></tr></thead><tbody>{date_rows}</tbody></table></div><div class="toolbar"><a class="button secondary" href="@@semester/">← Periode og grupper</a><a class="button" href="@@stadfest/">Sjå neste skjerm: oppsummering →</a></div>''',active='ovingar/')

page('stadfest','Sjå over semesteret','Siste steg før øvingane skal bli oppretta som utkast.',steps(3)+f'''<p class="sample">Faste eksempeldata</p><h2>Våren 2027</h2><p class="lead">12. januar–2. juni · 5 grupper · 100 øvingar</p><div class="box"><h2>Dette ville blitt oppretta</h2><ul><li>20 øvingar for kvar av dei fem gruppene.</li><li>Påskeferie 23.–24. mars er teken ut.</li><li>Kvar øving får dato, tid, stad og standardomtale frå gruppa.</li><li>Tema og særskild omtale kan fyllast inn etterpå.</li></ul></div><div class="check"><input id="utkast" type="checkbox" checked disabled><label for="utkast"><strong>Opprett som utkast</strong><br>Øvingane skal først bli synlege på nettstaden når redaksjonen publiserer.</label></div><p class="muted">I den ferdige løysinga skal eksisterande øvingar bli viste som konfliktar og ikkje dobla.</p><div class="toolbar"><a class="button secondary" href="@@datoar/">← Datoar og unntak</a>{disabled('Opprett 100 utkast')}</div><p><a href="@@ovingar/">Sjå korleis semesterlista vil sjå ut →</a></p>''',active='ovingar/')

event_rows = ''
for event in EVENTS:
    label = {'datofesta':'Frå semesterplanen','vekeplan':'Frå vekeplanen','dome':'Dømedato'}[event['datogrunnlag']]
    if event['status'] == 'ingen_oving':
        label = 'Inga øving'
    name = NAMES[event['gruppe']]
    event_rows += f'''<tr data-editor-group="{event['gruppe']}"><td><a href="@@ovingar/{event['id']}/">{date_label(event)}</a><br><small>{time_label(event)}</small></td><td>{name}</td><td><input aria-label="Tema {name} {event['dato']}" value="{escape(event['tema'],quote=True)}"></td><td><input aria-label="Instruktør {name} {event['dato']}" value="{escape(event['instruktor'],quote=True)}"></td><td><textarea class="editor-description" rows="2" aria-label="Skildring {name} {event['dato']}" placeholder="Legg til utdjupande informasjon …">{escape(event['omtale'])}</textarea></td></tr>'''
    editor = f'''<a class="back" href="@@ovingar/">← Semesterlista</a><div class="status-note">{label}. Hausten 2026 er eit historisk semester. Endringar i denne skissa blir ikkje lagra.</div><div class="box">{field('Gruppe',name)}{field('Tema',event['tema'])}{field('Instruktør',event['instruktor'])}<div class="field-grid">{field('Frå dato',event['dato'],'date')}{field('Til dato',event['sluttdato'],'date')}{field('Status','Inga øving|Planlagt' if event['status']=='ingen_oving' else 'Døme|Planlagt' if event['status']=='dome' else 'Planlagt|Inga øving','select')}</div><div class="field-grid">{field('Frå klokka',event['fra'] or '', 'time')}{field('Til klokka',event['til'] or '', 'time')}</div>{field('Skildring',event['omtale'],'textarea')}<p class="field-help">Tomme tidsfelt betyr at klokkeslett ikkje er fastsette.</p></div>{disabled('Lagre endringar')}'''
    page('ovingar/'+event['id'],name,date_label(event)+' 2026',editor,active='ovingar/')
group_options = ''.join(f'<option value="{slug}">{name}</option>' for slug, name in NAMES.items())
page('ovingar','Hausten 2026','Semesterdata frå BUL og vekeplanen, med eigne dømedatoar for dei månadlege gruppene.',f'''<div class="toolbar"><a class="button" href="@@semester/">+ Opprett semester</a><a href="@@../ovingar/">Sjå den offentlege kalenderen ↗</a></div><div class="notice">Semesteret har {len(EVENTS)} oppføringar. To er merkte «Inga øving», og ti er dømedatoar. Trykk på datoen for å sjå ei øving. Skrivefelt kan prøvast, men ingenting blir lagra.</div><div class="filters"><label>Gruppe<select aria-label="Gruppe" data-editor-group-filter><option value="alle">Alle grupper</option>{group_options}</select></label></div><p class="muted" data-editor-count aria-live="polite">Viser {len(EVENTS)} av {len(EVENTS)} oppføringar</p><div class="table-scroll"><table><thead><tr><th>Dato / tid</th><th>Gruppe</th><th>Tema</th><th>Instruktør</th><th>Skildring</th></tr></thead><tbody>{event_rows}</tbody></table></div><div class="toolbar">{disabled('Lagre endringar')}{disabled('Sjå over og publiser')}</div>''')

page('oving','Rediger øving','Folkedans for alle · 12. januar 2027 · eksempeldata · utkast.',f'''<a class="back" href="@@ovingar/">← Semesterlista</a><div class="box">{field('Gruppe','Folkedans for alle|Grunnkurs i folkedans|BULder og brak|Songdansgruppa|Open sal','select')}{field('Tema','Runddans')}<div class="field-grid">{field('Dato','2027-01-12','date')}{field('Frå klokka','19:30','time')}{field('Til klokka','21:30','time')}</div>{field('Stad','','text','Øvingsstad blir vald av redaksjonen.')}{field('Omtale','Øv på grunnsteg. Tema og omtale er eksempeldata.','textarea')}</div><fieldset><legend>Kva øvingar skal endringa gjelde for?</legend><label class="choice"><input type="radio" name="omfang" checked>Berre denne øvinga</label><label class="choice"><input type="radio" name="omfang">Denne og seinare øvingar</label><label class="choice"><input type="radio" name="omfang">Heile serien</label></fieldset><div class="toolbar"><a class="button secondary" href="@@avlys/">Sjå avlysingsskissa</a>{disabled('Lagre utkast')}</div>''',active='ovingar/')

page('avlys','Avlys ei øving','Døme: Folkedans for alle · 12. januar 2027.',f'''<a class="back" href="@@oving/">← Tilbake til øvinga</a><div class="box"><h2>Gi dansarane ei forklaring</h2>{field('Grunn til avlysing','','textarea','Forklaringa skal bli synleg saman med datoen i semesterplanen.')}<fieldset><legend>Kva gjeld avlysinga?</legend><label class="choice"><input type="radio" name="omfang" checked>Berre denne øvinga</label><label class="choice"><input type="radio" name="omfang">Denne og seinare øvingar</label></fieldset><p>Datoen skal bli ståande i oversikta med status «Avlyst».</p>{disabled('Stadfest avlysing')}</div>''',active='ovingar/')

possible_groups = '<li><a href="@@rytme-finnskog/">Finnskogpolslaget →</a><small>Éin onsdag i månaden · datoar og klokkeslett må veljast</small></li><li><a href="@@rytme-sondans/">Søndansen →</a><small>Éin sundag i månaden · datoar og klokkeslett må veljast</small></li>'
group_list=''.join(f'<li><a href="@@ny-gruppe/">{n} →</a><small>{d} {t}</small></li>' for n,d,t in GROUPS)
page('grupper','Grupper','Faste tider og standardinformasjon blir brukte når semesteret blir oppretta.',f'<a class="button" href="@@ny-gruppe/">+ Ny gruppe</a><ul class="record-list">{group_list}</ul><h2>Moglege tillegg</h2><ul class="record-list">{possible_groups}</ul>')
page('ny-gruppe','Ny gruppe','Døme på korleis ein ny aktivitet kan leggjast til.',f'''<div class="box">{field('Namn','Kjellarstova Spelemannslag')}{field('Omtale','','textarea')}<div class="field-grid">{field('Vekedag','Torsdag|Måndag|Tysdag|Onsdag|Fredag|Laurdag|Sundag','select')}{field('Frå klokka','','time')}{field('Til klokka','','time')}</div>{field('Fast øvingsstad')}{field('Kontakt')}{field('Status','Utkast|Aktiv|Sett på pause','select')}<p class="field-help">Dette er eit døme på ei mogleg framtidig gruppe. Tidspunkt er ikkje avklart.</p>{disabled('Lagre gruppe')}</div>''',active='grupper/')

page('sider','Sider','Rediger innhaldet med vanleg tekst og tydelege felt.',f'''<div class="box">{field('Vel side','Om oss|Bli med|Medlemsfordelar|For medlemmar|Kontakt','select')}{field('Tittel','Kva er ein leikarring?')}<p><strong>Tekst</strong></p><div class="editor-tools" aria-label="Vising av formateringsverktøy">Feit Kursiv Overskrift Lenke Punktliste</div>{field('Sideinnhald','Ein leikarring er ei gruppe som møtest for å danse folkedans. Hos oss kan du lære og danse saman med andre, anten du er ny eller har dansa lenge.','textarea')}<div class="actions">{disabled('+ Bilete eller vedlegg')}{disabled('Førehandsvis endringar')}</div></div><div class="toolbar">{disabled('Lagre utkast')}{disabled('Sjå over og publiser')}</div>''')
prices = json.loads((ROOT / 'innhald/prisar.json').read_text())
annual_fields = ''.join(field(category+' · kroner', str(amount), 'number') for category, amount in prices['arsprisar'])
autumn_fields = ''.join(field(category+' · kroner', str(amount), 'number') for category, amount in prices['etter_1_juli'])
page('prisar', 'Prisar og innmelding', 'Gjeldande opplysningar frå Leikarringen si medlemsside hos BUL.', f'''<div class="box"><h2>Medlemskap per kalenderår</h2><div class="field-grid">{annual_fields}</div></div><div class="box"><h2>Nye medlemmar etter 1. juli</h2><p>Redusert kontingent for resten av inneverande år.</p><div class="field-grid">{autumn_fields}</div></div><div class="box"><h2>Øving utan medlemskap</h2>{field('Pris i kroner', str(prices['utan_medlemskap']), 'number')}<p>Medlemmar går gratis på alle øvingar.</p></div><div class="box"><h2>Innmelding</h2>{field('Innmeldingslenkje', prices['innmelding'], 'url')}<p><a href="{prices['kjelde']}">Kjelde: Leikarringen si medlemsside hos BUL ↗</a></p><p class="field-help">Kontrollert 10. desember 2026. Prisar og innmeldingslenkje blir henta frå same innhaldsfil som den offentlege sida. Endringar i denne skissa blir ikkje lagra.</p></div>{disabled('Lagre prisar')}''', active='prisar/')


def content_page(route,title,sub,fields,extra=''):
    page(route,title,sub,f'<div class="box">{fields}{extra}</div><div class="toolbar">{disabled("Lagre utkast")}{disabled("Sjå over og publiser")}</div>')

content_page('dokument','Medlemsdokument','Årsmøtepapir, referat og protokollar. Dokumenta skal vere opne for alle.',field('Tittel','Årsmøtepapir (døme)')+'<div class="field-grid">'+field('År','2027','number')+field('Dokumenttype','Innkalling|Sakspapir|Referat|Protokoll|Årsmelding','select')+field('Møtedato','','date')+'</div>'+field('Kort omtale','','textarea'),'<p><strong>PDF eller anna vedlegg</strong></p>'+disabled('Last opp dokument')+'<p class="field-help">Ingen dokument er lasta opp i denne visingsskissa.</p>')
content_page('utlan','Utlån','Gjer det lett å finne ut kva laget har og korleis ein kan låne det.',field('Namn på gjenstand')+field('Omtale','','textarea')+field('Lånevilkår og framgangsmåte','','textarea')+field('Kontaktperson')+field('Kontaktinformasjon')+field('Status','Til utlån|Mellombels utilgjengeleg','select'),disabled('Legg til bilete'))
content_page('arkiv','Film og bilete','Legg inn lenkjer til filmar og album, med kreditering.',field('Type','Flickr-album|YouTube-video','select')+field('Tittel','Leikfest 2025')+field('Lenkje','https://www.flickr.com/photos/leikarringen/','url')+field('År','2025','number')+field('Omtale','','textarea')+field('Fotograf / filmskapar','','text','Bruk namnet som er oppgjeve i kjelda. Ikkje fyll inn ein ukjend fotograf.')+field('Alternativ tekst','Dansarar held kvarandre i hendene i ein stor ring.'),'<img class="thumb" src="@@../assets/leikfest-2025.jpg" alt="Dansarar i ring på Leikfest 2025"><p class="field-help">Biletdøme frå Leikarringen sitt Flickr-arkiv.</p>')
content_page('songdans','Songdanstekst og lyd','Samle teksten, melodien og kjeldene i same oppføring.',field('Songtittel')+field('Songdanstekst','','textarea')+field('Kjelde og merknader','','textarea')+field('Lenkje til SoundCloud-opptak','','url')+field('Utøvar og kreditering'))
content_page('kontakt','Styret og kontakt','Namn og kontaktinformasjon er ikkje fylte inn i skissa.',field('Verv','Leiar|Nestleiar|Styremedlem|Varamedlem|Anna','select')+field('Namn')+field('E-postadresse','','email')+field('Telefon','','tel')+field('Ansvarsområde')+field('Rekkjefølgje','1','number'))
def rhythm_page(route, group, day, monthly=False):
    """Skisse av rytmeval; ingen datoar blir genererte eller lagra."""
    choices = ['Kvar veke', 'Annakvar veke', 'Éin gong i månaden', 'Tre av fire veker', 'Fritt valde datoar']
    if monthly:
        choices.remove('Éin gong i månaden')
        choices.insert(0, 'Éin gong i månaden')
    body = f'''<a class="back" href="@@semester/">← Til semesteret</a>
<div class="box"><h2>{group}</h2>
{field('Øvingsrytme', '|'.join(choices), 'select', 'Valet er berre ei vising; skjermbiletet blir ikkje rekna om.')}
<div class="field-grid">{field('Vekedag', day+'|Måndag|Tysdag|Onsdag|Torsdag|Fredag|Laurdag|Sundag', 'select')}{field('Frå klokka', '', 'time')}{field('Til klokka', '', 'time')}</div>
<p class="field-help">Datoar og klokkeslett for nye grupper er ikkje avklarte.</p></div>
<div class="box"><h2>Kvar veke eller annakvar veke</h2><p>Vel første øvingsdato. Annakvar veke blir rekna frå denne datoen.</p>{field('Første øvingsdato', '', 'date')}</div>
<div class="box"><h2>Éin gong i månaden</h2><p>Vel ein fast plass i månaden, eller legg inn datoane sjølv når det varierer.</p>{field('Plass i månaden', 'Vel datoane sjølv|Første|Andre|Tredje|Fjerde|Siste', 'select')}<p class="field-help">«Siste onsdag» er eit anna val enn «fjerde onsdag». Ingen bestemt onsdag eller sundag er vald for dei nye gruppene.</p></div>
<div class="box"><h2>Tre av fire veker</h2><p>Vel ein startdato for syklusen og kva veker som skal ha øving. Syklusen held fram over månadsskifte.</p>{field('Startdato for veke 1', '', 'date')}<fieldset><legend>Øving i desse vekene</legend>'''
    for week in range(1, 5):
        checked = ' checked' if week < 4 else ''
        body += f'<label class="choice"><input type="checkbox"{checked}>Veke {week} i firevekerssyklusen</label>'
    body += '</fieldset><p class="field-help">Døme: øving i veke 1, 2 og 3, pause i veke 4. Dette er ein firevekerssyklus, ikkje dei tre første vekene i kvar månad.</p></div><div class="box"><h2>Fritt valde datoar</h2><p>For arrangement som ikkje følgjer eit fast mønster. Enkeltdatoar kan òg leggjast til i ein vanleg serie.</p><div class="field-grid">'
    for i in range(1, 4):
        body += field(f'Dato {i}', '', 'date')
    body += f'''</div>{disabled('+ Legg til dato')}<p class="field-help">For kvar dato skal tid, stad, tema og omtale kunne overstyrast.</p></div><div class="toolbar"><a class="button secondary" href="@@semester/">Tilbake til semesteret</a>{disabled('Bruk rytmen')}</div>'''
    page(route, 'Øvingsrytme · '+group, 'Faste mønster og ujamne datoar i same semesterplan.', body, active='ovingar/')

rhythm_page('rytme', 'Vald gruppe', 'Vel vekedag')
rhythm_page('rytme-finnskog', 'Finnskogpolslaget', 'Onsdag', monthly=True)
rhythm_page('rytme-sondans', 'Søndansen', 'Sundag', monthly=True)
print('Bygde redaksjonsskisser utan lagring eller innlogging.')
