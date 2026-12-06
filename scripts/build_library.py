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
    {"id": "en/common-sense", "pg": 147, "form": "essay", "title": "Common Sense", "shortTitle": "Common Sense", "author": "Thomas Paine", "year": 1776},
    {"id": "en/the-federalist-papers", "pg": 1404, "form": "essay", "title": "The Federalist Papers", "shortTitle": "Federalist Papers", "author": "Alexander Hamilton, James Madison, and John Jay", "year": 1788},
    {"id": "en/a-modest-proposal", "pg": 1080, "form": "essay", "title": "A Modest Proposal", "shortTitle": "A Modest Proposal", "author": "Jonathan Swift", "year": 1729},
    {"id": "en/walden", "pg": 205, "form": "essay", "title": "Walden, and On the Duty of Civil Disobedience", "shortTitle": "Walden", "author": "Henry David Thoreau", "year": 1854},
    {"id": "en/essays-first-series", "pg": 2944, "form": "essay", "title": "Essays, First Series", "shortTitle": "Emerson Essays", "author": "Ralph Waldo Emerson", "year": 1841},
    {"id": "en/the-souls-of-black-folk", "pg": 408, "form": "essay", "title": "The Souls of Black Folk", "shortTitle": "Souls of Black Folk", "author": "W. E. B. Du Bois", "year": 1903},
    {"id": "en/the-communist-manifesto", "pg": 61, "form": "essay", "title": "The Communist Manifesto", "shortTitle": "Communist Manifesto", "author": "Karl Marx and Friedrich Engels", "year": 1848},
    {"id": "en/the-art-of-war", "pg": 132, "form": "essay", "title": "The Art of War", "shortTitle": "The Art of War", "author": "Sun Tzu, translated by Lionel Giles", "year": 1910, "startAt": "Preface by Lionel Giles"},
    {"id": "en/orthodoxy", "pg": 130, "form": "essay", "title": "Orthodoxy", "shortTitle": "Orthodoxy", "author": "G. K. Chesterton", "year": 1908},
    {"id": "en/the-republic", "pg": 150, "form": "book", "title": "The Republic", "shortTitle": "The Republic", "author": "Plato, translated by Benjamin Jowett", "year": 1888},
    {"id": "en/meditations", "pg": 2680, "form": "essay", "title": "Meditations", "shortTitle": "Meditations", "author": "Marcus Aurelius, translated by Meric Casaubon", "year": 1634},
    {"id": "en/on-the-origin-of-species", "pg": 1228, "form": "book", "title": "On the Origin of Species", "shortTitle": "Origin of Species", "author": "Charles Darwin", "year": 1859, "startAt": "BY MEANS OF NATURAL SELECTION"},
    {"id": "en/lincoln-papers", "pg": 3253, "form": "letters", "title": "The Papers and Writings of Abraham Lincoln", "shortTitle": "Lincoln Papers", "author": "Abraham Lincoln", "year": 1865},
    {"id": "en/letters-from-a-hilltop", "pg": 11011, "form": "letters", "title": "A Hilltop on the Marne", "shortTitle": "Hilltop on the Marne", "author": "Mildred Aldrich", "year": 1915, "startAt": "A HILLTOP ON THE MARNE"},
    {"id": "en/washington-papers", "pg": 11314, "form": "document", "title": "Messages and Papers of George Washington", "shortTitle": "Washington Papers", "author": "George Washington", "year": 1796},
    {"id": "en/autobiography-of-benjamin-franklin", "pg": 20203, "form": "document", "title": "Autobiography of Benjamin Franklin", "shortTitle": "Franklin Autobiography", "author": "Benjamin Franklin", "year": 1791, "startAt": "AUTOBIOGRAPHY"},
    {"id": "en/narrative-of-frederick-douglass", "pg": 23, "form": "document", "title": "Narrative of the Life of Frederick Douglass, an American Slave", "shortTitle": "Frederick Douglass", "author": "Frederick Douglass", "year": 1845},
    {"id": "en/the-scarlet-letter", "pg": 33, "title": "The Scarlet Letter", "shortTitle": "The Scarlet Letter", "author": "Nathaniel Hawthorne", "year": 1850},
    {"id": "en/anne-of-green-gables", "pg": 45, "title": "Anne of Green Gables", "shortTitle": "Anne of Green Gables", "author": "L. M. Montgomery", "year": 1908},
    {"id": "en/the-awakening", "pg": 160, "title": "The Awakening, and Selected Short Stories", "shortTitle": "The Awakening", "author": "Kate Chopin", "year": 1899},
    {"id": "en/the-picture-of-dorian-gray", "pg": 174, "title": "The Picture of Dorian Gray", "shortTitle": "Dorian Gray", "author": "Oscar Wilde", "year": 1890},
    {"id": "en/the-turn-of-the-screw", "pg": 209, "form": "story", "title": "The Turn of the Screw", "shortTitle": "Turn of the Screw", "author": "Henry James", "year": 1898},
    {"id": "en/the-legend-of-sleepy-hollow", "pg": 41, "form": "story", "title": "The Legend of Sleepy Hollow", "shortTitle": "Sleepy Hollow", "author": "Washington Irving", "year": 1820},
    {"id": "en/a-study-in-scarlet", "pg": 244, "title": "A Study in Scarlet", "shortTitle": "A Study in Scarlet", "author": "Arthur Conan Doyle", "year": 1887},
    {"id": "en/the-sign-of-the-four", "pg": 2097, "title": "The Sign of the Four", "shortTitle": "Sign of the Four", "author": "Arthur Conan Doyle", "year": 1890},
    {"id": "en/the-hound-of-the-baskervilles", "pg": 2852, "title": "The Hound of the Baskervilles", "shortTitle": "Hound of the Baskervilles", "author": "Arthur Conan Doyle", "year": 1902},
    {"id": "en/little-women", "pg": 514, "title": "Little Women", "shortTitle": "Little Women", "author": "Louisa May Alcott", "year": 1868},
    {"id": "en/wuthering-heights", "pg": 768, "title": "Wuthering Heights", "shortTitle": "Wuthering Heights", "author": "Emily Brontë", "year": 1847},
    {"id": "en/gullivers-travels", "pg": 829, "title": "Gulliver's Travels", "shortTitle": "Gulliver's Travels", "author": "Jonathan Swift", "year": 1726},
    {"id": "en/jane-eyre", "pg": 1260, "title": "Jane Eyre", "shortTitle": "Jane Eyre", "author": "Charlotte Brontë", "year": 1847},
    {"id": "en/leaves-of-grass", "pg": 1322, "form": "poem", "title": "Leaves of Grass", "shortTitle": "Leaves of Grass", "author": "Walt Whitman", "year": 1855},
    {"id": "en/great-expectations", "pg": 1400, "title": "Great Expectations", "shortTitle": "Great Expectations", "author": "Charles Dickens", "year": 1861},
    {"id": "en/hamlet", "pg": 1524, "form": "play", "title": "Hamlet", "shortTitle": "Hamlet", "author": "William Shakespeare", "year": 1603},
    {"id": "en/the-odyssey", "pg": 1727, "title": "The Odyssey", "shortTitle": "The Odyssey", "author": "Homer, translated by Samuel Butler", "year": 1900},
    {"id": "en/the-iliad", "pg": 2199, "title": "The Iliad", "shortTitle": "The Iliad", "author": "Homer, translated by Samuel Butler", "year": 1898},
    {"id": "en/moby-dick", "pg": 2701, "title": "Moby-Dick", "shortTitle": "Moby-Dick", "author": "Herman Melville", "year": 1851},
    {"id": "en/emma", "pg": 158, "title": "Emma", "shortTitle": "Emma", "author": "Jane Austen", "year": 1815},
    {"id": "en/persuasion", "pg": 105, "title": "Persuasion", "shortTitle": "Persuasion", "author": "Jane Austen", "year": 1817},
    {"id": "en/sense-and-sensibility", "pg": 161, "title": "Sense and Sensibility", "shortTitle": "Sense and Sensibility", "author": "Jane Austen", "year": 1811},
    {"id": "en/oliver-twist", "pg": 730, "title": "Oliver Twist", "shortTitle": "Oliver Twist", "author": "Charles Dickens", "year": 1838},
    {"id": "en/david-copperfield", "pg": 766, "title": "David Copperfield", "shortTitle": "David Copperfield", "author": "Charles Dickens", "year": 1850},
    {"id": "en/the-story-of-doctor-dolittle", "pg": 501, "title": "The Story of Doctor Dolittle", "shortTitle": "Doctor Dolittle", "author": "Hugh Lofting", "year": 1920},
    {"id": "en/poe-works-volume-1", "pg": 2147, "title": "The Works of Edgar Allan Poe, Volume 1", "shortTitle": "Poe, Volume 1", "author": "Edgar Allan Poe", "year": 1845},
    {"id": "en/crime-and-punishment", "pg": 2554, "title": "Crime and Punishment", "shortTitle": "Crime and Punishment", "author": "Fyodor Dostoevsky, translated by Constance Garnett", "year": 1914},
    {"id": "en/anna-karenina", "pg": 1399, "title": "Anna Karenina", "shortTitle": "Anna Karenina", "author": "Leo Tolstoy, translated by Constance Garnett", "year": 1901},
    {"id": "en/war-and-peace", "pg": 2600, "title": "War and Peace", "shortTitle": "War and Peace", "author": "Leo Tolstoy, translated by Aylmer Maude and Louise Maude", "year": 1923},
    {"id": "en/ulysses", "pg": 4300, "title": "Ulysses", "shortTitle": "Ulysses", "author": "James Joyce", "year": 1922, "rightsExtra": "Public domain in the United States. First published in 1922."},
    {"id": "en/the-great-gatsby", "pg": 64317, "title": "The Great Gatsby", "shortTitle": "The Great Gatsby", "author": "F. Scott Fitzgerald", "year": 1925, "rightsExtra": "Public domain in the United States since 2021. First published in 1925."},
]

