"""Kontroller at sideeditoren startar med nettsida sitt faktiske innhald."""
from pathlib import Path
from html.parser import HTMLParser
import json
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'verktoy'))
from sideeditor import PageTree, PAGES, page_modules, to_markdown, Node


class EditorTests(unittest.TestCase):
    def test_all_pages_keep_original_content(self):
        for route,title in PAGES:
            with self.subTest(route=route):
                modules=page_modules(route)
                original=PageTree(route);original.feed((ROOT/route/'index.html').read_text())
                main=next(node for node in original.root.walk() if node.tag=='main')
                combined=PageTree('');combined.feed('<main>'+''.join(module['html'] for module in modules)+'</main>')
                rebuilt=next(node for node in combined.root.walk() if node.tag=='main')
                self.assertEqual(''.join(main.text().split()),''.join(rebuilt.text().split()))
                self.assertEqual(len({module['id'] for module in modules}),len(modules))
                editor=ROOT/'redaksjon/sider'/(route or 'framside')/'index.html'
                self.assertTrue(editor.exists())
                self.assertIn('name="robots" content="noindex"',editor.read_text())
                self.assertIn('sandbox=""',editor.read_text())

    def test_faq_and_shared_data_have_distinct_editors(self):
        modules=page_modules('bli-med')
        questions=next(module for module in modules if module['kind']=='faq')
        self.assertEqual(len(questions['items']),9)
        self.assertIn('100 kr',questions['items'][2]['answer'])
        prices=[module for module in modules if module['kind']=='collection']
        self.assertEqual(len(prices),3)
        self.assertTrue(all(module['source_route']=='prisar' for module in prices))
        groups=next(module for module in page_modules('om') if module['kind']=='collection')
        self.assertEqual(groups['source_route'],'grupper')
        calendar=next(module for module in page_modules('') if module['kind']=='collection')
        self.assertEqual(calendar['source_route'],'ovingar')

    def test_module_library_uses_real_shared_content(self):
        html=(ROOT/'redaksjon/sider/bli-med/index.html').read_text()
        payload=html.split('<script type="application/json" id="page-editor-data">',1)[1].split('</script>',1)[0]
        data=json.loads(payload)
        sources={item['source_route']:item for item in data['collections']}
        self.assertIn('prisar',sources)
        self.assertIn('dokument',sources)
        self.assertIn('arsmotepapir-2026.pdf',sources['dokument']['html'])
        self.assertEqual(len(data['images']),3)
        self.assertIn('data-undo-remove',html)
        self.assertIn('data-module-position',html)
        for image in data['images']:
            self.assertTrue((ROOT/image['src']).is_file())

    def test_markdown_keeps_links_images_and_formatting(self):
        parser=PageTree('om')
        parser.feed('<main><h2>Hei</h2><p><strong>Feit</strong> og <a href="../kontakt/">kontakt</a>.</p><img src="../assets/logo.svg" alt="Logo"><ul><li>Ein</li><li>To</li></ul></main>')
        main=next(node for node in parser.root.walk() if node.tag=='main')
        markdown=to_markdown(main.children)
        self.assertIn('## Hei',markdown)
        self.assertIn('**Feit**',markdown)
        self.assertIn('[kontakt](kontakt/)',markdown)
        self.assertIn('![Logo](assets/logo.svg)',markdown)
        self.assertIn('- Ein\n- To',markdown)


if __name__=='__main__':unittest.main()
