"""Dedikert sideeditor bygd frå den same HTML-en som den offentlege sida."""
from dataclasses import dataclass, field
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import hashlib
import json
import re
from redaksjon_seo import seo_fields
from seo import json_script

ROOT = Path(__file__).resolve().parents[1]
PAGES = [('', 'Framsida'), ('om', 'Om oss'), ('gammaldans', 'Gammaldans i Oslo'), ('bli-med', 'Bli med'), ('medlemsfordelar', 'Medlemsfordelar'), ('medlemmar', 'For medlemmar'), ('utlan', 'Utlån'), ('arkiv', 'Film og bilete'), ('songdans', 'Songdans'), ('kontakt', 'Kontakt')]
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}


@dataclass
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    children: list = field(default_factory=list)

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def text(self):
        return ''.join(child.text() if isinstance(child, Node) else child for child in self.children).strip()


class PageTree(HTMLParser):
    def __init__(self, route):
        super().__init__(convert_charrefs=True)
        self.root = Node('root')
        self.stack = [self.root]
        self.route = route

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        # URL-ar i modulen skal vere relative til nettstaden, uavhengig av editorruta.
        for key in ('href','src','data'):
            address = attrs.get(key)
            if address and not urlsplit(address).scheme and not address.startswith(('#','//')):
                absolute = urlsplit(urljoin('https://site.invalid/'+(self.route+'/' if self.route else ''),address))
                attrs[key] = absolute.path.lstrip('/')+('?' + absolute.query if absolute.query else '')+('#'+absolute.fragment if absolute.fragment else '')
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack)-1,0,-1):
            if self.stack[index].tag == tag:
                self.stack = self.stack[:index]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def html(node):
    if isinstance(node,str):
        return escape(node)
    attrs=''.join(f' {key}'+('' if value is None else f'="{escape(value,quote=True)}"') for key,value in node.attrs.items())
    return f'<{node.tag}{attrs}>'+('' if node.tag in VOID else ''.join(html(child) for child in node.children)+f'</{node.tag}>')


def markdown(node):
    if isinstance(node,str):
        # Beskytt eksisterande bokstavlege Markdown-teikn ved konvertering.
        return re.sub(r'([\\`*_\[\]])',r'\\\1',node)
    body=''.join(markdown(child) for child in node.children)
    tag=node.tag
    if tag in ('script','style','button','input','select','object','iframe'):
        return ''
    if tag in ('h1','h2','h3','h4','h5','h6'):
        return '\n\n'+'#'*int(tag[1])+' '+body.strip()+'\n\n'
    if tag in ('p','div','section','article','aside','figure','figcaption','address','dl','dt','dd'):
        return '\n\n'+body.strip()+'\n\n'
    if tag == 'br':
        return '  \n'
    if tag in ('strong','b'):
        return '**'+body+'**'
    if tag in ('em','i'):
        return '*'+body+'*'
    if tag == 'code':
        return '`'+body+'`'
    if tag == 'a':
        address=(node.attrs.get('href') or '').replace(' ','%20').replace('(','%28').replace(')','%29')
        return '['+body+']('+address+')'
    if tag == 'img':
        alt=(node.attrs.get('alt') or '').replace(']','\\]')
        return '\n\n!['+alt+']('+node.attrs.get('src','')+')\n\n'
    if tag in ('ul','ol'):
        lines=[]
        for index,child in enumerate(child for child in node.children if isinstance(child,Node) and child.tag=='li'):
            item=''.join(markdown(part) for part in child.children).strip()
            item=re.sub(r'\n{3,}','\n\n',item)
            marker='- ' if tag=='ul' else f'{index+1}. '
            lines.append(marker+item.replace('\n','\n   '))
        return '\n\n'+'\n'.join(lines)+'\n\n'
    if tag == 'summary':
        return '\n\n### '+body.strip()+'\n\n'
    return body


def to_markdown(nodes):
    return re.sub(r'\n{3,}','\n\n',''.join(markdown(node) for node in nodes)).strip()


def source_for(nodes):
    all_nodes=[part for node in nodes if isinstance(node,Node) for part in node.walk()]
    classes={name for node in all_nodes for name in (node.attrs.get('class') or '').split()}
    if 'schedule' in classes:
        return ('Øvingar og semester','ovingar')
    if classes & {'membership-prices','reduced-price-band','trial-price'}:
        return ('Prisar og innmelding','prisar')
    if 'group-presentation' in classes:
        return ('Grupper','grupper')
    if any('data-document-year' in node.attrs for node in all_nodes):
        return ('Medlemsdokument','dokument')
    if 'loan-entry' in classes:
        return ('Utlån','utlan')
    if classes & {'board-grid','contact-real'}:
        return ('Styret og kontakt','kontakt')
    if classes & {'song-reading','song-recording'}:
        return ('Songdans','songdans')
    if classes & {'media-player','photo-gallery'}:
        return ('Film og bilete','arkiv')
    return None


