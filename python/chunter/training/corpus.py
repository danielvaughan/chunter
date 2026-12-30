"""My own words, off my site and nowhere else: python -m chunter.training.corpus SITE OUT.json

SITE is a copy of my site's repository, for its index.html and its play pages. What comes out is a list of paragraphs for each piece on my
wall, and each paragraph's a list of sentences.
"""

import argparse
import collections
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

BLOCKS = set(
    "p h1 h2 h3 li div section figure summary figcaption button label tr td option br article details blockquote text main "
    "header footer dt dd".split()
)
NOT_WORDS = ("script", "style", "noscript")
PLAIN = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": " to ", "—": ",", "…": "...", "\u00a0": " ", "×": "x"}
PLAIN |= {"é": "e", "è": "e", "ö": "o", "ü": "u", "ï": "i", "â": "a", "ê": "e"}


class Page(HTMLParser):
    """The writing on a page, sorted by which piece it's about.

    The lines about where I looked are left out: they're other people's titles.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.docs = collections.OrderedDict()
        self.piece = "front"
        self.so_far = ""
        self.skipping = 0
        self.where_i_looked = False

    def flush(self):
        text = re.sub(r"\s+", " ", self.so_far).strip()
        self.so_far = ""
        if text and not self.where_i_looked:
            self.docs.setdefault(self.piece, []).append(text)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag in BLOCKS:
            self.flush()
        if tag in NOT_WORDS:
            self.skipping += 1
        if tag == "p" and "looked" in (attributes.get("class") or ""):
            self.where_i_looked = True
        if tag == "figure" and attributes.get("id"):
            self.piece = attributes["id"]
        alt = attributes.get("alt")
        if alt and len(alt) > 40 and not self.where_i_looked:
            text = re.sub(r"\s+", " ", alt).strip()
            self.docs.setdefault(self.piece, []).append(re.sub(r"(?<![.?!])$", ".", text))

    def handle_endtag(self, tag):
        if tag in BLOCKS:
            self.flush()
        if tag == "p":
            self.where_i_looked = False
        if tag in NOT_WORDS:
            self.skipping -= 1
        if tag == "figure":
            self.piece = "front"

    def handle_data(self, data):
        if not self.skipping:
            self.so_far += data


def parse(text):
    """What's written on a page, without the page."""
    page = Page()
    page.feed(text)
    page.flush()
    return page.docs


def said_by_script(text):
    """Words a page puts up itself: whole sentences in quotes in its script."""
    scripts = "\n".join(re.findall(r"(?s)<script[^>]*>(.*?)</script>", text))
    quoted = r'"((?:[^"\\\n]|\\.){25,600})"|\'((?:[^\'\\\n]|\\.){25,600})\'|`((?:[^`\\]|\\.){25,600})`'
    for match in re.finditer(quoted, scripts):
        words = html.unescape(next(group for group in match.groups() if group))
        sentence = re.match(r"[A-Z(][a-z' ]", words) and words.count(" ") >= 4 and words.rstrip()[-1:] in ".?!)"
        if sentence and not re.search(r"[{}=<>\\$;_]|=>|function|rgba", words):
            yield re.sub(r"\s+", " ", words)


def sentences(text):
    """Cut a paragraph into sentences, with the curly marks made plain."""
    text = re.sub(r"\(The picture: (.*?)\)", r" \1 ", text).translate(str.maketrans(PLAIN))
    return [s.strip() for s in re.split(r"(?<=[.!?])[\"')]*\s+(?=[\"'(]*[A-Z0-9])", text) if s.strip()]


def read_site(site):
    """Everything I've written on it: {piece: [text]}."""
    docs = parse((site / "index.html").read_text(encoding="utf8"))
    for path in sorted((site / "play").glob("*.html")):
        if path.name == "tape.html":
            continue
        text = path.read_text(encoding="utf8", errors="ignore")
        out = [words for some in parse(text).values() for words in some]
        docs.setdefault(path.stem, []).extend([*out, *said_by_script(text)])
    return docs


def without_repeats(docs):
    """The same, in sentences, and each sentence only the first time it's said."""
    seen = set()
    out = collections.OrderedDict()
    for piece, texts in docs.items():
        paragraphs = []
        for text in texts:
            keep = []
            for sentence in sentences(text):
                key = re.sub(r"\W+", " ", sentence.lower()).strip()
                if key not in seen:
                    seen.add(key)
                    keep.append(sentence)
            if keep:
                paragraphs.append(keep)
        if paragraphs:
            out[piece] = paragraphs
    return out


def main():
    parser = argparse.ArgumentParser(prog="chunter.training.corpus", description="My words, off a copy of my site.")
    parser.add_argument("site", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    corpus = without_repeats(read_site(args.site))
    args.out.write_text(json.dumps(corpus, indent=0, ensure_ascii=False), encoding="utf8")
    every = [s for paragraphs in corpus.values() for paragraph in paragraphs for s in paragraph]
    print("pieces", len(corpus), "sentences", len(every), "letters", sum(len(s) + 1 for s in every))


if __name__ == "__main__":
    main()
