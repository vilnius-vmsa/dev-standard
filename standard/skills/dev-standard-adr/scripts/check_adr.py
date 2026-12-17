#!/usr/bin/env python3
"""Check how an ADR reads.

Usage:
  python3 check_adr.py ADR.md [MORE.md ...] [--original OLD.md] [--json]

Reports length, sections outside the template of appendix D, the size of
Context, sentences, paragraphs, list items and table cells, repeated passages,
pull-request history, dev-standard rule IDs without a meaning, abbreviations
that are never spelled out, passive voice and wordy phrases. The measure is the
example ADR of appendix D: about 200 words, each point in one or two sentences.

Each finding is a hint for the dev-standard-adr skill's rules, not a target: fix
what is a real problem and leave false alarms alone. Pass every ADR file of a
split together. --original adds the size of the text you started from. --json
prints every measurement for scripts. The exit code is 0 unless a file is missing.
"""
import argparse
import json
import re
import sys
from pathlib import Path

GUIDE_WORDS = (200, 500)
GUIDE_CONTEXT_SENTENCES = (2, 4)
GUIDE_AVG_SENTENCE = (10, 20)
SPLIT_OVER = 25
PARAGRAPH_MAX_SENTENCES = 4
ITEM_MAX_SENTENCES = 2
SHOW = 8

# The same pattern as scripts/standard/lib/references.mjs in vilnius-vmsa/dev-standard.
RULE_ID_PATTERN = r"[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)*-[PR]\d{2}[a-z]?"
RULE_ID = re.compile(r"\b" + RULE_ID_PATTERN + r"\b")
TEMPLATE_H2 = ("Context", "Decision", "Consequences", "Alternatives Considered", "Related")
# Appendix D allows translated headings in Lithuanian docs but gives no translation: these are the usual ones.
TRANSLATED_H2 = {
    "kontekstas": "Context",
    "sprendimas": "Decision",
    "pasekmės": "Consequences",
    "svarstytos alternatyvos": "Alternatives Considered",
    "apsvarstytos alternatyvos": "Alternatives Considered",
    "nagrinėtos alternatyvos": "Alternatives Considered",
    "alternatyvos": "Alternatives Considered",
    "susiję": "Related",
    "susiję dokumentai": "Related",
    "nuorodos": "Related",
}

HISTORY = [
    r"\b(first|second|third|fourth|fifth|sixth|later|last|previous|earlier|next|final|original) commits?\b",
    r"\bcommits? of (this|the) (ticket|pull request|PR)\b",
    r"\beach commit\b",
    r"\bmeasured (with|on|against)\b",
    r"\b(the|this|a) review (pointed out|asked|found|showed)\b",
    r"\bafter (the |a )?review\b",
    r"\breview rounds?\b",
    r"\b(initially|originally|at first)\b",
    r"\b(we|I) (first )?tried\b",
    r"\b(rebased|force-pushed|squashed)\b",
    r"\bCopilot\b",
]
COMMIT_HASH = re.compile(r"(?<![\w/.-])(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?![\w-])")

# Abbreviations that may stay unexplained: the common technical ones the skill names (URL, GIS, LTS) and those that
# appendix D's example uses without spelling them out.
KNOWN_ABBREVIATIONS = {
    "ADR", "ADRS", "PR", "PRS", "URL", "URLS", "PDF", "ID", "IDS", "KB", "MB", "GB", "GIS", "LTS", "SLI",
    "OK", "NNNN", "MUST", "SHOULD", "MAY", "NOT", "TODO", "YYYY", "MM", "DD",
}

WORDY = {
    "in order to": "to",
    "due to the fact that": "because",
    "the fact that": "that, or rephrase",
    "at this point in time": "now",
    "in the event that": "if",
    "prior to": "before",
    "subsequent to": "after",
    "a number of": "some, several, or the number",
    "in terms of": "rephrase",
    "with regard to": "about",
    "with respect to": "about",
    "in the context of": "in, for",
    "it should be noted that": "drop it",
    "it is worth noting that": "drop it",
    "it is important to note that": "drop it",
    "please note": "drop it",
    "note that": "drop it",
    "as mentioned above": "drop it, or link",
    "as described above": "drop it, or link",
    "as noted above": "drop it, or link",
    "needless to say": "drop it",
    "of course": "drop it",
    "obviously": "drop it",
    "basically": "drop it",
    "essentially": "drop it",
    "actually": "drop it",
    "furthermore": "also, or start a new sentence",
    "moreover": "also, or start a new sentence",
    "utilise": "use",
    "utilize": "use",
    "leverage": "use",
    "facilitate": "help, make possible",
    "commence": "start",
    "approximately": "about",
    "numerous": "many",
    "sufficient": "enough",
}

