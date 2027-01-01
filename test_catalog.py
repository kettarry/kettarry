import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

import catalog


def project(name, *topics, **changes):
    return dict({'name': name, 'owner': {'login': 'kettarry'}, 'private': False,
                 'visibility': 'public', 'fork': False, 'archived': False,
                 'is_template': False, 'topics': list(topics)}, **changes)


PROFILE = project('kettarry', 'github-actions')


class CatalogTest(unittest.TestCase):
    def test_sections_match_topic_filters_not_platforms(self):
        rows = [PROFILE, project('waystone', 'windows', 'gaming'),
                project('takt', 'hardware-monitoring', 'windows'),
                project('route-menu', 'networking'), project('phonoteka', 'macos', 'audiobooks'),
                project('example', 'ai', fork=True), project('starter', 'github-actions', is_template=True)]
        text = catalog.render(catalog.inventory(rows))
        self.assertEqual(re.findall(r'^### (.+)$', text, re.M), [
            'Gaming', 'System Monitoring', 'Networking', 'Audio & Books', 'AI & Automation', 'Development'])
        for row in rows[1:]:
            self.assertEqual(text.count(f'href="https://github.com/kettarry/{row["name"]}"'), 1)
        self.assertIn('(fork)', text)
        self.assertIn('(template)', text)
        self.assertNotIn('README.ru', text)

    def test_visibility_and_empty_catalog(self):
        rows = [PROFILE, project('waystone', 'gaming', private=True),
                project('a', 'ai', archived=True), project('b', 'gaming', visibility='private'),
                project('c', 'ai', owner={'login': 'other'})]
        self.assertEqual(catalog.inventory(rows), {})
        self.assertEqual(catalog.inventory([PROFILE]), {})
        self.assertNotIn('href=', catalog.render({}))

    def test_literal_names_order_and_no_untrusted_descriptions(self):
        rows = [PROFILE, project('z', 'gaming'), project('_demo_', 'gaming', description='<iframe>')]
        data = catalog.inventory(rows)
        self.assertEqual(data, catalog.inventory(rows[::-1] + [rows[1]]))
        text = catalog.render(data)
        self.assertLess(text.index('/_demo_"'), text.index('/z"'))
        self.assertIn('>_demo_</a>', text)
        self.assertNotIn('<iframe>', text)

    def test_no_silent_fallback_to_os_or_random_category(self):
        with self.assertWarns(UserWarning):
            self.assertEqual(catalog.inventory([PROFILE, project('untagged', 'windows')]), {})
        text = catalog.render(catalog.inventory([PROFILE, project('both', 'gaming', 'ai')]))
        self.assertEqual(text.count('href="https://github.com/kettarry/both"'), 2)

    def test_invalid_input_fails(self):
        for rows in ([], [project('a', 'ai')], [PROFILE, project('../bad', 'ai')],
                     [PROFILE, project('ok', '<script>')]):
            with self.assertRaises(ValueError):
                catalog.inventory(rows)

    def test_checked_in_profile_matches_public_snapshot(self):
        data = json.loads(Path('projects.json').read_text(encoding='utf-8'))
        text = Path('README.md').read_text(encoding='utf-8')
        self.assertEqual(text, catalog.render(data))
        self.assertFalse(Path('README.ru.md').exists())
        self.assertFalse(re.search(r'[А-Яа-яЁё]', text))
        for asset in re.findall(r'docs/media/[\w.-]+\.svg', text):
            ElementTree.parse(asset)
