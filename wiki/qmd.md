---
type: entity
status: active
created: 2026-11-30
updated: 2026-11-30
tags: [entity, retrieval, search, tooling]
---

# qmd

Local markdown search (BM25, vector, and reranked hybrid) that [[workflows]] names for retrieval when wording is uncertain. It is optional: small vaults route well from `index.md` alone. Each machine keeps its own index, so record in the contributor's personal page whether qmd is installed there.

- Indexes are named and machine-local. A named index can hold the collections while the default index stays empty, which makes the next agent see "No collections" and re-add only part of the vault. Check which index holds the collections before querying.
- Mutate indexes sequentially: parallel `collection add` calls can each report success and still drop collections.
- `collection add` takes directories only, and recursive root indexing pulls in the gitignored `files/` tree. Add `wiki/` and `skills/` as collections and the root markdown files with a mask (`qmd collection add . --mask "*.md"`).
- For canonical pages and exact terms, start with BM25 `qmd search`: lexical ranking surfaces the canonical page first more reliably than vector search or reranked hybrid `qmd query`. Structured `lex:`, `vec:` and `hyde:` queries work best; short pages such as open-loop lists need summaries to be found semantically.
- After edits, refresh with `qmd update && qmd embed`. Treat results as candidate retrievals and read the page before relying on it.
