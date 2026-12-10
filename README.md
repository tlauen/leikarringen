# Leikarringen i BUL Oslo

Ny nettstad for Leikarringen, eit særlag i Bondeungdomslaget i Oslo.

## Status

Første designutkast ligg i [Penpot](https://design.penpot.app/?screen=workspace&team-id=3db45ae8-1dfd-81ce-8009-01c2e7f75c05&project-id=91105550-651e-80c4-8009-137362322b75&file-id=91105550-651e-80c4-8009-13736bed3707&page-id=e6da21d2-4c81-80bc-8009-137756c915e0).
Ei statisk førehandsvising er publisert med GitHub Pages:
https://tlauen.github.io/leikarringen/

Redaksjonspanelet kan sjåast ope på https://tlauen.github.io/leikarringen/redaksjon/.
Det er ei visingsskisse med eksempeldata, utan innlogging, lagring eller publisering.
Menypunkt og semestersteg er lenkjer mellom statiske skjermbilete. Skrivefelt kan prøvast,
men verdiane blir borte når sida blir lasta på nytt. Lagringsknappar er deaktiverte.
Teknologi og drift for eit fungerande redaksjonspanel er ikkje valde.

### Bygg og førehandsvis lokalt

Køyr frå prosjektmappa:

```sh
python3 verktoy/bygg.py
python3 verktoy/bygg_redaksjon.py
python3 -m http.server 8000
```

Opne http://localhost:8000/. HTML-filene blir bygde frå Python-malane i `verktoy/`
og er sjekka inn, slik at GitHub Pages kan vise dei direkte frå `main` og `/ (root)`.
CSS og kalenderfilter ligg i `assets/`. Gruppefilteret i redaksjonsskissa køyrer lokalt
i nettlesaren og tek vare på prøvetekst når ein byter gruppe. Ingen endringar blir
lagra eller sende til ein server. Bygginga treng berre Python sitt standardbibliotek.

Penpot har sider for designsystem, nettstad på datamaskin, redaksjonspanel og mobil.
Skissene er eit diskusjonsgrunnlag. Datoar og tema i semesterflyten er døme.

## Innhald

Prototypen har utfylt innhald på alle dei offentlege sidene. «Om oss» presenterer
åtte grupper; `innhald/grupper.json` held kjelder og skil mellom kjeldebasert omtale
og dømetekst. Det er òg laga ei eiga side for kvar gruppe. Kjellarstova Spelemannslag
er framleis merkt som eit mogleg framtidig tilbod.

Dokumentarkivet har tre originale PDF-ar frå årsmøtet i 2026, kopierte uendra frå
den gamle nettsida, og to oppdikta møte-PDF-ar. Dømedokumenta er merkte både i
oversikta, på lesesida og inne i sjølve PDF-en. Filene ligg i `dokument/`, medan
`innhald/dokument.json` inneheld titlar, år, kjelder og dømemerking.

`innhald/utlan.json` har tre tydeleg merkte døme på utlånsutstyr og vilkår.
Film- og biletarkivet viser ekte materiale frå YouTube og Flickr. Songdanssida har
dei fem SoundCloud-opptaka frå den gamle sida, søk på tittel og ein original
dømesong med tekst og ein enkel syntetisk instrumentalmelodi til prototypen.
Eksterne video- og lydspelarar blir først lasta inn ved eit aktivt val.
`verktoy/bygg_innhald.py` byggjer desse sidene.

- Øvingar med tidspunkt, stad, tema, skildring og status.
- Om folkedans, leikarring og tilknytinga til BUL Oslo.
- Aktivitetsprisar, medlemskontingent, prøvetime og innmelding.
- Innkallingar, sakspapir, referat og protokollar sorterte etter år og dokumenttype.
- Utlånsoversikt med vilkår, kontakt og framgangsmåte.
- Film frå YouTube og bilete/album frå Flickr.
- Songdanstekstar med lyd frå SoundCloud og kjeldeopplysningar.
- Styret, kontaktinformasjon og øvingsstader.

Alle offentlege sider, inkludert medlemsdokument og utlånsoversikt, skal vere opne utan innlogging.
Det ferdige redaksjonspanelet skal krevje innlogging. Alle innhaldstypar skal kunne redigerast der.
Unntaket er den opne visingsskissa, som ikkje har nokon lagringsfunksjon.

## Øvingar og semester

### Arbeidsark og publisering

`/redaksjon/ovingar/` har eit lokalt planleggingsark med kolonnane dato, tema,
instruktør, musikar, avtalt honorar, styreansvar, kommentar og offentleg skildring.
Tab flyttar fokus bortover og Enter nedover. Alt+Enter gir linjeskift. Innliming
frå Excel støttar fleire rader og kolonnar, også siterte celler med linjeskift.
Ei innliming som går utanfor dei synlege radene/kolonnane, blir avvist samla.

Interne verdiar i den opne prototypen er oppdikta. Ingen interne opplysningar
frå det vedlagde reknearkbiletet er kopierte inn. Avtalestatus blir vist med tekst
og radfarge. Instruktør, musikar, honorar og styreansvar kan vere avtalte, uavklarte
eller ikkje relevante. Endring av desse felta krev ny avklaring av den aktuelle
avtalen; endring av dato krev ny avklaring av alle avtalane.

Offentleg førehandsvising byggjer eit nytt objekt med berre dato/datospenn, tema,
instruktør, musikar og skildring, med offentleg gruppenamn som kontekst. Honorar,
styreansvar, kommentar og avtalestatus er aldri med i dette objektet. Ein kan
publisere éi rad, valde synlege rader eller heile semesteret. Dialogen har eit val
for berre datoar og grupper, utan tema, instruktør, musikar og skildring. Dette
erstattar den offentlege kopien i prøva med det førehandsviste innhaldet.
Publisering krev gyldige datoar, men krev ikkje ferdige avtalar eller utfylt tema.
Avtalestatus er uavhengig av publisering. Filtrering tek vare på prøvetekst, og
skjulte radval blir ikkje tekne med ved publisering av valde rader. «Heile semesteret»
tek uttrykkeleg med alle radene uavhengig av filter og viser talet før stadfesting.

«Publisering» oppdaterer berre ein kopi i minnet i nettlesarfana. Den verkelege
nettsida og filene i repoet blir ikkje endra; omlasting tilbakestiller prøva.
Det finst ingen lokal lagring eller nettverkskall for arbeidsarket. For produksjon
må interne avtalar lagrast bak innlogging, og ei eiga publiseringsteneste må
handheve same avgrensing av offentlege felt på tenarsida.

HTML blir bygd i `verktoy/planleggingsark.py`. Oppførsel og vising ligg i
`assets/semesterplan.js` og `assets/semesterplan.css`.

### Hausten 2026 i førehandsvisinga

`innhald/haust-2026.json` er felles datakjelde for kalenderen, gruppesidene og
semesterlista i redaksjonsskissa. Ho har 90 oppføringar: 17 frå den datofesta planen
for Folkedans for alle (inkludert helgekurset 26.–27. september), 63 frå vekeplanane
for dei fire andre faste gruppene, og 10 uttrykkeleg autoriserte dømedatoar for
Finnskogpolslaget og Søndansen. To av oppføringane frå vekeplanane viser inga øving.

Grunnkurset startar 19. august og har inga øving 26. august. BULder og brak startar
25. august og har inga øving i skuleferiane; 29. september er teken ut som haustferie
i Oslo. Der kjelda berre gir ein vekedag, er datoar utleidde fram til 1./2. desember,
med start 18./19. august for Songdansgruppa og Open sal. Desse grensene og eventuelle
andre unntak er ikkje historisk stadfesta og er merkte i kalenderen. Dømedatoane har
ikkje klokkeslett. Kjeldetilvisingar og datogrunnlag ligg i JSON-fila.

Kalenderen kan filtrerast på gruppe og månad. Programmet er òg tilgjengeleg utan
JavaScript. Redaksjonsskissa viser dei same dataa og ei eiga vising for kvar øving,
men har framleis inga lagring. `verktoy/kalender.py` lagar felles kalenderinnhald.

### Vanleg semesteroppsett

- BULder og brak: tysdag 17:30–19:00.
- Songdansgruppa: tysdag 18:00–19:30.
- Folkedans for alle: tysdag 19:30–21:30.
- Grunnkurs i folkedans: onsdag 19:30–21:00.
- Open sal: onsdag 20:00–22:00.

Vårsemester: januar til byrjinga av juni. Haustsemester: slutten av august til byrjinga av desember.
Eksakte datoar blir valde av redaksjonen kvart semester.
Nye grupper må kunne leggjast til, til dømes Kjellarstova Spelemannslag på torsdagar; dette er førebels ikkje ein stadfesta aktivitet.

Finnskogpolslaget (éin onsdag i månaden) og Søndansen (éin sundag i månaden)
er moglege tillegg. Datoar og klokkeslett er ikkje avklarte. Dei er viste som
uvalde alternativ i redaksjonsskissa, utan å endre det vekentlege dømesemesteret.

Kvar gruppe skal kunne ha eigen rytme: kvar veke, annakvar veke frå ein vald
startdato, månadleg på første/andre/tredje/fjerde/siste vekedag, ein repeterande
firevekerssyklus med valde øvingsveker, eller fritt valde datoar. Ein firevekerssyklus
held fram over månadsskifte. Alle seriar må kunne få ekstra datoar, flyttingar og
unntak, med eiga tid, stad, tema og omtale per dato. Manuelle endringar skal ikkje
forsvinne ved seinare endringar i serien.

Redaksjonen har separate menyval for Sider og Prisar og innmelding.

Semesterflyten skal la redaksjonen velje periode og grupper, ta ut feriar og enkeltdatoar,
sjå over resultatet og opprette alle øvingane som utkast. Ingen automatisk publisering.
Eksisterande øvingar skal ikkje bli dobla ved ny oppretting.

Tema og skildring skal kunne skrivast direkte i semesterlista med tastaturnavigasjon
og innliming av fleire rader frå rekneark. Ved serieendringar skal ein velje mellom
éi øving, denne og seinare øvingar, eller heile serien. Avlysing skal visast med forklaring.
Enkeltarrangement utanom seriane skal òg kunne opprettast.

## Visuell profil og kjelder

Leverte logoar og profil ligg i `grafisk/`. Profilen brukar Source Sans 3,
marineblått `#001e5f`, sylv `#fafafa` og gulldetaljar `#fccb00`.
Nettstaden skal ha ei tydeleg lenkje tilbake til BUL øvst.

- Noverande nettstad: https://www.bul.no/leikarringen/
- Bilete: https://www.flickr.com/photos/leikarringen/
- Framsidebilete i skissa: https://www.flickr.com/photos/leikarringen/54901411698/
  (Leikfest 2025; fotograf ikkje oppgjeven på den undersøkte biletsida).

Før innhaldet blir publisert må faktiske kontingentsatsar, øvingsstader, kontaktpersonar,
utlånsutstyr, arkivlenkjer og krediteringar leggjast inn og kontrollerast.

## Samsvar mellom nettstad og redaksjon

Dokument, utlån og grupper blir viste frå dei same JSON-filene i `innhald/`.
Songtekstar og lydopptak ligg i `songdans.json`, film og bilete i `arkiv.json`,
og fellesadresse og døme-styre i `kontakt.json`. Begge visingane les desse
filene; det finst ikkje eigne eksempeloppføringar for redaksjonspanelet.
Semesterarket startar med dei offentlege verdiane, også eit tomt musikarfelt
når ingen musikar er oppgitt. Interne avtalar er framleis oppdikta.

`verktoy/redaksjonsinnhald.py` lagar oversikter og redigeringsfelt for alle
oppføringane, med lenkjer til offentleg vising og dei faktiske PDF-/lydfilene.
Under «Sider» blir tekstane henta frå den bygde offentlege HTML-en. Desse
sidene har framleis oppsettet sitt i byggjeskripta; tekstuttrekket er berre ei
redigeringsskisse utan lagring. Bygg alltid nettsida før redaksjonen med dei
to kommandoane ovanfor. Endringar i skrivefelta blir ikkje synkroniserte eller
lagra; samsvaret gjeld startinnhaldet i prototypen.

### Eksport til Spond

«Eksporter til Spond» i semesterarket lastar ned ei faktisk `.ics`-fil lokalt.
Eksporten brukar dei noverande offentlege felta i arbeidsarket, inkludert endringar
som enno ikkje er publiserte i prøva. Vel éi eller fleire synlege rader, alle
synlege rader eller heile semesteret uavhengig av filter. Rader med «Inga øving»
blir utelatne. Eit eige val utelèt tema, instruktør, musikar og skildring.
Honorar, styreansvar, kommentarar og avtalestatus er aldri med.

Klokkeslett og stad kjem frå den same semesterplanen og gruppeinformasjonen
som nettsida. Fila brukar UTC-tider rekna frå `Europe/Oslo`, også over sommar-/
vintertid. Datoar utan klokkeslett blir heildagar, og datospenn inkluderer siste
dag. Ugyldige datoar eller tider stoppar nedlastinga. Arrangementa har stabile
UID-ar, men det er ikkje stadfesta at Spond bruker desse til å unngå duplikat.

Importer fila i Spond på nett: rett gruppe → Arrangement → Planlegg sesongen →
Importer. Kontroller tider og mottakarar før lagring. Det er ein eingongsimport,
ikje automatisk synkronisering. Filtrer gjerne på éi gruppe og importer ei fil
per Spond-gruppe. Ny import kan gi doble arrangement. Hjelp:
https://help.spond.com/app/nb/articles/133121-sesongplanlegger

Eksporten er kontrollert som iCalendar-fil og i nettlesaren, men import i ein
innlogga Spond-konto er ikkje testa. Ingen kontoopplysningar blir brukte eller
sende. `assets/spond-eksport.js` lagar filformatet; `assets/semesterplan.js`
avgrensar utvalet og lastar ned fila. Køyr formattestane med:

```sh
node testar/spond-eksport.cjs
```

## SEO før og etter lansering

Prototypen skal framleis vere utanfor søkemotorane. Alle offentlege HTML-sider
og redaksjonssider har `noindex`. Det er ikkje lagt til ei robots.txt-sperre som
hindrar søkemotorane i å lese denne regelen. Ingen sider er sende til Google.

`innhald/seo.json` er kjelda til faste søketitlar og søkeskildringar. Andre sider
får metadata frå sitt faktiske innhald. `verktoy/seo.py` lagar metadata, canonical
og Open Graph, og skriv den same oversikta til `redaksjon/seo/oversikt.json`.
Redaksjonen viser dei faktiske verdiane i SEO-felt under Sider, Grupper og
kvar øving, og samla under **SEO og synlegheit**. Felta har lokal
førehandsvising utan lagring. Rettleiinga dekkjer semestertekstar, tema,
interne felt, titlar, bilete, vidarekoplingar og oppfølging i Search Console.

`/gammaldans/` samlar vals, polka og reinlender på ei nyttig side. Teksten ligg i
`innhald/gammaldans.json` og er òg synleg under Sider i redaksjonen. Sida viser
berre komande øvingar som har relevante tema i semesterdataa; ho lovar ikkje
faste kurs i kvar dans. Historiske og oppdikta øvingar skal ikkje tolkast som
stadfesta komande tilbod.

Alle øvingar har stabile sider under `/arrangement/<id>/`, lenkja frå
kalenderen. Sidene brukar same offentlege semesterdata og merking av døme/
historiske oppføringar. Dei interne planleggingsfelta er ikkje med.
Arrangementsmerking (`Event`) er førebudd, men blir ikkje generert i
prototypen. Det krev lanseringsmodus og `seo_godkjend: true` på eit framtidig,
planlagt arrangement med datofesta dato, klokkeslett og utan dømetema.

### Eiga, avtalt lansering – ikkje utført

1. Vel endeleg adresse med BUL og avtal permanente vidarekoplingar frå gamle
   sider. Vidarekoplingane må setjast opp hos verten for den gamle nettsida.
2. Ferdigstill og kontroller innhaldet, inkludert døme-styre, datoar og utstyr.
3. Set `lanseringsadresse` i `innhald/seo.json`. Tom adresse stoppar eit bygg
   dersom indeksering blir slått på.
4. Godkjenn kvar vanleg side ved å setje `godkjend: true` i den sida si oppføring
   under `sider`. Arrangement blir godkjende i semesterdataa som beskrive over.
   Ingen sider er godkjende no. Det finst ingen slik aktiveringsknapp i den opne
   redaksjonsprototypen.
5. Ved den avtalte lanseringa: set `indeksering: true`, bygg begge visingane og
   kontroller resultatet før publisering. Berre godkjende sider blir indekserbare
   og kjem med i automatisk `sitemap.xml`. Prototypemodus fjernar sitemap-fila
   igjen og held sidene på noindex. Redaksjonspanelet har alltid noindex.
6. Kontroller den publiserte adressa, canonical, lenkjer, mobilvising og
   arrangementsmerking. Set opp Search Console og send inn nettstadskartet.
   På ein GitHub Pages-prosjektsti styrer me ikkje robots.txt på domenet sin rot.

SEO- og lanseringskontrollar (inkludert prøve av sitemap berre i ei mellombels
mappe) kan køyrast etter bygging utan å aktivere noko på nett:

```sh
python3 verktoy/bygg.py
python3 verktoy/bygg_redaksjon.py
python3 -m unittest discover -s testar -p 'test_*.py'
```

«Ofte stilte spørsmål» på Bli med og Om oss ligg i `innhald/sporsmal.json`.
`verktoy/sporsmal.py` hentar enkeltøvingspris og innmeldingslenkje frå dei same
prisdataa som resten av nettsida. Under Sider i redaksjonen blir både spørsmåla
og svara viste som tekstfelt frå den bygde nettsida. Endringar i desse felta er
framleis berre ei lokal prøve utan lagring.

## Eiga sidevising med modular og Markdown

`/redaksjon/sider/` er ei oversikt med lenkje til ei eiga redigeringsvising per
side. Desse visingane brukar heile arbeidsflata, utan den vanlege sidemenyen.
Dei har opne/lukkelege modular, Markdown-verktøylinje, spørsmål/svar-felt,
modulrekkjefølgje, synlegheitsval og førehandsvising av vald modul eller heile
sideinnhaldet. Søketittel og skildring er samla i ein eigen del.

Startinnhaldet kjem direkte frå den bygde offentlege HTML-en gjennom
`verktoy/sideeditor.py`. Originalt modulinnhald blir bevart i førehandsvisinga
fram til ein redigerer det. Ein tekstmodul som blir endra, blir vist som Markdown;
komplekst oppsett blir ikkje rekonstruert frå Markdown. Felles prisar,
kalenderdata, grupper, dokument, arkiv og styre blir viste som samlingsmodular
med lenkje til rett redaksjonsdel, slik at prototypen ikkje får eigne kopiar av
oppføringane som kan drive frå kvarandre.

Alt er ei lokal prøve utan lagring eller publisering. Omlasting nullstiller
endringane, og nettlesaren varslar før ein forlèt ei endra side. «Nullstill prøva»
tilbakestiller innhald og SEO-felt. Originale modular kan nullstillast kvar for
seg; nye tekstmodular kan leggjast til og fjernast i prøva. Ein lukka arbeidsmodul
er framleis synleg i førehandsvisinga; berre synlegheitsvalet skjuler innhaldet.

`assets/sideeditor.js` brukar lokale, versjonsfesta kopiar av Marked og DOMPurify
(`assets/vendor/README.md` og vedlagde lisensar). Både Markdown og original HTML
blir reinsa før vising. Førehandsvisinga ligg i ein iframe utan script- eller
same-origin-tilgang, med ei avgrensa innhaldspolicy. Ingen CDN er nødvendig for
editorbiblioteka. Mediespelarar, filter og skjema er ikkje aktive i førehandsvisinga.

### Legg til, fjern og angre modular

«Legg til modul» opnar ein veljar med tekst (Markdown), spørsmål/svar, bilete
og felles innhald. Vel plassering først, sist eller etter ein eksisterande modul.
Biletmodulen brukar dei eksisterande arkivbileta og har felt for adresse,
alternativ tekst og kreditering. Ingen fil blir lasta opp. Felles innhald blir
henta frå dei same offentlege samlingsmodulane som editoren elles viser.

Alle modular kan fjernast frå sideutkastet, også dei opphavlege samlingsmodulane.
Dette slettar ikkje oppføringane i dokumentarkivet, prislista eller dei andre
felles datakjeldene. «Angre siste fjerning» hentar tilbake modulen med dei lokale
endringane og plasseringa han hadde då han vart fjerna. Fleire fjerningar kan
angrast i omvend rekkjefølgje. Ei tom side kan fyllast opp att. Heile funksjonen
er framleis ei prøve i nettlesarfana, utan permanent lagring.

### Semesterarket i fullsidevising

«Opne fullsidevising» under Øvingar og semester brukar heile arbeidsflata og
skjuler sidemenyen. Filter, publisering og Spond-eksport ligg over arket. Det er
same DOM og same tilstand, så innhald, filter, radval og publiseringsprøva blir
tekne vare på når ein går inn og ut. «Vanleg vising» eller Escape går tilbake;
Escape lukkar først ein eventuell open dialog. Ei direkte lenkje kan bruke
`/redaksjon/ovingar/?vising=fullside`. Omlasting nullstiller framleis prøvedata.

Fullsidearket har komprimerte kontrollar som rullar bort med resten av sida.
Loddrett rulling skjer i dokumentet, medan tabellen berre rullar sidelengs.
Eit lite, synkronisert vassrett rullefelt er tilgjengeleg øvst medan ein arbeider
lenger nede i tabellen. Rettleiing og informasjon om prøvedata ligg under «Hjelp».

### Zoom i semesterarket

Zoomkontrollane skalerer berre sjølve tabellen. Minus/pluss gir manuell zoom,
«100 %» gir vanleg storleik, og «Tilpass alle kolonnar» tilpassar automatisk
alle ni kolonnane til tilgjengeleg breidd. Tilpassing er standard ved opning på
desktop; mobil startar på 100 %. Tilpassinga blir rekna om ved endra vindauge,
fullsidevising og byte mellom faner. Redigerte verdiar og radval er uendra.
Vassrett rulling blir halden synkronisert med den faktiske, skalerte breidda.
Valet gjeld berre fana og blir ikkje lagra permanent.
