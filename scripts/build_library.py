#!/usr/bin/env python3
"""Build the English public-domain shelf from Project Gutenberg plain texts.

Strips the Gutenberg header and footer. The words that remain are the
public-domain work. Ids are permanent: never reuse or rename one.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGLISH = ROOT / "english"
RAW = Path("/tmp")

WORKS = [
    {
        "id": "en/us-constitution-preamble",
        "title": "Preamble to the U.S. Constitution",
        "shortTitle": "U.S. Preamble",
        "author": "Constitutional Convention",
        "year": 1787,
        "source": "United States Constitution, preamble",
        "sourceUrl": "https://www.gutenberg.org/ebooks/5",
        "inline": (
            "We the People of the United States, in Order to form a more perfect Union, "
            "establish Justice, insure domestic Tranquility, provide for the common defence, "
            "promote the general Welfare, and secure the Blessings of Liberty to ourselves "
            "and our Posterity, do ordain and establish this Constitution for the United States of America."
        ),
    },
    {"id": "en/declaration-of-independence", "pg": 1, "title": "The Declaration of Independence", "shortTitle": "Declaration", "author": "Thomas Jefferson", "year": 1776, "startAt": "IN CONGRESS, July 4, 1776"},
    {"id": "en/gettysburg-address", "pg": 4, "title": "The Gettysburg Address", "shortTitle": "Gettysburg Address", "author": "Abraham Lincoln", "year": 1863, "startAt": "Four score and seven years ago"},
    {"id": "en/us-constitution", "pg": 5, "title": "The United States Constitution", "shortTitle": "U.S. Constitution", "author": "Constitutional Convention", "year": 1787, "startAt": "THE CONSTITUTION OF THE UNITED STATES OF AMERICA, 1787"},
    {"id": "en/the-raven", "pg": 1065, "title": "The Raven", "shortTitle": "The Raven", "author": "Edgar Allan Poe", "year": 1845},
    {"id": "en/the-tale-of-peter-rabbit", "pg": 14838, "title": "The Tale of Peter Rabbit", "shortTitle": "Peter Rabbit", "author": "Beatrix Potter", "year": 1902},
    {"id": "en/aesops-fables", "pg": 21, "title": "Three Hundred Aesop's Fables", "shortTitle": "Aesop's Fables", "author": "Aesop, translated by George Fyler Townsend", "year": 1867},
    {"id": "en/alice-in-wonderland", "pg": 11, "title": "Alice's Adventures in Wonderland", "shortTitle": "Alice in Wonderland", "author": "Lewis Carroll", "year": 1865},
    {"id": "en/through-the-looking-glass", "pg": 12, "title": "Through the Looking-Glass", "shortTitle": "Looking-Glass", "author": "Lewis Carroll", "year": 1871},
    {"id": "en/a-christmas-carol", "pg": 46, "title": "A Christmas Carol", "shortTitle": "A Christmas Carol", "author": "Charles Dickens", "year": 1843},
    {"id": "en/the-wonderful-wizard-of-oz", "pg": 55, "title": "The Wonderful Wizard of Oz", "shortTitle": "Wizard of Oz", "author": "L. Frank Baum", "year": 1900},
    {"id": "en/the-time-machine", "pg": 35, "title": "The Time Machine", "shortTitle": "The Time Machine", "author": "H. G. Wells", "year": 1895},
    {"id": "en/the-war-of-the-worlds", "pg": 36, "title": "The War of the Worlds", "shortTitle": "War of the Worlds", "author": "H. G. Wells", "year": 1898},
    {"id": "en/jekyll-and-hyde", "pg": 43, "title": "The Strange Case of Dr Jekyll and Mr Hyde", "shortTitle": "Jekyll and Hyde", "author": "Robert Louis Stevenson", "year": 1886},
    {"id": "en/treasure-island", "pg": 120, "title": "Treasure Island", "shortTitle": "Treasure Island", "author": "Robert Louis Stevenson", "year": 1883},
    {"id": "en/the-adventures-of-tom-sawyer", "pg": 74, "title": "The Adventures of Tom Sawyer", "shortTitle": "Tom Sawyer", "author": "Mark Twain", "year": 1876},
    {"id": "en/adventures-of-huckleberry-finn", "pg": 76, "title": "Adventures of Huckleberry Finn", "shortTitle": "Huckleberry Finn", "author": "Mark Twain", "year": 1884},
    {"id": "en/frankenstein", "pg": 84, "title": "Frankenstein", "shortTitle": "Frankenstein", "author": "Mary Wollstonecraft Shelley", "year": 1818},
    {"id": "en/pride-and-prejudice", "pg": 1342, "title": "Pride and Prejudice", "shortTitle": "Pride and Prejudice", "author": "Jane Austen", "year": 1813},
    {"id": "en/a-tale-of-two-cities", "pg": 98, "title": "A Tale of Two Cities", "shortTitle": "Two Cities", "author": "Charles Dickens", "year": 1859},
    {"id": "en/the-secret-garden", "pg": 113, "title": "The Secret Garden", "shortTitle": "The Secret Garden", "author": "Frances Hodgson Burnett", "year": 1911},
    {"id": "en/adventures-of-sherlock-holmes", "pg": 1661, "title": "The Adventures of Sherlock Holmes", "shortTitle": "Sherlock Holmes", "author": "Arthur Conan Doyle", "year": 1892},
    {"id": "en/the-yellow-wallpaper", "pg": 1952, "title": "The Yellow Wallpaper", "shortTitle": "Yellow Wallpaper", "author": "Charlotte Perkins Gilman", "year": 1892},
    {"id": "en/the-call-of-the-wild", "pg": 215, "title": "The Call of the Wild", "shortTitle": "Call of the Wild", "author": "Jack London", "year": 1903},
    {"id": "en/dracula", "pg": 345, "title": "Dracula", "shortTitle": "Dracula", "author": "Bram Stoker", "year": 1897},
    {"id": "en/peter-pan", "pg": 16, "title": "Peter Pan", "shortTitle": "Peter Pan", "author": "J. M. Barrie", "year": 1911, "rightsExtra": "Public domain in the United States. This text matches the 1911 book. The United Kingdom grants Great Ormond Street Hospital a special royalty right in Peter Pan."},
    {"id": "en/grimms-fairy-tales", "pg": 2591, "title": "Grimms' Fairy Tales", "shortTitle": "Grimms' Fairy Tales", "author": "Jacob Grimm and Wilhelm Grimm", "year": 1812},
    {"id": "en/the-prince", "pg": 1232, "title": "The Prince", "shortTitle": "The Prince", "author": "Niccolò Machiavelli, translated by W. K. Marriott", "year": 1532},
]


def strip_gutenberg(text: str) -> str:
    start = re.search(
        r"\*\*\*\s*START OF (?:THIS |THE )?PROJECT GUTENBERG EBOOK.*?\*\*\*",
        text,
        re.I | re.S,
    )
    end = re.search(
        r"\*\*\*\s*END OF (?:THIS |THE )?PROJECT GUTENBERG EBOOK.*?\*\*\*",
        text,
        re.I | re.S,
    )
    if not start or not end or end.start() <= start.end():
        raise SystemExit("Could not find Gutenberg start/end markers")
    body = text[start.end() : end.start()]
    lines = []
    for line in body.splitlines():
        if line.strip() in {"[Illustration]", "[Illustration:]"}:
            continue
        lines.append(line.rstrip())
    cleaned = "\n".join(lines).strip()
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned + "\n"


def count_words(text: str) -> int:
    return len(re.findall(r"\S+", text))


def main() -> None:
    ENGLISH.mkdir(parents=True, exist_ok=True)
    works = []
    for spec in WORKS:
        slug = spec["id"].split("/", 1)[1]
        path = f"english/{slug}.txt"
        if "inline" in spec:
            text = spec["inline"].strip() + "\n"
        else:
            raw = (RAW / f"pg{spec['pg']}.txt").read_text(encoding="utf-8", errors="replace")
            text = strip_gutenberg(raw)
            marker = spec.get("startAt")
            if marker:
                at = text.find(marker)
                if at < 0:
                    raise SystemExit(f"{spec['id']} missing start marker {marker!r}")
                text = text[at:].lstrip()
                if not text.endswith("\n"):
                    text += "\n"
        dest = ROOT / path
        dest.write_text(text, encoding="utf-8")
        words = count_words(text)
        if words < 20:
            raise SystemExit(f"{spec['id']} looks empty ({words} words)")
        rights = spec.get(
            "rightsExtra",
            "Public domain in the United States. First published in "
            f"{spec['year']} or earlier.",
        )
        entry = {
            "id": spec["id"],
            "language": "en",
            "title": spec["title"],
            "shortTitle": spec["shortTitle"],
            "author": spec["author"],
            "year": spec["year"],
            "rights": rights,
            "source": spec.get("source") or f"Project Gutenberg ebook {spec.get('pg')}",
            "sourceUrl": spec.get("sourceUrl") or f"https://www.gutenberg.org/ebooks/{spec.get('pg')}",
            "path": path,
            "wordCount": words,
        }
        works.append(entry)
        print(f"{entry['id']}\t{words}")

    works.sort(key=lambda item: item["title"].lower())
    catalog = {
        "version": 1,
        "language": "en",
        "folder": "english",
        "updated": "2026-12-05",
        "idRule": "Ids are permanent. Do not rename or reuse an id. New works get a new id.",
        "works": works,
    }
    (ENGLISH / "catalog.json").write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"catalog works: {len(works)}")


if __name__ == "__main__":
    main()
