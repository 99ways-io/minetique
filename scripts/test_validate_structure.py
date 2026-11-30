import json
import tempfile
import unittest
from pathlib import Path

from validate_structure import audit_hygiene, validate_structure

OWNER = {
    'id': 'ada',
    'name': 'Ada Example',
    'owner': True,
    'git_author': 'Ada Example <ada@example.com>',
    'os_users': ['ada'],
    'github': ['ada-example'],
    'emails': ['ada@example.com'],
    'context_path': 'wiki/ada/ada.md',
    'adjustments': ['Keep it concise.'],
}


def _make_skill(root: Path, name: str, skill_md: str | None = None, include_yaml: bool = True) -> None:
    sdir = root / 'skills' / name
    sdir.mkdir(parents=True, exist_ok=True)
    if skill_md is None:
        skill_md = f'---\nname: {name}\ndescription: Demo.\n---\n# Demo\n'
    (sdir / 'SKILL.md').write_text(skill_md)
    if include_yaml:
        (sdir / 'agents').mkdir(exist_ok=True)
        (sdir / 'agents' / 'openai.yaml').write_text(f'interface:\n  display_name: "{name}"\n')


class StructureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ['wiki/acme', 'wiki/analytics', 'wiki/ada', 'skills', 'indexes', 'scripts']:
            (self.root / name).mkdir(parents=True)
        for name in ['AGENTS.md', 'SOUL.md', 'workflows.md', 'index.md', 'wiki/acme/acme.md', 'wiki/ada/ada.md', 'scripts/contributor.py']:
            (self.root / name).write_text('context\n')
        self.registry = self.root / 'scripts/contributors.json'
        self.registry.write_text(json.dumps({'contributors': [OWNER]}))
        self.index = self.root / 'indexes/entities.md'
        self.index.write_text('- [[wiki/acme/acme|Acme]] — employer, shared scope\n')
        for adapter in ['.agents', '.claude']:
            (self.root / adapter).mkdir()
            (self.root / adapter / 'skills').symlink_to('../skills')

    def test_shared_topics_do_not_need_entity_profiles(self):
        errors, _, entities = validate_structure(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(entities, 1)

    def test_fresh_vault_with_empty_registry_and_index_is_valid(self):
        self.registry.write_text(json.dumps({'contributors': []}))
        self.index.write_text('# Entity Index\n\nRegister entities as `- [[wiki/<slug>/<slug>|Name]]`.\n\n```\n- [[wiki/example/example|Example]]\n```\n')
        errors, _, entities = validate_structure(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(entities, 0)

    def test_registered_entity_requires_its_profile(self):
        (self.root / 'wiki/acme/acme.md').unlink()
        errors, _, _ = validate_structure(self.root)
        self.assertIn('entity missing canonical profile: wiki/acme/acme.md', errors)

    def test_type_wrapper_and_noncanonical_route_fail(self):
        (self.root / 'clients/acme').mkdir(parents=True)
        self.index.write_text('- [[clients/acme/acme|Acme]]\n')
        errors, _, _ = validate_structure(self.root)
        self.assertTrue(any('invalid canonical entity route' in e for e in errors))
        self.assertTrue(any('type wrapper must not exist' in e for e in errors))

    def test_duplicate_routes_fail(self):
        self.index.write_text('- [[wiki/acme/acme|Acme]]\n' * 2)
        errors, _, entities = validate_structure(self.root)
        self.assertIn('duplicate entity route: wiki/acme/acme', errors)
        self.assertEqual(entities, 1)

    def test_skill_adapters_must_link_the_skills_tree(self):
        (self.root / '.claude/skills').unlink()
        (self.root / '.claude/skills').mkdir()
        (self.root / '.agents/skills').unlink()
        (self.root / '.agents/skills').symlink_to('../skills/acme')
        errors, _, _ = validate_structure(self.root)
        self.assertIn('.claude/skills must be a symlink to ../skills', errors)
        self.assertIn('.agents/skills points to ../skills/acme; expected ../skills', errors)

    def test_registry_rejects_duplicates_missing_context_and_no_owner(self):
        self.registry.write_text(json.dumps({
            'contributors': [
                {**OWNER, 'owner': False, 'context_path': 'wiki/ada/missing.md'},
                {
                    'id': 'ben',
                    'name': 'Ben Sample',
                    'git_author': 'bad-format',
                    'os_users': ['ada'],
                    'emails': ['ADA@example.com'],
                    'aliases': [''],
                    'adjustments': [''],
                },
            ]
        }))
        errors, _, _ = validate_structure(self.root)
        self.assertTrue(any('missing context_path' in e for e in errors))
        self.assertTrue(any('duplicate contributor os_user' in e for e in errors))
        self.assertTrue(any('duplicate contributor email' in e for e in errors))
        self.assertTrue(any('invalid git_author' in e for e in errors))
        self.assertTrue(any('adjustments must be a list of non-empty strings' in e for e in errors))
        self.assertTrue(any('aliases must be a list of non-empty strings' in e for e in errors))
        self.assertTrue(any('"owner": true' in e for e in errors))

    def test_skills_index_parity_yaml_name_and_ds_store(self):
        (self.root / 'skills/.DS_Store').write_text('finder\n')
        _make_skill(self.root, 'demo-skill', include_yaml=False)
        _make_skill(self.root, 'renamed-skill', skill_md='---\nname: old-name\ndescription: Demo.\n---\n')
        (self.root / 'indexes/skills.md').write_text('- `skills/stale-skill/` - old\n- `skills/renamed-skill/` - renamed\n')
        errors, skills, _ = validate_structure(self.root)
        self.assertEqual(skills, 2)
        self.assertIn('skill missing agents/openai.yaml: skills/demo-skill', errors)
        self.assertIn('skill missing from indexes/skills.md: skills/demo-skill/', errors)
        self.assertIn('indexes/skills.md lists nonexistent skill: skills/stale-skill/', errors)
        self.assertTrue(any('skill frontmatter name must be' in e and 'old-name' in e for e in errors))
        self.assertFalse(any('.DS_Store' in e for e in errors))

    def test_broken_links_unknown_skill_refs_and_code_spans(self):
        _make_skill(
            self.root,
            'demo-skill',
            skill_md='---\nname: demo-skill\ndescription: Demo.\n---\n'
            'See [missing](../../wiki/nope.md) and `$phantom-skill` and `$total`.\n'
            'Format: `- [owner](../wiki/<entity>/<entity>.md)` is an example, not a link.\n',
        )
        (self.root / 'wiki/analytics/guide.md').write_text('Broken [ref](missing-peer.md).\n')
        (self.root / 'indexes/skills.md').write_text('- `skills/demo-skill/` - demo\n')
        (self.root / 'AGENTS.md').write_text('Offer [`$vault-setup`](skills/vault-setup/SKILL.md).\n')
        errors, _, _ = validate_structure(self.root)
        self.assertIn('broken relative link in skills/demo-skill/SKILL.md: ../../wiki/nope.md', errors)
        self.assertIn('broken relative link in wiki/analytics/guide.md: missing-peer.md', errors)
        self.assertIn('unknown skill reference in skills/demo-skill/SKILL.md: $phantom-skill', errors)
        self.assertIn('unknown skill reference in AGENTS.md: $vault-setup', errors)
        self.assertIn('broken relative link in AGENTS.md: skills/vault-setup/SKILL.md', errors)
        self.assertFalse(any('$total' in e for e in errors))
        self.assertFalse(any('<entity>' in e for e in errors))

    def test_audit_hygiene_flags_bloat_residue_blobs_and_oversized_skills(self):
        (self.root / 'wiki/topic/sources').mkdir(parents=True)
        (self.root / 'wiki/topic/active.md').write_text(
            '---\nstatus: in-review\n---\n## Preserved migration predecessor\n' + ('x' * 26000)
        )
        (self.root / 'wiki/topic/dump.json').write_bytes(b'0' * 1_100_000)
        (self.root / 'wiki/topic/sources/raw.md').write_text('## Preserved source detail\n' + ('x' * 30000))
        _make_skill(self.root, 'big-skill', skill_md='---\nname: big-skill\ndescription: ' + ('d' * 700) + '\n---\n')

        audit = audit_hygiene(self.root)
        self.assertEqual([p for p, _ in audit['bloated_wiki']], ['wiki/topic/active.md'])
        self.assertEqual(audit['in_review'], ['wiki/topic/active.md'])
        self.assertEqual(audit['migration_residue'], ['wiki/topic/active.md'])
        self.assertEqual([p for p, _ in audit['large_active_blobs']], ['wiki/topic/dump.json'])
        self.assertEqual([p for p, _, _ in audit['oversized_skills']], ['skills/big-skill/SKILL.md'])


if __name__ == '__main__':
    unittest.main()
