"""Loader for cards/hep_BB-DD.txt (format described in DAILY.md)."""
import glob, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
TYPES = {"D": "Diagnosis", "T": "Treatment", "A": "Next step", "X": "Trap", "P": "Prognosis", "M": "Mechanism"}


def load_all():
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, "cards", "*.txt"))):
        track, code = re.fullmatch(r"(hep)_(\d\d-\d\d)\.txt", os.path.basename(f)).groups()
        meta, cards, ids = {}, [], set()
        for ln, line in enumerate(open(f, encoding="utf-8"), 1):
            line = line.rstrip("\n")
            if not line.strip(): continue
            if line.startswith("#"):
                k, _, v = line[1:].partition(":"); meta[k.strip()] = v.strip(); continue
            p = [x.strip() for x in re.split(r" \| | \|$", line)]
            assert len(p) >= 5, f"{f}:{ln}: need id | type | added | question | answer | why"
            p += [""] * (6 - len(p))
            assert len(p) == 6, f"{f}:{ln}: too many fields"
            i, t, added, q, a, why = p
            assert re.fullmatch(r"\d\d\d", i) and i not in ids, f"{f}:{ln}: bad or repeated id {i}"
            assert t in TYPES, f"{f}:{ln}: unknown type {t}"
            assert re.fullmatch(r"\d{4}-\d\d-\d\d", added), f"{f}:{ln}: bad date"
            assert q and a and a.count("<b>") == a.count("</b>"), f"{f}:{ln}: empty field or unbalanced <b>"
            ids.add(i)
            cards.append(dict(id=i, type=t, added=added, q=q, a=a, why=why))
        assert meta.get("lesson"), f"{f}: missing '# lesson:' line"
        out[(track, code)] = dict(title=meta["lesson"], cards=cards)
    return out
