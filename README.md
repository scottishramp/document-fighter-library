# Document Fighter Library

Public-domain books and documents for [Document Fighter](https://document-fighter.vercel.app). Each work has a stable id. The game reads the English catalog and fetches the text when a mission starts.

## English

Catalog: [`english/catalog.json`](english/catalog.json)

Source index: [`SOURCES.md`](SOURCES.md) lists every id, what kind of text it is, and the page it was taken from.

Raw URL the game uses:

```
https://raw.githubusercontent.com/scottishramp/document-fighter-library/main/english/catalog.json
```

A text file lives next to the catalog. The id `en/pride-and-prejudice` is the file `english/pride-and-prejudice.txt`.

```json
{
  "id": "en/pride-and-prejudice",
  "language": "en",
  "title": "Pride and Prejudice",
  "author": "Jane Austen",
  "year": 1813,
  "path": "english/pride-and-prejudice.txt",
  "wordCount": 121533
}
```

## Ids

Ids do not change. Do not rename a file that already has an id, and do not give a new work an id that was used before. Another language gets its own folder and prefix later (`es/...`), not a rewrite of `en/`.

## What is in here

These are works first published in 1930 or earlier, which are public domain in the United States as of 2026. Full books come from Project Gutenberg plain text with the Gutenberg header and footer removed. The preamble is the constitutional text itself.

This shelf is a start, not a complete library. Gutenberg's own license and trademark stay with Project Gutenberg. This repository does not claim them.

## Adding a work

1. Confirm the work is public domain in the United States.
2. Save plain text at `english/<slug>.txt` with no Gutenberg license banner.
3. Add one object to `english/catalog.json` with a new `en/<slug>` id, title, author, year, source, path, and word count.
4. Keep `id` and `path` in step.
