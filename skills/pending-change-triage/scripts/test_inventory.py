"""Behavior checks for pending-change inventory; uses a throwaway Git repository."""

from pathlib import Path
import subprocess
import tempfile
import unittest

from inventory import inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)
        self.git('init', '-q')
        self.write('wiki/acme/acme.md', 'profile\n')
        self.write('wiki/acme/plugin.php', 'deployed code\n')
        self.git('add', '.')
        self.git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'base')

    def git(self, *args):
        subprocess.run(['git', '-C', str(self.root), *args], check=True)

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)

    def test_groups_by_nearest_readme_and_flags_leads(self):
        self.write('wiki/acme/qa/README.md', 'status\n')
        self.write('wiki/acme/qa/run/check.py', "KEY = 'sk_live_" + 'a' * 24 + "'\n")
        self.write('wiki/acme/qa/log.txt', 'buyer jane@realmail.io and dev@example.com\n')
        self.write('wiki/acme/qa/before/plugin.php', 'deployed code\n')
        self.write('wiki/acme/qa/copy.php', 'deployed code\n')
        self.write('wiki/acme/acme.md', 'profile edited\n')
        report = inventory(self.root, large_kb=1024)

        sets = {s['set']: s for s in report['sets']}
        self.assertEqual(sets['wiki/acme/qa']['files'], 5)
        self.assertTrue(sets['wiki/acme/qa']['has_readme'])
        self.assertEqual(sets['wiki/acme']['status'], {'M': 1})

        flags = {f['path']: f['flags'] for f in report['flagged']}
        self.assertIn('secret:stripe-key', flags['wiki/acme/qa/run/check.py'])
        self.assertEqual(flags['wiki/acme/qa/log.txt'], ['emails:1'])
        self.assertIn('duplicate-of-tracked:wiki/acme/plugin.php', flags['wiki/acme/qa/copy.php'])
        self.assertIn(['wiki/acme/qa/before/plugin.php', 'wiki/acme/qa/copy.php'], report['duplicate_groups'])

    def test_fixtures_are_not_reported(self):
        self.write('wiki/acme/fixture.php', "$hook = 'https://hooks.zapier.com/hooks/catch/1/fixturehook';\n"
                   "$secret = 'pi_fixture_secret_value_123';\n$to = 'buyer@example.invalid';\n")
        self.assertEqual(inventory(self.root, large_kb=1024)['flagged'], [])

    def test_prefix_checks_are_not_reported_as_keys(self):
        self.write('wiki/acme/guard.php', "if (!preg_match('/^sk_live_/', $key)) fail();\n")
        self.assertEqual(inventory(self.root, large_kb=1024)['flagged'], [])


if __name__ == '__main__':
    unittest.main()