PARTICIPLE_EXCEPTIONS = {
    "often", "open", "even", "seven", "eleven", "sudden", "golden", "token", "listen", "between",
    "need", "speed", "feed", "seed", "bed", "red", "shed", "led", "hundred", "kindred", "sacred",
}
IRREGULAR_PARTICIPLES = (
    "built|done|made|kept|held|set|run|put|read|split|cut|sent|paid|found|left|brought|bought|"
    "caught|taught|thought|told|sold|shown|known|seen|given|taken|written|chosen|driven|hidden|"
    "broken|spoken|frozen|forgotten|gotten|meant|spent|lost|won|bound|drawn|grown|thrown|worn|torn|"
    "shut|hit|hurt|let|bent|lent|dealt|felt|heard|laid|said"
)
PASSIVE = re.compile(
    r"\b(am|is|are|was|were|be|been|being)\s+(?:(?:not|also|only|still|now|then|already|always|never|"
    r"often|usually|automatically|currently|\w+ly)\s+){0,2}(\w+ed|\w+en|" + IRREGULAR_PARTICIPLES + r")\b",
    re.I,
)


def strip_md(s):
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("**", "").replace("__", "").replace("`", "")
    return re.sub(r"\s+", " ", s).strip()


def words(s):
    return re.findall(r"\S+", s)


def split_sentences(text):
    t = strip_md(text)
    t = re.sub(r"\b(e\.g|i\.e|etc|vs|cf|approx|pvz|žr|plg|t\.\s?y)\.", lambda m: m.group(0).replace(".", "\u2024"), t,
               flags=re.I)
    # The next sentence may start with any letter, Lithuanian ones such as Ž included, or a digit.
    parts = re.split(r"(?<=[.!?])\s+(?=[^\W_]|[\"'(\[@„])", t)
    return [p.replace("\u2024", ".").strip() for p in parts if len(words(p)) >= 3]


def parse_blocks(text):
    """Paragraphs, list items and table rows, each with its H2/H3 section. Skips code and headings."""
    blocks, headings = [], []
    section, in_code, cur = None, False, None
    table_row = 0

    def flush():
        nonlocal cur
        if cur is not None and cur["text"].strip():
            blocks.append(cur)
        cur = None

    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("```") or s.startswith("~~~"):
            flush()
            in_code = not in_code
            continue
        if in_code:
            continue
        if not s:
            flush()
            table_row = 0
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            flush()
            table_row = 0
            level = len(m.group(1))
            headings.append((level, m.group(2).strip()))
            if level == 2:
                section = m.group(2).strip()
            continue
        if s.startswith("|"):
            flush()
            if re.match(r"^\|[\s:\-|]+\|?$", s):
                continue
            table_row += 1
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", s.strip().strip("|"))]
            blocks.append({"kind": "table", "section": section, "text": " ".join(cells), "cells": cells,
                           "header_row": table_row == 1})
            continue
        lm = re.match(r"^([-*+]|\d+[.)])\s+(.*)$", s)
        if lm:
            flush()
            cur = {"kind": "item", "section": section, "text": lm.group(2)}
            continue
        if s.startswith(">"):
            s = s.lstrip(">").strip()
        if cur is None:
            kind = "header" if section is None else "para"
            cur = {"kind": kind, "section": section, "text": s}
        else:
            cur["text"] += " " + s
    flush()
    return blocks, headings


def norm_tokens(text):
    t = re.sub(r"[`*_\[\]()|>#\"]", " ", strip_md(text).lower())
    return re.findall(r"[^\W_][\w.\-/@^']*", t)


def repeated_passages(blocks, n=8):
    grams = {}
    seq = []
    for bi, b in enumerate(blocks):
        if b["kind"] == "header":
            continue
        toks = [t.rstrip(".,;:") for t in norm_tokens(b["text"])]
        for i in range(len(toks) - n + 1):
            g = tuple(toks[i:i + n])
            grams.setdefault(g, []).append((bi, i))
            seq.append((g, bi, i))
    repeated = {g for g, pos in grams.items() if len(pos) > 1}
    passages, cur = [], None
    for g, bi, i in seq:
        if g not in repeated or grams[g][0] != (bi, i):
            continue
        if cur and cur["block"] == bi and i <= cur["end"] + 1:
            cur["end"] = i
            cur["tokens"].append(g[-1])
        else:
            if cur:
                passages.append(cur)
            cur = {"block": bi, "start": i, "end": i, "tokens": list(g), "gram": g}
    if cur:
        passages.append(cur)
    out = []
    for p in passages:
        where = [blocks[b]["section"] or "top" for b, _ in grams[p["gram"]]]
        out.append({"text": " ".join(p["tokens"]), "times": len(where), "sections": where})
    return len(repeated), out


