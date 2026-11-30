---
name: fetch-loom-transcript
description: Fetch transcripts, captions, and basic metadata from Loom share or embed URLs using Loom's own transcript sources. Use when you need to retrieve the text of a Loom video, convert a Loom recording into notes, analyze Loom content, save captions as VTT, or diagnose why a Loom transcript is unavailable.
---

# Fetch Loom Transcript

## Overview

Use this skill to retrieve the transcript Loom has already generated for a video. Prefer the bundled script because it handles URL parsing, Loom GraphQL calls, signed transcript asset URLs, VTT parsing, JSON fallback, and common error cases.

## Quick Start

Run:

```bash
python3 skills/fetch-loom-transcript/scripts/fetch_loom_transcript.py "https://www.loom.com/share/<id>"
```

Useful variants:

```bash
# Save timestamped Markdown.
python3 skills/fetch-loom-transcript/scripts/fetch_loom_transcript.py "$LOOM_URL" --output transcript.md

# Plain text without timestamps.
python3 skills/fetch-loom-transcript/scripts/fetch_loom_transcript.py "$LOOM_URL" --format text --no-timestamps

# Raw captions for archival or downstream processing.
python3 skills/fetch-loom-transcript/scripts/fetch_loom_transcript.py "$LOOM_URL" --format vtt --output captions.vtt
```

Supported inputs:

- `https://www.loom.com/share/<32-char-id>`
- `https://www.loom.com/embed/<32-char-id>`
- `https://www.loom.com/share/<id>?sid=...`
- raw 32-character Loom video IDs

## Workflow

1. Extract the 32-character video ID from the Loom URL.
2. Ask `https://www.loom.com/graphql` for basic video metadata with `GetVideoSSR`.
3. Ask the same GraphQL endpoint for transcript assets with `FetchVideoTranscript`.
4. Prefer `captions_source_url` because it is WebVTT and preserves cue timestamps.
5. Fall back to `source_url`, Loom's JSON transcript, when VTT is unavailable.
6. Return a timestamped transcript by default; switch to plain text only when the user asks for a clean copy.

## Manual Endpoint Shape

Use this only when debugging or when the script needs updating.

```bash
curl -s 'https://www.loom.com/graphql' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'x-loom-request-source: loom_web_45a5bd4' \
  -H 'apollographql-client-name: web' \
  -H 'apollographql-client-version: 45a5bd4' \
  --data-binary '{
    "operationName": "FetchVideoTranscript",
    "variables": {"videoId": "<VIDEO_ID>", "password": null},
    "query": "query FetchVideoTranscript($videoId: ID!, $password: String) { fetchVideoTranscript(videoId: $videoId, password: $password) { ... on VideoTranscriptDetails { video_id source_url captions_source_url } ... on GenericError { message } } }"
  }'
```

The response usually contains:

- `captions_source_url`: signed WebVTT caption URL.
- `source_url`: signed JSON transcript URL with `phrases[].ts` and `phrases[].value`.

Signed transcript URLs expire. Fetch them immediately and re-run the GraphQL request when a URL stops working.

## Error Handling

- If Loom returns `GenericError`, report the message plainly.
- A `GRAPHQL_VALIDATION_FAILED` error means Loom changed its schema; the whole query fails on one removed field (`VideoTranscriptDetails.id`, removed by 2026-10-16). Request only the asset fields the transcript needs.
- If no transcript asset URLs are returned, say the video has no available Loom transcript or captions.
- If the video is private, workspace-restricted, password-protected, deleted, or not yet processed, ask the user for access, a password, or a different URL.
- If output matters as evidence, preserve timestamps. Loom transcripts are auto-generated and can contain recognition errors.

## Script

`scripts/fetch_loom_transcript.py` is intentionally dependency-free and safe to run in most agent environments. Read or patch it only when Loom changes its response shape or when a task needs a new output format.
