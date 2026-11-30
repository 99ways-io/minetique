import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from convert_chat_export import convert

CHATGPT = [
    {
        'conversation_id': 'aaaa1111-bbbb',
        'title': 'Pricing page review',
        'create_time': 1767600000.0,
        'update_time': 1767603600.0,
        'current_node': 'n4',
        'mapping': {
            'root': {'id': 'root', 'message': None, 'parent': None, 'children': ['n0']},
            'n0': {'id': 'n0', 'parent': 'root', 'children': ['n1'], 'message': {
                'author': {'role': 'system'}, 'create_time': None,
                'content': {'content_type': 'text', 'parts': ['You are helpful.']},
                'metadata': {'is_visually_hidden_from_conversation': True}}},
            'n1': {'id': 'n1', 'parent': 'n0', 'children': ['n2', 'n2b'], 'message': {
                'author': {'role': 'user'}, 'create_time': 1767600060.0,
                'content': {'content_type': 'text', 'parts': ['Keep the annual plan first. We decided that in March.']}}},
            'n2b': {'id': 'n2b', 'parent': 'n1', 'children': [], 'message': {
                'author': {'role': 'assistant'}, 'create_time': 1767600070.0,
                'content': {'content_type': 'text', 'parts': ['ABANDONED BRANCH']}}},
            'n2': {'id': 'n2', 'parent': 'n1', 'children': ['n3'], 'message': {
                'author': {'role': 'assistant'}, 'create_time': 1767600080.0,
                'content': {'content_type': 'text', 'parts': ['Noted. ' + 'x' * 50]}}},
            'n3': {'id': 'n3', 'parent': 'n2', 'children': ['n4'], 'message': {
                'author': {'role': 'tool'}, 'create_time': 1767600090.0,
                'content': {'content_type': 'text', 'parts': ['tool output']}}},
            'n4': {'id': 'n4', 'parent': 'n3', 'children': [], 'message': {
                'author': {'role': 'user'}, 'create_time': 1767600100.0,
                'content': {'content_type': 'multimodal_text', 'parts': [{'asset_pointer': 'file-1'}, 'And the screenshot?']}}},
        },
    },
    {
        'conversation_id': 'old00000',
        'title': 'Old chat',
        'create_time': 1600000000.0,
        'update_time': 1600000000.0,
        'current_node': 'm1',
        'mapping': {'m1': {'id': 'm1', 'parent': None, 'children': [], 'message': {
            'author': {'role': 'user'}, 'create_time': 1600000000.0,
            'content': {'content_type': 'text', 'parts': ['old question']}}}},
    },
]

CLAUDE = [
    {
        'uuid': 'cccc2222-dddd',
        'name': 'Hiring plan',
        'created_at': '2026-01-10T08:00:00.000000Z',
        'updated_at': '2026-01-10T09:00:00.000000Z',
        'chat_messages': [
            {'sender': 'human', 'text': 'Draft the plan. Budget is fixed at two hires.', 'created_at': '2026-01-10T08:00:05Z'},
            {'sender': 'assistant', 'text': '', 'content': [{'type': 'text', 'text': 'Here is a draft.'}, {'type': 'tool_use'}],
             'created_at': '2026-01-10T08:00:30Z'},
        ],
    },
    {'uuid': 'empty', 'name': 'Empty', 'created_at': '2026-01-11T08:00:00Z', 'chat_messages': []},
]


class ConvertChatExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)

    def write_json(self, name: str, data) -> Path:
        path = self.dir / name
        path.write_text(json.dumps(data))
        return path

    def test_chatgpt_follows_active_branch_and_skips_hidden_system_and_tool_turns(self):
        out = self.dir / 'out'
        rows = convert(self.write_json('conversations.json', CHATGPT), out, since='2026-01-01', assistant_chars=20)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['user_turns'], 2)
        text = (out / rows[0]['file']).read_text()
        self.assertIn('## USER [M1 2026-01-05T08:01:00Z]', text)
        self.assertIn('Keep the annual plan first. We decided that in March.', text)
        self.assertIn('more characters trimmed', text)
        self.assertIn('[non-text part]', text)
        self.assertIn('And the screenshot?', text)
        self.assertNotIn('ABANDONED BRANCH', text)
        self.assertNotIn('You are helpful.', text)
        self.assertNotIn('tool output', text)
        index = (out / 'index.tsv').read_text().splitlines()
        self.assertEqual(index[0].split('\t'), ['key', 'format', 'created', 'updated', 'messages', 'user_turns', 'file'])
        self.assertNotIn('Pricing page review', '\n'.join(index))

    def test_claude_export_from_zip_uses_content_fallback_and_skips_empty_conversations(self):
        zpath = self.dir / 'data-export.zip'
        with zipfile.ZipFile(zpath, 'w') as zf:
            zf.writestr('export/conversations.json', json.dumps(CLAUDE))
            zf.writestr('export/users.json', '[]')
        out = self.dir / 'claude'
        rows = convert(zpath, out)
        self.assertEqual([r['format'] for r in rows], ['claude'])
        text = (out / rows[0]['file']).read_text()
        self.assertIn('## USER [M1 2026-01-10T08:00:05Z]', text)
        self.assertIn('Budget is fixed at two hires.', text)
        self.assertIn('## ASSISTANT [M2 2026-01-10T08:00:30Z]', text)
        self.assertIn('Here is a draft.', text)

    def test_unknown_format_is_rejected(self):
        with self.assertRaises(ValueError):
            convert(self.write_json('conversations.json', [{'messages': []}]), self.dir / 'x')


if __name__ == '__main__':
    unittest.main()
