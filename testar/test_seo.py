"""Køyr med python3 -m unittest discover -s testar -p 'test_*.py'."""
import copy
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'verktoy'))
from seo import SiteSEO


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta={}
        self.canonical=[]
        self.title=''
        self.in_title=False
        self.h1=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='meta':
            self.meta[attrs.get('name',attrs.get('property'))]=attrs.get('content')
        if tag=='link' and attrs.get('rel')=='canonical':
            self.canonical.append(attrs['href'])
        if tag=='title': self.in_title=True
        if tag=='h1': self.h1+=1
    def handle_endtag(self,tag):
        if tag=='title': self.in_title=False
    def handle_data(self,data):
        if self.in_title:self.title+=data


class SEOTests(unittest.TestCase):
    def setUp(self):
        self.config=json.loads((ROOT/'innhald/seo.json').read_text())

    def test_generated_metadata_and_prototype_are_consistent(self):
        self.assertIs(self.config['indeksering'],False)
        records=json.loads((ROOT/'redaksjon/seo/oversikt.json').read_text())
        self.assertGreater(len(records),100)
        self.assertEqual(len({item['url'] for item in records}),len(records))
        for item in records:
            with self.subTest(route=item['route']):
                parser=Head();parser.feed((ROOT/item['route']/'index.html').read_text())
                self.assertEqual(parser.title,item['tittel'])
                self.assertEqual(parser.meta['description'],item['skildring'])
                self.assertEqual(parser.meta['og:title'],item['tittel'])
                self.assertEqual(parser.meta['og:description'],item['skildring'])
                self.assertEqual(parser.canonical,[item['url']])
                self.assertEqual(parser.meta['robots'],'noindex, follow')
                self.assertEqual(parser.h1,1)
        self.assertFalse((ROOT/'sitemap.xml').exists())
        # Even the new editorial page must remain excluded.
        for path in (ROOT/'redaksjon').rglob('*.html'):
            parser=Head();parser.feed(path.read_text())
            self.assertIn('noindex',parser.meta['robots'])

    def test_launch_needs_address_and_explicit_page_approval(self):
        config=copy.deepcopy(self.config);config['indeksering']=True
        with self.assertRaises(ValueError):SiteSEO(config)
        config['lanseringsadresse']='https://example.org/leikarringen/'
        seo=SiteSEO(config)
        seo.metadata('klar','Klar','<p>Klar tekst</p>',approved=True)
        seo.metadata('dome','Døme','<p>Dømetekst</p>')
        with tempfile.TemporaryDirectory() as tmp:
            seo.write_outputs(Path(tmp))
            tree=ET.parse(Path(tmp)/'sitemap.xml')
            urls=[node.text for node in tree.findall('.//{*}loc')]
            self.assertEqual(urls,['https://example.org/leikarringen/klar/'])
            seo.live=False;seo.write_outputs(Path(tmp))
            self.assertFalse((Path(tmp)/'sitemap.xml').exists())

    def test_no_fake_event_schema_or_script_injection(self):
        event={'id':'dome-2099','dato':'2099-08-18','sluttdato':'2099-08-18','fra':'19:30','til':'21:30','status':'planlagt','datogrunnlag':'datofesta','tema_dome':False,'tema':'Vals </script>','omtale':'Lær vals','seo_godkjend':True}
        group={'namn':'Folkedans for alle','stad':'Rosenkrantz’ gate 8'}
        seo=SiteSEO(self.config)
        self.assertEqual(seo.event_schema(event,group),'')
        config=copy.deepcopy(self.config);config.update(indeksering=True,lanseringsadresse='https://example.org/')
        seo=SiteSEO(config)
        markup=seo.event_schema(event,group)
        self.assertEqual(markup.count('</script>'),1)
        data=json.loads(markup.split('>',1)[1].rsplit('</script>',1)[0])
        self.assertEqual(data['@type'],'Event')
        self.assertEqual(data['startDate'],'2099-08-18T19:30:00+02:00')
        for changes in [{'seo_godkjend':False},{'datogrunnlag':'dome'},{'tema_dome':True},{'status':'ingen_oving'},{'dato':'2020-01-01'},{'fra':''},{'fra':'25:00'},{'til':'18:00'}]:
            self.assertEqual(seo.event_schema({**event,**changes},group),'')
        self.assertFalse(any('application/ld+json' in p.read_text() for p in (ROOT/'arrangement').rglob('*.html')))

    def test_title_and_description_are_escaped(self):
        seo=SiteSEO(self.config)
        head=seo.metadata('test','<script>','<p>Hei</p>',description='" onload="evil')
        self.assertNotIn('<script>',head)
        parser=Head();parser.feed(head)
        self.assertEqual(parser.meta['description'],'" onload="evil')


if __name__=='__main__':unittest.main()
