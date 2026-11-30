#!/usr/bin/env python3
"""Fetch a Loom transcript using Loom's public web GraphQL transcript flow."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


GRAPHQL_URL = "https://www.loom.com/graphql"
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "x-loom-request-source": "loom_web_45a5bd4",
    "apollographql-client-name": "web",
    "apollographql-client-version": "45a5bd4",
}


@dataclass
class Cue:
    start: float
    end: float | None
    text: str


class LoomTranscriptError(RuntimeError):
    pass


def extract_video_id(value: str) -> str:
    value = value.strip()
    if re.fullmatch(r"[a-fA-F0-9]{32}", value):
        return value.lower()

    match = re.search(r"loom\.com/(?:share|embed)/([a-fA-F0-9]{32})", value)
    if match:
        return match.group(1).lower()

    raise LoomTranscriptError("Could not find a 32-character Loom video ID in the input.")


def http_json(url: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = HEADERS if payload is not None else {"Accept": "application/json"}
    request = urllib.request.Request(url, data=data, headers=headers, method="POST" if payload else "GET")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise LoomTranscriptError(f"HTTP {exc.code} from {url}: {detail[:300]}") from exc
    except urllib.error.URLError as exc:
        raise LoomTranscriptError(f"Network error while requesting {url}: {exc.reason}") from exc

    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise LoomTranscriptError(f"Expected JSON from {url}, got: {body[:300]}") from exc


def http_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"Accept": "text/vtt,text/plain,*/*"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8-sig")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise LoomTranscriptError(f"HTTP {exc.code} while downloading transcript asset: {detail[:300]}") from exc
    except urllib.error.URLError as exc:
        raise LoomTranscriptError(f"Network error while downloading transcript asset: {exc.reason}") from exc


def graphql(operation_name: str, variables: dict[str, Any], query: str) -> dict[str, Any]:
    response = http_json(
        GRAPHQL_URL,
        {
            "operationName": operation_name,
            "variables": variables,
            "query": query,
        },
    )
    if response.get("errors"):
        message = response["errors"][0].get("message", "Unknown GraphQL error")
        raise LoomTranscriptError(message)
    return response.get("data") or {}


def fetch_metadata(video_id: str, password: str | None) -> dict[str, Any]:
    query = (
        "query GetVideoSSR($id: ID!, $password: String) { "
        "getVideo(id: $id, password: $password) { "
        "... on RegularUserVideo { id name description createdAt owner { display_name } } "
        "} }"
    )
    data = graphql("GetVideoSSR", {"id": video_id, "password": password}, query)
    return data.get("getVideo") or {}


def fetch_transcript_details(video_id: str, password: str | None) -> dict[str, Any]:
    query = (
        "query FetchVideoTranscript($videoId: ID!, $password: String) { "
        "fetchVideoTranscript(videoId: $videoId, password: $password) { "
        "... on VideoTranscriptDetails { video_id source_url captions_source_url } "
        "... on GenericError { message } "
        "} }"
    )
    data = graphql("FetchVideoTranscript", {"videoId": video_id, "password": password}, query)
    details = data.get("fetchVideoTranscript") or {}
    if details.get("message"):
        raise LoomTranscriptError(details["message"])
    return details


def parse_timestamp(value: str) -> float:
    hours, minutes, seconds = value.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def format_timestamp(seconds: float) -> str:
    total = int(seconds)
    hours = total // 3600
    minutes = (total % 3600) // 60
    secs = total % 60
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def clean_vtt_text(text: str) -> str:
    text = re.sub(r"</?v(?:\s+[^>]*)?>", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(re.sub(r"\s+", " ", text)).strip()


def parse_vtt(content: str) -> list[Cue]:
    cues: list[Cue] = []
    lines = content.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if "-->" not in line:
            i += 1
            continue

        start_raw, end_raw = [part.strip().split()[0] for part in line.split("-->", 1)]
        i += 1
        text_lines: list[str] = []
        while i < len(lines) and lines[i].strip():
            text_lines.append(lines[i].strip())
            i += 1

        text = clean_vtt_text(" ".join(text_lines))
        if text:
            cues.append(Cue(start=parse_timestamp(start_raw), end=parse_timestamp(end_raw), text=text))
    return cues


def parse_json_transcript(content: str) -> list[Cue]:
    try:
        payload = json.loads(content)
    except json.JSONDecodeError as exc:
        raise LoomTranscriptError("JSON transcript asset was not valid JSON.") from exc

    phrases = payload.get("phrases") if isinstance(payload, dict) else payload
    if not isinstance(phrases, list):
        raise LoomTranscriptError("JSON transcript did not contain a recognizable phrase list.")

    cues: list[Cue] = []
    for item in phrases:
        if not isinstance(item, dict):
            continue
        text = str(item.get("value") or "").strip()
        if not text:
            continue
        start = float(item.get("ts") or item.get("start") or 0)
        cues.append(Cue(start=start, end=None, text=text))
    return cues


def render_markdown(metadata: dict[str, Any], video_id: str, cues: list[Cue], with_timestamps: bool) -> str:
    lines = [f"# {metadata.get('name') or 'Loom transcript'}", ""]
    owner = (metadata.get("owner") or {}).get("display_name")
    if owner:
        lines.append(f"Author: {owner}")
    if metadata.get("createdAt"):
        lines.append(f"Created: {metadata['createdAt']}")
    lines.append(f"Video ID: {video_id}")
    lines.append("")

    for cue in cues:
        if with_timestamps:
            lines.append(f"[{format_timestamp(cue.start)}] {cue.text}")
        else:
            lines.append(cue.text)
    return "\n".join(lines).rstrip() + "\n"


def render_text(cues: list[Cue], with_timestamps: bool) -> str:
    if with_timestamps:
        return "\n".join(f"[{format_timestamp(cue.start)}] {cue.text}" for cue in cues).rstrip() + "\n"
    return "\n\n".join(cue.text for cue in cues).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch a transcript from a Loom share/embed URL.")
    parser.add_argument("loom_url_or_id", help="Loom share URL, embed URL, or raw 32-character video ID")
    parser.add_argument("--password", help="Password for password-protected Loom videos")
    parser.add_argument("--format", choices=["markdown", "text", "json", "vtt"], default="markdown")
    parser.add_argument("--source", choices=["auto", "vtt", "json"], default="auto", help="Transcript source preference")
    parser.add_argument("--no-timestamps", action="store_true", help="Omit timestamps in markdown/text output")
    parser.add_argument("--output", type=Path, help="Write output to this file instead of stdout")
    args = parser.parse_args()

    try:
        video_id = extract_video_id(args.loom_url_or_id)
        metadata = fetch_metadata(video_id, args.password)
        details = fetch_transcript_details(video_id, args.password)

        vtt_url = details.get("captions_source_url")
        json_url = details.get("source_url")
        if not vtt_url and not json_url:
            raise LoomTranscriptError("No Loom transcript or captions are available for this video.")

        if args.format == "vtt":
            if not vtt_url:
                raise LoomTranscriptError("No WebVTT captions are available for this video.")
            output = http_text(vtt_url)
        elif args.format == "json":
            if not json_url:
                raise LoomTranscriptError("No JSON transcript is available for this video.")
            output = http_text(json_url)
        else:
            if args.source in ("auto", "vtt") and vtt_url:
                cues = parse_vtt(http_text(vtt_url))
            elif args.source in ("auto", "json") and json_url:
                cues = parse_json_transcript(http_text(json_url))
            else:
                raise LoomTranscriptError(f"No {args.source} transcript source is available for this video.")

            if not cues:
                raise LoomTranscriptError("Transcript source was found, but no transcript text could be parsed.")

            with_timestamps = not args.no_timestamps
            if args.format == "markdown":
                output = render_markdown(metadata, video_id, cues, with_timestamps)
            else:
                output = render_text(cues, with_timestamps)

        if args.output:
            args.output.write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
        return 0
    except LoomTranscriptError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