def page_modules(route):
    parser=PageTree(route)
    parser.feed((ROOT/route/'index.html').read_text())
    main=next(node for node in parser.root.walk() if node.tag=='main')
    groups=[]
    intro=[]
    for child in main.children:
        if isinstance(child,str) and not child.strip():
            continue
        standalone=isinstance(child,Node) and (child.tag in ('section','article','details') or source_for([child]))
        if standalone:
            if intro:
                groups.append(intro);intro=[]
            groups.append([child])
        else:
            intro.append(child)
    if intro:
        groups.append(intro)
    modules=[]
    for index,nodes in enumerate(groups):
        descendants=[part for node in nodes if isinstance(node,Node) for part in node.walk()]
        heading=next((node.text() for node in descendants if node.tag in ('h1','h2','h3')),None)
        title=heading or ('Innleiing' if index==0 else 'Tekst og lenkjer')
        module={'id':f'modul-{index+1}','title':title,'markdown':to_markdown(nodes),'html':''.join(html(node) for node in nodes),'kind':'text','anchor':next((node.attrs.get('id') for node in nodes if isinstance(node,Node) and node.attrs.get('id')),'')}
        if source:=source_for(nodes):
            module.update(kind='collection',source=source[0],source_route=source[1])
            if not heading:
                module['title']=source[0]
        elif any('dance-questions' in (node.attrs.get('class') or '').split() for node in descendants):
            questions=[]
            for node in descendants:
                if node.tag!='details':continue
                summary=next((part for part in node.children if isinstance(part,Node) and part.tag=='summary'),None)
                if summary:
                    questions.append({'question':summary.text(),'answer':to_markdown([part for part in node.children if part is not summary])})
            if questions:
                module.update(kind='faq',items=questions)
        modules.append(module)
    return modules


def asset(name):
    version=hashlib.sha256((ROOT/'assets'/name).read_bytes()).hexdigest()[:12]
    return '../../../assets/'+name+'?v='+version