FORMS = {
    "en/us-constitution-preamble": "document",
    "en/declaration-of-independence": "document",
    "en/gettysburg-address": "speech",
    "en/us-constitution": "document",
    "en/the-raven": "poem",
    "en/the-yellow-wallpaper": "story",
}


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
            "form": spec.get("form") or FORMS.get(spec["id"], "book"),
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
        "libraryIndex": "index.json",
        "updated": "2026-12-05",
        "idRule": "Ids are permanent. Do not rename or reuse an id. New works get a new id.",
        "works": works,
    }
    (ENGLISH / "catalog.json").write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    write_source_index(works)
    write_library_index(works)
    print(f"catalog works: {len(works)}")


def fnv1a32(text: str) -> int:
    digest = 2166136261
    for byte in text.encode("utf-8"):
        digest ^= byte
        digest = (digest * 16777619) & 0xFFFFFFFF
    return digest


def work_of_the_day(works: list, day: str, language: str, rule: dict) -> dict:
    forms = set(rule["eligible"]["forms"])
    minimum = int(rule["eligible"]["minWords"])
    eligible = [work for work in works if work.get("form") in forms and int(work.get("wordCount") or 0) >= minimum]
    eligible.sort(key=lambda work: work["id"])
    if not eligible:
        raise SystemExit(f"No work of the day for {language} on {day}")
    key = rule["key"].replace("{YYYY-MM-DD}", day).replace("{language}", language)
    return eligible[fnv1a32(key) % len(eligible)]


