"""Print the readable content of raw transcript lines named by a condensed-transcript locator.

Usage: python3 -I rawline.py <archive_root> <source-relpath> <line> [<end-line>]
<source-relpath> is the `source:` header of a condensed transcript; lines are 1-based.
"""
import io, json, os, subprocess, sys
from contextlib import contextmanager

try:
    from compression import zstd
except ImportError:
    zstd = None


@contextmanager
def opn(path):
    if not path.endswith(".zst"):
        with open(path, encoding="utf-8") as f:
            yield f
    elif zstd is not None:
        with io.TextIOWrapper(zstd.open(path, "rb"), encoding="utf-8") as f:
            yield f
    else:
        proc = subprocess.Popen(["zstd", "-dc", "--", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stream = io.TextIOWrapper(proc.stdout, encoding="utf-8")
        try:
            yield stream
            for _ in stream:
                pass
            if proc.wait() != 0:
                raise ValueError(f"zstd decompression failed: {path}")
        finally:
            stream.close()
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
            proc.stderr.close()


def text(x):
    if isinstance(x, str):
        return x
    if isinstance(x, list):
        return "\n".join(text(i) for i in x)
    if isinstance(x, dict):
        for k in ("text", "output", "content", "arguments", "input", "message"):
            if k in x:
                return text(x[k])
        return json.dumps(x, ensure_ascii=False)
    return str(x)


def main():
    root, rel, a = sys.argv[1], sys.argv[2], int(sys.argv[3])
    b = int(sys.argv[4]) if len(sys.argv) > 4 else a
    with opn(os.path.join(root, rel)) as f:
        for i, line in enumerate(f, 1):
            if i < a:
                continue
            if i > b:
                break
            o = json.loads(line)
            p = o.get("payload") or o.get("message") or o
            kind = f"{p.get('type', '')} {p.get('role', '')}" if isinstance(p, dict) else ""
            print(f"--- L{i} {o.get('timestamp', '')} {o.get('type')} {kind}")
            print(text(p.get("content") if isinstance(p, dict) and "content" in p else p))


if __name__ == "__main__":
    main()
