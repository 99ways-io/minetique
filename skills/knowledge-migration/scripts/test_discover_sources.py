import json
import tempfile
import unittest
from pathlib import Path

from discover_sources import discover, looks_like_handoff, render_markdown


class DiscoverSourcesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name) / 'home'
        self.vault = self.home / 'Projects' / 'vault'

    def write(self, rel: str, text: str = 'x\n') -> Path:
        path = self.home / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def build_home(self) -> None:
        self.write('.claude/CLAUDE.md', 'Always answer in bullet points.\n')
        self.write('.claude/projects/-home-ada-app/session-1.jsonl', '{}\n')
        self.write('.claude/projects/-home-ada-app/memory/MEMORY.md', '- note\n')
        for i in range(30):
            self.write(f'.claude/projects/-home-ada-app/memory/note-{i}.md')
        self.write('.codex/AGENTS.md', 'Prefer small commits.\n')
        self.write('.codex/sessions/2026/01/05/rollout-2026-01-05T09-00-00-abc.jsonl', '{}\n')
        self.write('Notes/Personal/.obsidian/app.json', '{}\n')
        for i in range(3):
            self.write(f'Notes/Personal/page-{i}.md')
        self.write('code/app/.git/HEAD', 'ref: refs/heads/main\n')
        self.write('code/app/CLAUDE.md', 'Run the tests before committing.\n')
        self.write('code/app/.cursor/rules/style.mdc', 'Use tabs.\n')
        self.write('code/app/node_modules/pkg/CLAUDE.md', 'dependency file\n')
        self.write('Downloads/conversations.json', '[]\n')
        self.write('Downloads/chatgpt-export-2026.zip', 'zip\n')
        self.write('Downloads/vacation.zip', 'zip\n')
        self.write('Documents/Team Handoff.md', '# Handoff\n')
        self.write('Documents/philosophy.md', '# Not a handoff\n')
        for i in range(30):
            self.write(f'kb/topic-{i // 10}/page-{i}.md')
        self.write('Projects/vault/AGENTS.md', 'the vault itself\n')
        for i in range(30):
            self.write(f'Projects/vault/wiki/page-{i}.md')

    def run_discover(self) -> dict:
        return discover(self.home.resolve(), self.home.resolve(), [self.vault.resolve()], max_depth=6, budget_s=30)

    def test_finds_agent_notes_exports_and_handoffs_without_dependencies_or_vault(self):
        self.build_home()
        report = self.run_discover()
        by_path = {Path(c['path']).relative_to(self.home.resolve()).as_posix(): c for c in report['candidates']}

        self.assertEqual(by_path['.claude/CLAUDE.md']['kind'], 'agent-instructions')
        self.assertEqual(by_path['.codex/AGENTS.md']['kind'], 'agent-instructions')
        self.assertEqual(by_path['.claude/projects']['kind'], 'agent-transcripts')
        self.assertEqual(by_path['.claude/projects']['files'], 1)
        self.assertEqual(by_path['.claude/projects/-home-ada-app/memory']['kind'], 'agent-memory')
        self.assertEqual(by_path['.codex/sessions']['kind'], 'agent-transcripts')
        self.assertEqual(by_path['Notes/Personal']['kind'], 'note-vault')
        self.assertEqual(by_path['Notes/Personal']['files'], 3)
        self.assertEqual(by_path['code/app/CLAUDE.md']['kind'], 'agent-instructions')
        self.assertEqual(by_path['code/app/.cursor/rules']['kind'], 'agent-instructions')
        self.assertEqual(by_path['Downloads/conversations.json']['kind'], 'chat-export')
        self.assertEqual(by_path['Downloads/chatgpt-export-2026.zip']['kind'], 'app-export')
        self.assertEqual(by_path['Documents/Team Handoff.md']['kind'], 'handoff-document')
        self.assertEqual(by_path['kb']['kind'], 'markdown-folder')
        self.assertEqual(by_path['kb']['files'], 30)

        self.assertNotIn('code/app/node_modules/pkg/CLAUDE.md', by_path)
        self.assertNotIn('Downloads/vacation.zip', by_path)
        self.assertNotIn('Documents/philosophy.md', by_path)
        self.assertFalse(any(p.startswith('Projects/vault') for p in by_path))
        # Agent stores never count as markdown folders.
        self.assertNotIn('.claude', by_path)
        self.assertFalse(report['truncated'])

    def test_markdown_render_uses_home_shorthand_and_reads_no_contents(self):
        self.build_home()
        report = self.run_discover()
        text = render_markdown(report, self.home.resolve())
        self.assertIn('`~/.claude/CLAUDE.md`', text)
        self.assertNotIn('Always answer in bullet points', text)
        self.assertNotIn(str(self.home.resolve()), text)
        json.dumps(report)

    def test_exports_outside_download_folders_need_given_and_sensitive_names_are_flagged(self):
        self.write('code/site/data/wordpress-export.json', '{}\n')
        self.write('Downloads/2025_NL00BANK0123456789_export.csv', 'a,b\n')
        self.write('Downloads/Takeout-2026.zip', 'zip\n')
        report = self.run_discover()
        names = {Path(c['path']).name: c for c in report['candidates']}
        self.assertNotIn('wordpress-export.json', names)
        self.assertIn('Takeout-2026.zip', names)
        self.assertIn('exclude unless the owner asks', names['2025_NL00BANK0123456789_export.csv']['note'])

        given = discover((self.home / 'code').resolve(), self.home.resolve(), [], given=True)
        self.assertIn('wordpress-export.json', {Path(c['path']).name for c in given['candidates']})

    def test_identical_copies_collapse_and_handoffs_fold_into_their_folder(self):
        self.write('wt-one/AGENTS.md', 'same rules\n')
        self.write('wt-two/AGENTS.md', 'same rules\n')
        self.write('wt-three/AGENTS.md', 'different rules here\n')
        for i in range(30):
            self.write(f'kb/page-{i}.md')
        self.write('kb/decisions.md', '# Decisions\n')
        report = self.run_discover()
        agents = [c for c in report['candidates'] if Path(c['path']).name == 'AGENTS.md']
        self.assertEqual(len(agents), 2)
        self.assertTrue(any('1 identical copies elsewhere' in c['note'] for c in agents))
        kb = next(c for c in report['candidates'] if c['path'].endswith('/kb'))
        self.assertIn('includes 1 handoff-style documents', kb['note'])
        self.assertFalse(any(c['kind'] == 'handoff-document' and c['path'].endswith('decisions.md') for c in report['candidates']))

    def test_handoff_names_match_whole_words(self):
        self.assertTrue(looks_like_handoff('Q3 handover notes.docx'))
        self.assertTrue(looks_like_handoff('lessons-learned.md'))
        self.assertTrue(looks_like_handoff('SOP_billing.pdf'))
        self.assertFalse(looks_like_handoff('philosophy.md'))
        self.assertFalse(looks_like_handoff('address-book.md'))


if __name__ == '__main__':
    unittest.main()
