# Public Domain Shelf

Public-domain texts with stable ids. Any program can read them. [Document Fighter](https://document-fighter.vercel.app) is one client. It is not the owner of this shelf.

Start at [`index.json`](index.json).

```
https://raw.githubusercontent.com/scottishramp/document-fighter-library/main/index.json
```

## Index

`index.json` lists each language, where its catalog and texts live, and how to choose the work of the day.

| Piece | What it is |
| --- | --- |
| `index.json` | Entry point for programs |
| `english/catalog.json` | One record per English work: id, title, author, year, form, path, word count |
| `english/<slug>.txt` | The text. The id `en/pride-and-prejudice` is that file |
| [`SOURCES.md`](SOURCES.md) | Where each text was found |

A text URL is the raw base in `index.json` plus the catalog `path`.

## Work of the day

The rule is in `index.json` under `workOfTheDay`. It does not change during the day, and every reader gets the same work.

1. Keep works whose `form` is `book` and whose `wordCount` is at least 5000.
2. Sort those ids from A to Z.
3. Build the key `YYYY-MM-DD|en` in UTC, for example `2026-12-05|en`.
4. Take the FNV-1a 32-bit hash of that UTF-8 key (offset basis 2166136261, prime 16777619).
5. The work is `eligible[hash modulo count]`.

`workOfTheDay.example` is a known date and id. Use it to check an implementation.

## Ids

Ids do not change. Do not rename a file that already has an id, and do not give a new work an id that was used before. Another language gets its own folder and prefix (`es/...`), not a rewrite of `en/`.

## What is in here

These works were first published in 1930 or earlier, so they are public domain in the United States as of 2026. Full books come from Project Gutenberg plain text with the Gutenberg header and footer removed. Gutenberg's license and trademark stay with Project Gutenberg.

## Adding a work

1. Confirm the work is public domain in the United States.
2. Save plain text at `english/<slug>.txt` with no Gutenberg license banner.
3. Add one object to `english/catalog.json` with a new `en/<slug>` id, title, author, year, form, source, path, and word count.
4. Rebuild `index.json` so the work-of-the-day example still matches the rule.