def rule_id_report(sentences_with_tables):
    first = {}
    for s in sentences_with_tables:
        for rid in RULE_ID.findall(s):
            first.setdefault(rid, s.strip()[:400])
    out = []
    for rid, sent in first.items():
        after = re.search(re.escape(rid) + r"(\]\([^)]*\))?\s*(\(|:|,\s*which|\s+[—–-]\s|\s+requires|\s+recommends|"
                          r"\s+says|\s+asks|\s+forbids|\s+prefers)", sent)
        pos = sent.find(rid)
        lead = sent[:pos]
        # meaning first, IDs in brackets: "... are reviewed ([CODE-REV-P01](url))" or "(ARCH-COMP-P17, VER-ALLOW-P03)"
        lead_ids = re.sub(r"(\[?" + RULE_ID_PATTERN + r"\]?(\([^)]*\))?\s*(,|and)?\s*)+$", "", lead.rstrip())
        bracketed = bool(re.search(r"\(\s*\[?$", lead_ids.rstrip()))
        before_words = len(words(re.sub(r"\[[^\]]*\]\([^)]*\)", " ", lead_ids)))
        explained = bool(after) or (bracketed and before_words >= 6)
        out.append({"id": rid, "explained_heuristic": explained, "first_mention": sent})
    return out


def abbreviation_report(text):
    body = re.sub(r"```.*?```", " ", text, flags=re.S)
    body = re.sub(r"`[^`]*`", " ", body)
    body = re.sub(r"\]\([^)]*\)", "]", body)
    body = "\n".join(l for l in body.splitlines() if not l.lstrip().startswith("#"))
    seen = {}
    for m in re.finditer(r"(?<![\w/.-])([A-Z][A-Z0-9]{1,6}s?)(?![\w-])(?!\.[a-z])", body):
        tok = m.group(1)
        key = tok[:-1] if tok.endswith("s") and tok[:-1].isupper() else tok
        if key.upper() in KNOWN_ABBREVIATIONS or not re.search(r"[A-Z].*[A-Z]", key):
            continue
        if RULE_ID.search(body[max(0, m.start() - 12):m.end() + 6]):
            continue
        if key in seen:
            seen[key]["count"] += 1
            continue
        before = body[max(0, m.start() - 80):m.start()]
        after = body[m.end():m.end() + 80]
        spelled = (
            re.search(r"\(\s*$", before) and len(re.findall(r"[A-Za-z]{2,}", before[-60:])) >= 2
        ) or re.match(r"\s*\(\s*[a-zA-Z]", after) or re.match(r"\s*,\s+(the|a|an|which)\s", after)
        seen[key] = {"abbreviation": key, "count": 1, "spelled_out_at_first_use": bool(spelled),
                     "first_context": (before[-50:] + tok + after[:50]).replace("\n", " ")}
    return list(seen.values())