def build_page_editors(page):
    # Modulbiblioteket brukar same offentlege oppføringar som resten av editoren.
    collections = {}
    for source_route, _ in PAGES:
        for module in page_modules(source_route):
            if module['kind'] != 'collection':
                continue
            key = module['source_route']
            if key not in collections:
                collections[key] = {'title': module['source'], 'kind':'collection', 'source':module['source'], 'source_route':key, 'html':''}
            collections[key]['html'] += module['html']
    images = json.loads((ROOT/'innhald/arkiv.json').read_text())
    images = [{'src':item['fil'],'alt':item['alt'],'caption':item['tittel']+' · '+item['kreditering']} for item in images if item.get('fil')]
    rows=[]
    for route,title in PAGES:
        slug=route or 'framside'
        modules=page_modules(route)
        editable=sum(module['kind']!='collection' for module in modules)
        rows.append(f'<li class="page-record"><div><h2><a href="{slug}/">{escape(title)}</a></h2><p class="muted">{len(modules)} modular · {editable} med redigerbart innhald</p></div><div class="actions"><a class="button" href="{slug}/">Rediger sida →</a><a href="../../{route+"/" if route else ""}">Sjå nettsida ↗</a></div></li>')
        payload={'route':route,'title':title,'modules':modules,'collections':list(collections.values()),'images':images}
        scripts=''.join(f'<script src="{asset(name)}" defer></script>' for name in ['vendor/marked.js','vendor/purify.js','seo.js','sideeditor.js'])
        markup=f'''<!doctype html><html lang="nn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Rediger {escape(title)} · Leikarringen</title><link rel="icon" href="../../../assets/logo.svg"><link rel="stylesheet" href="{asset('site.css')}"><link rel="stylesheet" href="{asset('seo.css')}"><link rel="stylesheet" href="{asset('sideeditor.css')}">{scripts}</head><body class="page-editor"><a class="skip" href="#editor-content">Hopp til redigeringa</a><header class="editor-header"><div><a href="../" class="editor-back">← Alle sider</a><h1>{escape(title)}</h1></div><div class="editor-header-actions"><span data-editor-status role="status">Visingsskisse · utan lagring</span><button type="button" data-reset-page>Nullstill prøva</button><button type="button" disabled title="Prototypen har ikkje lagring eller publisering">Lagre utkast</button></div></header><div class="editor-notice">Prøv Markdown, modular og førehandsvising. Endringane finst berre i denne fana og blir borte ved omlasting. <a href="../../../{route+"/" if route else ""}" target="_blank" rel="noopener">Sjå den publiserte sida ↗</a></div><div class="editor-toolbar"><div role="group" aria-label="Arbeidsvising"><button type="button" data-editor-mode="write" aria-pressed="false">Skriv</button><button type="button" data-editor-mode="split" aria-pressed="true">Skriv og sjå</button><button type="button" data-editor-mode="preview" aria-pressed="false">Førehandsvis</button></div><button type="button" data-add-module>+ Legg til modul</button></div><div class="module-feedback" data-module-feedback hidden><span data-module-feedback-text role="status"></span><button type="button" data-undo-remove>Angre siste fjerning</button></div><dialog class="module-picker" data-module-picker aria-labelledby="module-picker-title"><h2 id="module-picker-title">Legg til modul</h2><p>Vel innhald og kvar modulen skal stå. Endringane gjeld berre denne sida i prøva.</p><div class="module-choices" role="group" aria-label="Modultype"><button type="button" data-module-kind="text" aria-pressed="true"><strong>Tekst</strong><span>Overskrifter, avsnitt og lenkjer med Markdown.</span></button><button type="button" data-module-kind="faq" aria-pressed="false"><strong>Spørsmål og svar</strong><span>Spørsmål med svar som lesaren kan opne.</span></button><button type="button" data-module-kind="image" aria-pressed="false"><strong>Bilete</strong><span>Bilete frå arkivet med alternativ tekst og bilettekst.</span></button><button type="button" data-module-kind="collection" aria-pressed="false"><strong>Felles innhald</strong><span>Prisar, øvingar, grupper, dokument og andre oppføringar.</span></button></div><label class="editor-field" data-collection-choice hidden>Vel felles innhald<select data-collection-select></select></label><label class="editor-field">Plassering<select data-module-position></select></label><div class="module-picker-actions"><button type="button" data-confirm-module>Legg til modulen</button><button type="button" data-cancel-module>Avbryt</button></div></dialog><div class="editor-layout" data-editor-layout data-mode="split"><aside class="editor-outline"><details class="module-menu" data-module-menu open><summary>Modular på sida</summary><p>Lukk ei arbeidsrute utan å skjule innhaldet på sida.</p><nav aria-label="Modular" data-module-outline></nav></details><details class="markdown-help"><summary>Hjelp med Markdown</summary><p><code>## Overskrift</code></p><p><code>**Feit tekst**</code></p><p><code>*Kursiv*</code></p><p><code>- Punkt i ei liste</code></p><p><code>[Lenkjetekst](kontakt/)</code></p><p>Lenkjer til andre sider er relative til nettstaden, til dømes <code>ovingar/</code>. Markdown støttar òg bilete, sitat og tabellar.</p></details><details class="editor-seo"><summary>Søketittel og skildring</summary>{seo_fields(route)}</details></aside><main id="editor-content" class="editor-content"><h2 class="editor-section-heading">Innhald</h2><div data-editor-modules></div><noscript><p>Slå på JavaScript for å prøve Markdown-redigeringa.</p></noscript></main><section class="editor-preview" aria-labelledby="preview-heading"><div class="preview-heading"><h2 id="preview-heading">Førehandsvising</h2><label>Vis<select data-preview-scope><option value="module">Vald modul</option><option value="page">Heile sideinnhaldet</option></select></label></div><p>Viser innhaldet med nettsida sine stilar. Avspeling, filter og skjema er ikkje aktive her. Markdown-endringar viser tekst og bilete; det ferdige oppsettet kan avvike.</p><iframe title="Førehandsvising av sideinnhald" sandbox="" data-editor-preview></iframe></section></div><script type="application/json" id="page-editor-data">{json_script(payload)}</script></body></html>'''
        dest=ROOT/'redaksjon/sider'/slug/'index.html'
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(markup)
    page('sider','Sider','Opne ei side for å redigere tekst, spørsmål og modular i ei eiga arbeidsvising.', '<p class="status-note">Same startinnhald som på nettsida. Markdown og førehandsvising kan prøvast, men endringar blir ikkje lagra.</p><ul class="page-records">'+''.join(rows)+'</ul>')
