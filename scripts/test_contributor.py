import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from contributor import (
    Registry,
    audit_ranges,
    audit_working_tree,
    check_commit_author,
    find_attribution_claims,
    register_contributor,
    resolve_active,
)

REGISTRY_DATA = {
    'contributors': [
        {
            'id': 'ada',
            'name': 'Ada Example',
            'owner': True,
            'git_author': 'Ada Example <ada@example.com>',
            'os_users': ['ada'],
            'github': ['ada-example'],
            'emails': ['ada@example.com', 'ada@example.org'],
            'context_path': 'wiki/ada/ada.md',
            'adjustments': ['Ask before changing live systems.'],
        },
        {
            'id': 'ben',
            'name': 'Ben Sample',
            'git_author': 'Ben Sample <ben@example.com>',
            'os_users': ['ben'],
            'github': ['bensample'],
            'emails': ['ben@example.com'],
            'adjustments': [],
        },
        {
            'id': 'cam',
            'name': 'Cam Demo',
            'git_author': 'Cam Demo <cam@example.com>',
            'os_users': ['cam'],
            'github': ['camdemo'],
            'emails': ['cam@example.com'],
            'adjustments': ['Give exact UI clicks and terminal commands.'],
        },
    ]
}


class ContributorTests(unittest.TestCase):
    def setUp(self):
        self.registry = Registry(REGISTRY_DATA)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name) / 'home'
        self.home.mkdir()

    def test_resolves_os_user_ignoring_shared_checkout_path(self):
        res = resolve_active(self.registry, euid=1002, os_user='ben', home_dir=self.home, git_global_email='')
        self.assertEqual(res.id, 'ben')
        self.assertFalse(res.is_owner)
        self.assertEqual(res.adjustments, [])

    def test_resolves_owner_and_emits_only_their_adjustments(self):
        res = resolve_active(self.registry, euid=501, os_user='ada', home_dir=self.home, git_global_email='ada@example.org')
        self.assertEqual(res.id, 'ada')
        self.assertTrue(res.is_owner)
        self.assertEqual(res.adjustments, ['Ask before changing live systems.'])

    def test_empty_registry_points_to_vault_setup(self):
        res = resolve_active(Registry({'contributors': []}), euid=501, os_user='ada', home_dir=self.home, git_global_email='')
        self.assertEqual(res.id, 'unknown')
        self.assertEqual(res.source, 'empty_registry')
        self.assertFalse(res.is_owner)
        self.assertTrue(any('$vault-setup' in a for a in res.adjustments))

    def test_shared_root_fails_closed(self):
        res = resolve_active(self.registry, euid=0, os_user='root', home_dir=self.home, git_global_email='ada@example.com')
        self.assertEqual(res.id, 'unknown')
        self.assertFalse(res.is_owner)
        self.assertEqual(res.source, 'shared_root')

    def test_github_noreply_global_email_resolves_laptop_user(self):
        res = resolve_active(
            self.registry,
            euid=502,
            os_user='laptop',
            home_dir=self.home,
            git_global_email='99999+camdemo@users.noreply.github.com',
        )
        self.assertEqual(res.id, 'cam')
        self.assertFalse(res.is_owner)

    def test_conflict_between_os_user_and_global_email_fails_closed(self):
        res = resolve_active(self.registry, euid=1002, os_user='ben', home_dir=self.home, git_global_email='ada@example.com')
        self.assertEqual(res.id, 'unknown')
        self.assertIn('conflict:', res.source)

    def test_local_config_maps_custom_laptop_and_appends_adjustments(self):
        euid = os.geteuid()
        cfg_dir = self.home / '.config' / 'minetique'
        cfg_dir.mkdir(parents=True)
        cfg = cfg_dir / 'contributor.json'
        cfg.write_text(json.dumps({'id': 'cam', 'adjustments': ['Prefer short code blocks.']}))
        os.chmod(cfg, 0o600)
        res = resolve_active(self.registry, euid=euid, os_user='customuser', home_dir=self.home, git_global_email='')
        self.assertEqual(res.id, 'cam')
        self.assertEqual(len(res.adjustments), 2)
        self.assertIn('Prefer short code blocks.', res.adjustments)

        # A world-writable config is ignored.
        os.chmod(cfg, 0o666)
        res_bad = resolve_active(self.registry, euid=euid, os_user='customuser', home_dir=self.home, git_global_email='')
        self.assertEqual(res_bad.id, 'unknown')

    def test_commit_author_guard_blocks_shared_checkout_inheritance(self):
        ben = resolve_active(self.registry, euid=1002, os_user='ben', home_dir=self.home, git_global_email='')
        ok, msg = check_commit_author(self.registry, ben, 'ada@example.org')
        self.assertFalse(ok)
        self.assertIn('does not match active contributor ben', msg)

        ok_self, _ = check_commit_author(self.registry, ben, 'ben@example.com')
        self.assertTrue(ok_self)

        # An owner syncing another contributor's commit with --author is permitted.
        ada = resolve_active(self.registry, euid=501, os_user='ada', home_dir=self.home, git_global_email='')
        ok_sync, msg_sync = check_commit_author(self.registry, ada, 'cam@example.com')
        self.assertTrue(ok_sync)
        self.assertIn('owner preserving', msg_sync)

    def test_attribution_detector_distinguishes_claims_from_gates_and_paths(self):
        diff = '\n'.join([
            '+++ b/wiki/acme/notes.md',
            '+Opened /home/ada/vault and checked the file.',
            "+This live database write needs Ada's approval before running.",
            '+If Ada wants to revisit this later, reopen the loop.',
            '+Switch the activation event to page_loaded (Ada, 2026-11-19).',
            '+Ada Example approved launching the test without a holdout.',
            '+Ben decided to keep the old checkout.',
        ])
        hits = find_attribution_claims(diff, self.registry)
        self.assertEqual(sorted(cid for _, cid, _ in hits), ['ada', 'ada', 'ben'])
        self.assertTrue(any('(Ada, 2026-11-19)' in s for _, _, s in hits))
        self.assertTrue(any('approved launching' in s for _, _, s in hits))

    def test_register_contributor_builds_entries_and_rejects_duplicates(self):
        data = register_contributor(
            {'contributors': []},
            cid='dee',
            name='Dee Person',
            emails=['dee@example.com'],
            os_users=['dee'],
            owner=True,
            aliases=['DP'],
        )
        entry = data['contributors'][0]
        self.assertEqual(entry['git_author'], 'Dee Person <dee@example.com>')
        self.assertTrue(entry['owner'])
        self.assertEqual(entry['os_users'], ['dee'])
        # Too-short aliases are dropped from attribution matching, not from the registry.
        self.assertEqual(entry['aliases'], ['DP'])

        with self.assertRaises(ValueError):
            register_contributor(data, cid='dee', name='Again', emails=['other@example.com'])
        with self.assertRaises(ValueError):
            register_contributor(data, cid='eve', name='Eve', emails=['DEE@example.com'])
        with self.assertRaises(ValueError):
            register_contributor(data, cid='Bad Id', name='Eve', emails=['eve@example.com'])
        with self.assertRaises(ValueError):
            register_contributor(data, cid='eve', name='Eve', emails=[])

        with_author = register_contributor(data, cid='eve', name='Eve Later', emails=[], git_author='Eve L <eve@example.com>')
        self.assertEqual(with_author['contributors'][1]['emails'], ['eve@example.com'])

    def test_range_and_working_tree_audit_surface_credibility_signals(self):
        repo = Path(self.temp.name) / 'repo'
        repo.mkdir()
        subprocess.run(['git', '-C', str(repo), 'init', '-q', '-b', 'main'], check=True)
        for d in ['indexes', 'scripts', 'skills/demo', 'wiki/acme', 'wiki/ada']:
            (repo / d).mkdir(parents=True)
        (repo / 'indexes/entities.md').write_text('- [[wiki/acme/acme|Acme]]\n')
        (repo / 'scripts/contributors.json').write_text(json.dumps(REGISTRY_DATA))
        (repo / 'wiki/acme/acme.md').write_text('# Acme\n')
        (repo / 'wiki/ada/ada.md').write_text('# Ada\n')
        (repo / 'skills/demo/SKILL.md').write_text('# Demo\n')
        subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True)
        subprocess.run(
            ['git', '-C', str(repo), '-c', 'user.name=Ada Example', '-c', 'user.email=ada@example.com', 'commit', '-q', '-m', 'init'],
            check=True,
        )

        subprocess.run(['git', '-C', str(repo), 'checkout', '-q', '-b', 'feature'], check=True)
        (repo / 'wiki/acme/acme.md').write_text('# Acme\nUpdated metric window (Ada, 2026-11-20).\n')
        (repo / 'wiki/ada/ada.md').write_text('# Ada\nAdded by someone else.\n')
        (repo / 'skills/demo/SKILL.md').write_text('# Demo\nUpdated step.\n')
        subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True)
        subprocess.run(
            ['git', '-C', str(repo), '-c', 'user.name=Cam Demo', '-c', 'user.email=cam@example.com', 'commit', '-q', '-m', 'edits'],
            check=True,
        )

        report = audit_ranges(repo, self.registry, ['main..feature'])
        kinds = {s['kind'] for s in report['signals']}
        self.assertIn('owner-attribution-by-other', kinds)
        self.assertIn('cross-personal-context', kinds)
        self.assertIn('shared-guidance', kinds)
        areas = {a['area'] for a in report['areas']}
        self.assertIn('entity:acme', areas)
        self.assertIn('personal:ada', areas)

        # Working-tree mismatch when cam edits against the owner's repo git config.
        subprocess.run(['git', '-C', str(repo), 'config', 'user.email', 'ada@example.com'], check=True)
        (repo / 'wiki/acme/acme.md').write_text('# Acme\nAnother pending line.\n')
        cam = resolve_active(self.registry, explicit_id='cam')
        wt_report = audit_working_tree(repo, self.registry, cam)
        wt_kinds = {s['kind'] for s in wt_report['signals']}
        self.assertIn('author-mismatch', wt_kinds)


if __name__ == '__main__':
    unittest.main()