def check(path):
    text = Path(path).read_text(encoding="utf-8")
    blocks, headings = parse_blocks(text)
    h2 = [t for lvl, t in headings if lvl == 2]

    prose = [b for b in blocks if b["kind"] in ("para", "item")]
    sents = []
    for b in prose:
        for s in split_sentences(b["text"]):
            sents.append((s, b))
    lens = [len(words(s)) for s, _ in sents]

    # Every H2 is compared with the template, in English or translated, so no ADR passes unchecked.
    template = {t.lower(): t for t in TEMPLATE_H2}
    template.update(TRANSLATED_H2)
    found = [template.get(t.lower().rstrip(":").strip()) for t in h2]
    extra_sections = [t for t, f in zip(h2, found) if f is None]
    missing_sections = [t for t in TEMPLATE_H2 if t not in found]
    context_title = next((t for t, f in zip(h2, found) if f == "Context"), None)
    context_text = " ".join(b["text"] for b in blocks if context_title and b["section"] == context_title
                            and b["kind"] in ("para", "item"))

    history = []
    plain = re.sub(r"```.*?```", " ", text, flags=re.S)
    for pat in HISTORY:
        flags = 0 if pat == r"\bCopilot\b" else re.I
        for m in re.finditer(pat, plain, flags):
            history.append(plain[max(0, m.start() - 60):m.end() + 60].replace("\n", " "))
    for m in COMMIT_HASH.finditer(re.sub(r"\]\([^)]*\)", "]", plain)):
        history.append("commit hash? " + m.group(0))

    long_sentences = [{"words": len(words(s)), "section": b["section"], "sentence": s}
                      for s, b in sents if len(words(s)) > SPLIT_OVER]
    long_paragraphs = []
    for b in prose:
        if b["kind"] != "para":
            continue
        n = len(split_sentences(b["text"]))
        if n > PARAGRAPH_MAX_SENTENCES:
            long_paragraphs.append({"sentences": n, "section": b["section"], "starts": strip_md(b["text"])[:90]})
    long_items = []
    for b in blocks:
        if b["kind"] == "item":
            parts = [b["text"]]
        elif b["kind"] == "table" and not b.get("header_row"):
            parts = b["cells"]
        else:
            continue
        for c in parts:
            n = len(split_sentences(c))
            if n > ITEM_MAX_SENTENCES:
                long_items.append({"sentences": n, "section": b["section"], "starts": strip_md(c)[:90]})

    openings = []
    for b in prose:
        if b["kind"] != "para":
            continue
        firsts = [words(s)[0].lower().strip("\"'(") for s in split_sentences(b["text"])]
        run = 1
        for i in range(1, len(firsts)):
            run = run + 1 if firsts[i] == firsts[i - 1] else 1
            if run == 3:
                openings.append({"word": firsts[i], "section": b["section"], "starts": strip_md(b["text"])[:90]})

    passive = []
    for s, b in sents:
        for m in PASSIVE.finditer(s):
            if m.group(2).lower() in PARTICIPLE_EXCEPTIONS:
                continue
            passive.append({"section": b["section"], "phrase": m.group(0), "sentence": s[:160]})
            break

    wordy = []
    lower_prose = " ".join(strip_md(b["text"]) for b in blocks if b["kind"] in ("para", "item", "table")).lower()
    for phrase, swap in WORDY.items():
        hits = len(re.findall(r"\b" + re.escape(phrase) + r"\b", lower_prose))
        if hits:
            wordy.append({"phrase": phrase, "times": hits, "try": swap})
    covered = {w["phrase"] for w in wordy}
    wordy = [w for w in wordy if not any(w["phrase"] != c and w["phrase"] in c for c in covered)]

    rep_count, passages = repeated_passages(blocks)
    table_cells = [c for b in blocks if b["kind"] == "table" for c in b["cells"]]
    rules = rule_id_report([s for s, _ in sents] + table_cells + [b["text"] for b in blocks if b["kind"] == "header"])

    prose_words = sum(len(words(strip_md(b["text"]))) for b in prose)
    return {
        "file": str(path),
        "lines_nonempty": len([l for l in text.splitlines() if l.strip()]),
        "words_total": len(re.findall(r"[^\s|]+", text)),
        "prose_words": prose_words,
        "first_h2": h2[0] if h2 else None,
        "h2_order": [t.lower() for t in h2],
        "extra_sections": extra_sections,
        "missing_sections": missing_sections,
        "template_sections_found": len({f for f in found if f}),
        "context_present": bool(context_title),
        "context_sentences": len(split_sentences(context_text)),
        "context_words": len(words(strip_md(context_text))),
        "sentences": len(lens),
        "avg_sentence_words": round(sum(lens) / len(lens), 1) if lens else 0,
        "max_sentence_words": max(lens) if lens else 0,
        "share_sentences_over_30_words": round(sum(1 for x in lens if x > 30) / len(lens), 2) if lens else 0,
        "sentences_over_40_words": sum(1 for x in lens if x > 40),
        "long_sentences": long_sentences,
        "long_paragraphs": long_paragraphs,
        "long_items": long_items,
        "repeated_openings": openings,
        "repeated_8gram_count": rep_count,
        "repeated_passages": passages,
        "history_marker_count": len(history),
        "history_marker_hits": history[:20],
        "rule_ids": rules,
        "abbreviations": abbreviation_report(text),
        "passive_sentences": len(passive),
        "passive_share": round(len(passive) / len(lens), 2) if lens else 0,
        "passive_examples": passive,
        "wordy_phrases": wordy,
    }


