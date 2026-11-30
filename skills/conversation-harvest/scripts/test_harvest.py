"""Behavior checks for transcript inventory and condensation, on synthetic Codex and Claude transcripts."""

import contextlib
import csv
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from harvest import run

PARENT, FORK, CLAUDE, LATE = "11111111-aaaa", "22222222-bbbb", "33333333-cccc", "44444444-dddd"
LONG_ASK = "Please audit the experiment exposure event for the checkout page and explain the denominator."
LONG_ANSWER = "The exposure event fires before the variant renders, so the denominator includes visitors who never saw it."


def codex_line(ts, typ, payload):
    return json.dumps({"timestamp": ts, "type": typ, "payload": payload})


def codex_msg(ts, role, *texts):
    kind = "input_text" if role == "user" else "output_text"
    return codex_line(ts, "response_item", {"type": "message", "role": role, "content": [{"type": kind, "text": t} for t in texts]})


class HarvestTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = os.path.join(self.scratch.name, "archive")
        self.out = os.path.join(self.scratch.name, "out")
        self.write(f"mac/.codex/sessions/2026/01/01/rollout-2026-01-01T10-00-00-{PARENT}.jsonl", [
            codex_line("2026-01-01T10:00:00Z", "session_meta", {"id": PARENT, "timestamp": "2026-01-01T10:00:00Z", "cwd": "/repo"}),
            codex_msg("2026-01-01T10:00:01Z", "user", "<environment_context><cwd>/repo</cwd></environment_context>", LONG_ASK),
            codex_line("2026-01-01T10:00:02Z", "response_item", {"type": "function_call", "name": "exec_command", "arguments": json.dumps({"cmd": "git push origin main"})}),
            codex_line("2026-01-01T10:00:03Z", "response_item", {"type": "function_call_output", "output": "Process exited with code 1\nrejected"}),
            codex_msg("2026-01-01T10:00:04Z", "assistant", LONG_ANSWER),
        ])
        self.write(f"mac/.codex/sessions/2026/01/02/rollout-2026-01-02T10-00-00-{FORK}.jsonl", [
            codex_line("2026-01-02T10:00:00Z", "session_meta", {"id": FORK, "timestamp": "2026-01-02T10:00:00Z", "cwd": "/repo", "forked_from_id": PARENT}),
            codex_msg("2026-01-01T10:00:01Z", "user", LONG_ASK),
            codex_msg("2026-01-01T10:00:04Z", "assistant", LONG_ANSWER),
            codex_msg("2026-01-02T10:00:05Z", "user", "Now write it up for the client."),
            codex_msg("2026-01-02T10:00:06Z", "user", '<in-app-browser-context source="ambient">tab: shop.example</in-app-browser-context>\nKeep the hero image; drop the second carousel.'),
        ])
        self.write(f"server/claude/projects/-home-ada-repo/{CLAUDE}.jsonl", [
            json.dumps({"type": "user", "timestamp": "2026-01-03T09:00:00Z", "cwd": "/home/ada/repo", "sessionId": CLAUDE, "entrypoint": "claude-desktop",
                        "message": {"role": "user", "content": [{"type": "text", "text": "<system-reminder>You are in a worktree.</system-reminder>"},
                                                                  {"type": "text", "text": "Never use the web UI for this platform; use the MCP server."}]}}),
            json.dumps({"type": "assistant", "timestamp": "2026-01-03T09:00:05Z",
                        "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": "wiki/acme/acme.md"}},
                                                {"type": "text", "text": "Done."}]}}),
        ])
        self.write(f"server/claude/projects/-home-ada-repo/{LATE}.jsonl", [
            json.dumps({"type": "user", "timestamp": "2026-02-01T09:00:00Z", "cwd": "/home/ada/repo", "sessionId": LATE,
                        "message": {"role": "user", "content": "This session started after the cutoff."}}),
        ])

    def test_resumed_claude_session_keeps_its_own_key(self):
        self.write("server/claude/projects/-home-ada-repo/55555555-eeee.jsonl", [
            json.dumps({"type": "user", "timestamp": "2026-01-05T09:00:00Z", "cwd": "/home/ada/repo", "sessionId": CLAUDE,
                        "message": {"role": "user", "content": "Continue the platform review from yesterday with the new export."}}),
        ])
        run(self.root, self.out, cutoff="2026-01-15T00:00:00Z")
        rows = self.manifest()
        self.assertIn("server-claude-55555555-eeee", rows)
        self.assertEqual(rows["server-claude-55555555-eeee"]["forked_from"], CLAUDE)
        self.assertEqual(rows[f"server-claude-{CLAUDE}"]["user_turns"], "1")

    def write(self, rel, lines):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write("\n".join(lines) + "\n")

    def manifest(self):
        with open(os.path.join(self.out, "manifest.tsv")) as f:
            return {r["key"]: r for r in csv.DictReader(f, delimiter="\t")}

    def condensed(self, key):
        with open(os.path.join(self.out, "condensed", key + ".md")) as f:
            return f.read()

    def test_condenses_turns_and_drops_injected_context(self):
        run(self.root, self.out, cutoff="2026-01-15T00:00:00Z")
        rows = self.manifest()
        parent = self.condensed(f"mac-codex-{PARENT}")
        self.assertIn(LONG_ASK, parent)
        self.assertNotIn("environment_context", parent)
        self.assertIn("ERROR", parent)  # failed push kept
        self.assertIn("$ git push origin main", parent)
        claude = self.condensed(f"server-claude-{CLAUDE}")
        self.assertIn("Never use the web UI", claude)
        self.assertNotIn("You are in a worktree", claude)
        self.assertIn("EDITS: wiki/acme/acme.md", claude)
        self.assertEqual(rows[f"server-claude-{CLAUDE}"]["user_turns"], "1")

    def test_collapses_replayed_fork_history(self):
        run(self.root, self.out, cutoff="2026-01-15T00:00:00Z")
        rows = self.manifest()
        fork = self.condensed(f"mac-codex-{FORK}")
        self.assertEqual(rows[f"mac-codex-{FORK}"]["forked_from"], PARENT)
        self.assertEqual(rows[f"mac-codex-{FORK}"]["user_turns"], "2")
        self.assertIn("Keep the hero image", fork)
        self.assertNotIn("tab: shop.example", fork)
        self.assertIn("inherited from an earlier session omitted", fork)
        self.assertNotIn(LONG_ASK, fork)

    def test_cutoff_excludes_later_sessions(self):
        run(self.root, self.out, cutoff="2026-01-15T00:00:00Z")
        rows = self.manifest()
        self.assertEqual(rows[f"server-claude-{LATE}"]["user_turns"], "0")
        self.assertEqual(rows[f"server-claude-{LATE}"]["events_after_cutoff"], "1")
        self.assertFalse(os.path.exists(os.path.join(self.out, "condensed", f"server-claude-{LATE}.md")))

    def test_answers_to_agent_questions_are_human_turns(self):
        self.write("server/claude/projects/-home-ada-repo/66666666-ffff.jsonl", [
            json.dumps({"type": "user", "timestamp": "2026-01-06T09:00:00Z", "cwd": "/home/ada/repo", "sessionId": "66666666-ffff",
                        "message": {"role": "user", "content": "Draft the partner disclosure for the vendor review."}}),
            json.dumps({"type": "assistant", "timestamp": "2026-01-06T09:00:05Z",
                        "message": {"content": [{"type": "tool_use", "name": "AskUserQuestion", "input": {"questions": [{"question": "Is the listing accurate?"}]}}]}}),
            json.dumps({"type": "user", "timestamp": "2026-01-06T09:01:00Z", "message": {"role": "user", "content": [
                {"type": "tool_result", "content": 'Your questions have been answered: "Is the listing accurate?"="It is inaccurate". You can now continue with these answers in mind.'}]}}),
        ])
        run(self.root, self.out, cutoff="2026-01-15T00:00:00Z")
        text = self.condensed("server-claude-66666666-ffff")
        self.assertIn('[answered] "Is the listing accurate?"="It is inaccurate".', text)
        self.assertNotIn("You can now continue", text)
        self.assertEqual(self.manifest()["server-claude-66666666-ffff"]["user_turns"], "2")

    def test_previous_manifest_skips_unchanged_and_reopens_changed_sessions(self):
        first = run(self.root, os.path.join(self.scratch.name, "first"), cutoff="2026-01-15T00:00:00Z")
        previous = os.path.join(self.scratch.name, "first", "manifest.tsv")
        with open(os.path.join(self.root, f"server/claude/projects/-home-ada-repo/{CLAUDE}.jsonl"), "a") as f:
            f.write(json.dumps({"type": "user", "timestamp": "2026-01-04T09:00:00Z", "message": {"role": "user", "content": "A new follow-up question about the same subject."}}) + "\n")
        run(self.root, self.out, cutoff="2026-01-15T00:00:00Z", previous=previous)
        rows = self.manifest()
        self.assertTrue(first)
        self.assertEqual(rows[f"mac-codex-{PARENT}"]["status"], "unchanged")
        self.assertFalse(os.path.exists(os.path.join(self.out, "condensed", f"mac-codex-{PARENT}.md")))
        self.assertEqual(rows[f"server-claude-{CLAUDE}"]["status"], "grown")
        grown = self.condensed(f"server-claude-{CLAUDE}")
        self.assertIn("A new follow-up question", grown)
        self.assertIn("Never use the web UI", grown)

    def test_independent_prompts_with_the_same_opening_both_survive(self):
        prefix = "Review this approved implementation carefully. " * 30
        for sid, ending in (("55555555-eeee", "Keep the carousel."), ("66666666-ffff", "Remove the carousel.")):
            self.write(f"server/claude/projects/-home-ada-repo/{sid}.jsonl", [
                json.dumps({"type": "user", "timestamp": "2026-01-05T09:00:00Z", "cwd": "/repo", "sessionId": sid,
                            "message": {"content": prefix + ending}}),
            ])
        run(self.root, self.out)
        self.assertIn("Keep the carousel.", self.condensed("server-claude-55555555-eeee"))
        self.assertIn("Remove the carousel.", self.condensed("server-claude-66666666-ffff"))

    def test_identical_prompts_in_independent_sessions_are_separate_occasions(self):
        self.write("server/claude/projects/-home-ada-repo/55555555-eeee.jsonl", [
            json.dumps({"type": "user", "timestamp": "2026-01-05T09:00:00Z", "cwd": "/repo", "sessionId": "55555555-eeee",
                        "message": {"content": LONG_ASK}}),
        ])
        run(self.root, self.out)
        self.assertIn(LONG_ASK, self.condensed("server-claude-55555555-eeee"))

    def test_long_human_turn_and_final_answer_are_complete(self):
        question = "x" * 16000 + " FINAL USER CORRECTION"
        answer = "y" * 5000 + " UNRESOLVED DELIVERY"
        self.write("server/claude/projects/-home-ada-repo/55555555-eeee.jsonl", [
            json.dumps({"type": role, "timestamp": "2026-01-05T09:00:00Z", "cwd": "/repo", "sessionId": "55555555-eeee",
                        "message": {"content": [{"type": "text", "text": body}]}})
            for role, body in (("user", question), ("assistant", answer))
        ])
        run(self.root, self.out)
        result = self.condensed("server-claude-55555555-eeee")
        self.assertIn(question, result)
        self.assertIn(answer, result)

    def test_legacy_codex_messages_survive_and_reasoning_does_not(self):
        self.write("mac/rollout-2026-01-05T09-00-00-55555555-eeee.jsonl", [
            codex_line("2026-01-05T09:00:00Z", "session_meta", {"id": "55555555-eeee", "cwd": "/repo"}),
            codex_line("2026-01-05T09:00:01Z", "event_msg", {"type": "user_message", "message": "Original legacy request"}),
            codex_line("2026-01-05T09:00:02Z", "event_msg", {"type": "item_completed", "item": {"type": "AgentMessage", "text": "Visible legacy answer"}}),
            codex_line("2026-01-05T09:00:03Z", "response_item", {"type": "message", "role": "assistant", "channel": "analysis", "content": [{"type": "output_text", "text": "PRIVATE REASONING"}]}),
        ])
        run(self.root, self.out)
        result = self.condensed("mac-codex-55555555-eeee")
        self.assertIn("Original legacy request", result)
        self.assertIn("Visible legacy answer", result)
        self.assertNotIn("PRIVATE REASONING", result)

    def test_mixed_claude_tool_result_keeps_human_text(self):
        self.write("server/claude/projects/-home-ada-repo/55555555-eeee.jsonl", [
            json.dumps({"type": "user", "timestamp": "2026-01-05T09:00:00Z", "cwd": "/repo", "sessionId": "55555555-eeee",
                        "message": {"content": [{"type": "tool_result", "content": "tool output"},
                                                {"type": "text", "text": "The result is wrong; preserve this correction."}]}}),
        ])
        run(self.root, self.out)
        self.assertIn("preserve this correction", self.condensed("server-claude-55555555-eeee"))

    def test_attachment_locators_and_request_whitespace_are_preserved(self):
        request = "  # Files mentioned by the user:\n## source.md: /private/archive/source.md\n\n## My request for Codex:\nKeep this source.\n"
        self.write("mac/rollout-55555555-eeee.jsonl", [
            codex_line("2026-01-05T09:00:00Z", "session_meta", {"id": "55555555-eeee", "cwd": "/repo"}),
            codex_msg("2026-01-05T09:00:01Z", "user", request),
        ])
        run(self.root, self.out)
        self.assertIn(request, self.condensed("mac-codex-55555555-eeee"))

    def test_caveat_opening_is_not_assumed_to_be_runtime_context(self):
        self.write("mac/rollout-55555555-eeee.jsonl", [
            codex_line("2026-01-05T09:00:00Z", "session_meta", {"id": "55555555-eeee", "cwd": "/repo"}),
            codex_msg("2026-01-05T09:00:01Z", "user", "Caveat: this only applies to the current client."),
        ])
        run(self.root, self.out)
        self.assertIn("Caveat: this only applies", self.condensed("mac-codex-55555555-eeee"))

    def test_request_after_agents_block_survives(self):
        self.write("mac/rollout-55555555-eeee.jsonl", [
            codex_line("2026-01-05T09:00:00Z", "session_meta", {"id": "55555555-eeee", "cwd": "/repo"}),
            codex_msg("2026-01-05T09:00:01Z", "user", "# AGENTS.md instructions\n<INSTRUCTIONS>context</INSTRUCTIONS>\n\nKeep the independent request."),
        ])
        run(self.root, self.out)
        self.assertIn("Keep the independent request.", self.condensed("mac-codex-55555555-eeee"))

    def test_assistant_only_followup_reopens_the_original_request(self):
        first_dir = os.path.join(self.scratch.name, "first")
        run(self.root, first_dir)
        path = os.path.join(self.root, f"server/claude/projects/-home-ada-repo/{CLAUDE}.jsonl")
        with open(path, "a") as f:
            f.write(json.dumps({"type": "assistant", "timestamp": "2026-01-05T09:00:00Z",
                                "message": {"content": [{"type": "text", "text": "Later delivery failed."}]}}) + "\n")
        run(self.root, self.out, previous=os.path.join(first_dir, "manifest.tsv"))
        result = self.condensed(f"server-claude-{CLAUDE}")
        self.assertIn("Never use the web UI", result)
        self.assertIn("Later delivery failed", result)

    def test_same_size_rewrite_is_not_unchanged(self):
        first_dir = os.path.join(self.scratch.name, "first")
        run(self.root, first_dir)
        path = os.path.join(self.root, f"server/claude/projects/-home-ada-repo/{CLAUDE}.jsonl")
        with open(path) as f:
            old = f.read()
        with open(path, "w") as f:
            f.write(old.replace("Done.", "Fail."))
        run(self.root, self.out, previous=os.path.join(first_dir, "manifest.tsv"))
        self.assertNotEqual(self.manifest()[f"server-claude-{CLAUDE}"]["status"], "unchanged")
        self.assertIn("Fail.", self.condensed(f"server-claude-{CLAUDE}"))

    def test_fractional_timestamp_after_cutoff_is_excluded(self):
        self.write("server/claude/projects/-home-ada-repo/55555555-eeee.jsonl", [
            json.dumps({"type": "user", "timestamp": "2026-01-15T00:00:00.001Z", "cwd": "/repo", "sessionId": "55555555-eeee",
                        "message": {"content": "Past the cutoff"}}),
        ])
        run(self.root, self.out, cutoff="2026-01-15T00:00:00Z")
        self.assertEqual(self.manifest()["server-claude-55555555-eeee"]["user_turns"], "0")

    def test_fork_with_only_a_new_outcome_keeps_its_request_context(self):
        path = f"mac/.codex/sessions/2026/01/02/rollout-2026-01-02T10-00-00-{FORK}.jsonl"
        self.write(path, [
            codex_line("2026-01-02T10:00:00Z", "session_meta", {"id": FORK, "cwd": "/repo", "forked_from_id": PARENT}),
            codex_msg("2026-01-01T10:00:01Z", "user", LONG_ASK),
            codex_msg("2026-01-01T10:00:04Z", "assistant", LONG_ANSWER),
            codex_msg("2026-01-02T10:00:05Z", "assistant", "The live deployment later failed."),
        ])
        run(self.root, self.out)
        self.assertEqual(self.manifest()[f"mac-codex-{FORK}"]["user_turns"], "0")
        result = self.condensed(f"mac-codex-{FORK}")
        self.assertIn(LONG_ASK, result)
        self.assertIn("live deployment later failed", result)

    def test_same_output_directory_does_not_leave_stale_condensed_files(self):
        run(self.root, self.out)
        previous = os.path.join(self.scratch.name, "previous.tsv")
        shutil.copyfile(os.path.join(self.out, "manifest.tsv"), previous)
        run(self.root, self.out, previous=previous)
        self.assertFalse(os.path.exists(os.path.join(self.out, "condensed", f"mac-codex-{PARENT}.md")))

    def test_missing_previous_manifest_runs_as_first_harvest(self):
        missing = os.path.join(self.scratch.name, "wiki", "learning-system", "conversation-harvest-manifest.tsv")
        note = io.StringIO()
        with contextlib.redirect_stderr(note):
            rows = run(self.root, self.out, cutoff="2026-01-15T00:00:00Z", previous=missing)
        self.assertIn("No previous manifest", note.getvalue())
        self.assertTrue(rows)
        self.assertEqual({r["status"] for r in rows}, {"new"})
        self.assertIn(LONG_ASK, self.condensed(f"mac-codex-{PARENT}"))

    def test_header_only_manifest_runs_as_first_harvest(self):
        manifest = os.path.join(self.scratch.name, "conversation-harvest-manifest.tsv")
        with open(manifest, "w") as f:
            f.write("\t".join(["key", "tool", "host", "created", "last_event", "bytes", "source_sha256", "cutoff",
                               "parser_sha256", "user_turns", "batch", "verdict"]) + "\n")
        rows = run(self.root, self.out, cutoff="2026-01-15T00:00:00Z", previous=manifest)
        self.assertEqual({r["status"] for r in rows}, {"new"})

    def test_malformed_source_is_not_reported_as_successful(self):
        self.write("mac/rollout-broken.jsonl", ["not JSON"])
        with self.assertRaisesRegex(ValueError, "malformed JSON"):
            run(self.root, self.out)

    @unittest.skipUnless(shutil.which("zstd"), "zstd CLI unavailable")
    def test_truncated_compressed_source_fails(self):
        payload = codex_msg("2026-01-05T09:00:00Z", "user", LONG_ASK) + "\n"
        compressed = subprocess.check_output(["zstd", "-q", "-c"], input=payload.encode())
        path = os.path.join(self.root, "mac", "rollout-truncated.jsonl.zst")
        with open(path, "wb") as f:
            f.write(compressed[:-1])
        with self.assertRaises((ValueError, EOFError)):
            run(self.root, self.out)


if __name__ == "__main__":
    unittest.main()