def write_library_index(works: list) -> None:
    rule = {
        "id": "fnv1a32-mod-utc-date",
        "timezone": "UTC",
        "eligible": {"forms": ["book"], "minWords": 5000},
        "key": "{YYYY-MM-DD}|{language}",
        "hash": "FNV-1a 32-bit of the UTF-8 key. Offset basis 2166136261. Prime 16777619.",
        "pick": "Sort eligible ids ascending. The work is eligible[hash modulo count]. The same UTC date selects the same work for every reader.",
    }
    example_day = "2026-12-05"
    chosen = work_of_the_day(works, example_day, "en", rule)
    index = {
        "name": "Public Domain Shelf",
        "version": 1,
        "updated": "2026-12-05",
        "description": "Public-domain texts with stable ids. Start here. The shelf is not tied to one application.",
        "idRule": "Ids are permanent. An id is the language code, a slash, and a slug: en/pride-and-prejudice. Do not rename or reuse an id.",
        "rawBase": "https://raw.githubusercontent.com/scottishramp/document-fighter-library/main/",
        "languages": [
            {
                "code": "en",
                "name": "English",
                "catalog": "english/catalog.json",
                "textFolder": "english",
                "sources": "SOURCES.md",
            }
        ],
        "workOfTheDay": {**rule, "example": {"date": example_day, "language": "en", "id": chosen["id"], "title": chosen["title"]}},
    }
    (ROOT / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"work of the day {example_day}: {chosen['id']}")


def write_source_index(works: list) -> None:
    ordered = sorted(works, key=lambda item: (item["form"], item["title"].lower()))
    lines = [
        "# Source index",
        "",
        "Where each English text was found. Retrieved 2026-12-05.",
        "Project Gutenberg files had the Gutenberg header and footer removed before they were saved here.",
        "The works are public domain in the United States. Ids are permanent.",
        "",
        "| Id | Form | Title | Author | Year | Found at |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for work in ordered:
        lines.append(
            "| `{id}` | {form} | {title} | {author} | {year} | {sourceUrl} |".format(**work)
        )
    lines.append("")
    (ROOT / "SOURCES.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