def render(r, original=None):
    out = []
    say = out.append
    lo, hi = GUIDE_WORDS
    size = "{:,} words ({:,} in running text), {} lines".format(r["words_total"], r["prose_words"], r["lines_nonempty"])
    if original:
        size += "; the original had {:,} words".format(original["words_total"])
    flag = "" if r["words_total"] <= hi else ("  <- longer than the usual {:,} (the example in appendix D has about {:,}): "
                                              "look for evidence, details, history, repeats, or a second decision").format(hi, lo)
    say(r["file"])
    say("  Length: " + size + flag)

    if not r["first_h2"]:
        say("  Sections: <- none found; missing: " + ", ".join(r["missing_sections"]))
    elif r["extra_sections"] or r["missing_sections"]:
        note = []
        if r["extra_sections"]:
            note.append("not in the template of appendix D: " + ", ".join(r["extra_sections"]))
        if r["missing_sections"]:
            note.append("missing: " + ", ".join(r["missing_sections"]))
        hint = "" if r["template_sections_found"] else (
            " (the checker knows the template's English headings and their usual Lithuanian translations)")
        say("  Sections: <- " + "; ".join(note) + hint)
    else:
        say("  Sections: as in the template of appendix D")

    if not r["context_present"]:
        say("  Context: missing")
    else:
        a, b = GUIDE_CONTEXT_SENTENCES
        flag = "" if a <= r["context_sentences"] <= b else "  <- aim for {} to {}".format(a, b)
        say("  Context: {} sentences, {} words{}".format(r["context_sentences"], r["context_words"], flag))

    a, b = GUIDE_AVG_SENTENCE
    avg_flag = "  <- aim for {} to {}".format(a, b) if r["avg_sentence_words"] > b else ""
    say("  Sentences: {}, {} words on average{}".format(r["sentences"], r["avg_sentence_words"], avg_flag))

    def listing(title, items, fmt):
        if not items:
            return
        say("  {}: {}".format(title, len(items)))
        for it in items[:SHOW]:
            say("    - " + fmt(it))
        if len(items) > SHOW:
            say("    - ... and {} more".format(len(items) - SHOW))

    listing("Sentences over {} words (split them)".format(SPLIT_OVER), r["long_sentences"],
            lambda x: "{} words, {}: \"{}\"".format(x["words"], x["section"], x["sentence"][:140]))
    listing("Paragraphs over {} sentences".format(PARAGRAPH_MAX_SENTENCES), r["long_paragraphs"],
            lambda x: "{} sentences, {}: \"{}...\"".format(x["sentences"], x["section"], x["starts"]))
    listing("List items and table cells over {} sentences".format(ITEM_MAX_SENTENCES), r["long_items"],
            lambda x: "{} sentences, {}: \"{}...\"".format(x["sentences"], x["section"], x["starts"]))
    listing("Repeated passages (8 or more words, said more than once)", r["repeated_passages"],
            lambda x: "\"{}\" ({} times: {})".format(x["text"], x["times"], ", ".join(x["sections"])))
    listing("Possible pull-request history", r["history_marker_hits"], lambda x: "\"{}\"".format(x))
    unexplained = [x for x in r["rule_ids"] if not x["explained_heuristic"]]
    listing("Rule IDs that may lack a meaning at first mention", unexplained,
            lambda x: "{}: \"{}\"".format(x["id"], x["first_mention"][:140]))
    bare = [x for x in r["abbreviations"] if not x["spelled_out_at_first_use"]]
    listing("Abbreviations not spelled out at first use (skip those every reader knows)", bare,
            lambda x: "{}: \"...{}...\"".format(x["abbreviation"], x["first_context"].strip()))
    listing("Wordy phrases", r["wordy_phrases"],
            lambda x: "\"{}\" ({}x), try: {}".format(x["phrase"], x["times"], x["try"]))
    listing("Passive voice (check that the reader learns who acts)", r["passive_examples"],
            lambda x: "\"{}\" in \"{}\"".format(x["phrase"], x["sentence"][:110]))
    listing("Three sentences in a row that open with the same word", r["repeated_openings"],
            lambda x: "\"{}\", {}: \"{}...\"".format(x["word"], x["section"], x["starts"]))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--original")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    for f in a.files + ([a.original] if a.original else []):
        if not Path(f).is_file():
            sys.exit("No such file: " + f)
    reports = [check(f) for f in a.files]
    original = check(a.original) if a.original else None
    if a.json:
        print(json.dumps({"adrs": reports, "original": original}, indent=2, ensure_ascii=False))
        return
    print("\n\n".join(render(r, original if i == 0 else None) for i, r in enumerate(reports)))
    if len(reports) > 1:
        print("\nAll files: {:,} words".format(sum(r["words_total"] for r in reports)))


if __name__ == "__main__":
    main()
