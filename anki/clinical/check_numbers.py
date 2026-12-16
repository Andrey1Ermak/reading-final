"""Safety net: every number on a card must occur in its lesson (slides or listening chapter).

Usage: python3 check_numbers.py [BB-DD ...]   (default: all lessons)
Prints cards whose numbers are not found in the lesson itself; "block" = found elsewhere in the same block,
"NOWHERE" = not found in the block at all. Each NOWHERE line must be corrected, removed, or confirmed on purpose.
Needs: python-pptx, pdftotext.
"""
import glob, os, re, subprocess, sys
from functools import lru_cache
from pptx import Presentation
from cards import load_all

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = {"hep": os.path.join(HERE, "..", "..", "hepatology")}
NUM = re.compile(r"\d+(?:[.,]\d+)*")
UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: (i + 2) * 10 for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}


def norm(n):
    n = n.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+", n) else n.replace(",", ".")
    return n.lstrip("0") or "0" if "." not in n else n.rstrip("0").rstrip(".")


def words(text):
    """Numbers spelled out in the listening chapter: 'thirty-eight point six' -> 38.6, 'two hundred' -> 200."""
    out, cur, seen = set(), 0, False
    toks = re.findall(r"[a-z]+", text.lower())
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in UNITS: cur += UNITS[t]; seen = True
        elif t in TENS: cur += TENS[t]; seen = True
        elif t == "hundred" and seen: cur *= 100
        elif t == "thousand" and seen: cur *= 1000
        elif t == "point" and seen:
            d = ""
            while i + 1 < len(toks) and toks[i + 1] in UNITS and UNITS[toks[i + 1]] < 10:
                i += 1; d += str(UNITS[toks[i]])
            if d: out.add(norm(f"{cur}.{d}"))
            out.add(str(cur)); cur, seen = 0, False
        elif t == "and" and seen: pass
        elif seen: out.add(str(cur)); cur, seen = 0, False
        i += 1
    return out


def shapes(sh):
    for s in sh:
        if s.shape_type == 6: yield from shapes(s.shapes)
        elif s.has_text_frame: yield s.text_frame.text
        elif getattr(s, "has_table", False) and s.has_table:
            for r in s.table.rows: yield " ".join(c.text for c in r.cells)
        elif getattr(s, "has_chart", False) and s.has_chart:
            for p in s.chart.plots:
                for se in p.series: yield " ".join(str(v) for v in se.values)


@lru_cache(None)
def lesson_numbers(track, code):
    nums = set()
    for f in glob.glob(os.path.join(LESSONS[track], code + "_*")):
        if f.endswith(".pptx"):
            t = "\n".join(x for sl in Presentation(f).slides for x in shapes(sl.shapes))
        else:
            t = subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True).stdout
            nums |= words(t)
        nums |= {norm(n) for n in NUM.findall(t)}
    return nums


def main():
    want, bad = set(sys.argv[1:]), 0
    by = load_all()
    for (track, code), les in sorted(by.items()):
        if want and code not in want: continue
        own = lesson_numbers(track, code)
        for c in les["cards"]:
            txt = re.sub(r"<[^>]+>|PFIC\d|BSEP\d(/\d)*|FIC1|JAG1|NOTCH2|CK\d+|IgG|C3|CYP\w+|\w*[A-Z]\w*\d\w*", " ", c["q"] + " " + c["a"] + " " + c["why"])
            miss = [n for n in map(norm, NUM.findall(txt)) if n not in own and n not in {"1", "2", "3"}]
            if not miss: continue
            blk = set().union(*(lesson_numbers(track, k[1]) for k in by if k[0] == track and k[1][:2] == code[:2]))
            nowhere = [n for n in miss if n not in blk]
            bad += bool(nowhere)
            print(f"{'NOWHERE' if nowhere else 'block  '} {code}#{c['id']} {miss} | {c['q']} -> {c['a']} | {c['why']}")
    print(f"{bad} cards with a number found nowhere in their block")


if __name__ == "__main__":
    main()
