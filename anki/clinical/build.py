"""Builds Pediatric_Hepatology_Clinical_Practice.apkg from cards/*.txt.

Card text lives only in cards/hep_BB-DD.txt. GUID = track + lesson + card id, so re-importing a newer deck
updates wording and keeps review history. Never change MODEL_ID, field order, deck names or the GUID rule.
"""
import hashlib, html, os, re
import genanki
from cards import TYPES, load_all

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Pediatric_Hepatology_Clinical_Practice.apkg")
ROOT = "Pediatric Hepatology — Clinical Practice"
MODEL_ID = 1839204517
BLOCKS = ["", "Hepatology toolkit", "Neonatal cholestasis", "Biliary atresia", "Alagille syndrome & ductopenia",
          "PFIC & genetic cholestasis", "Alpha-1 antitrypsin deficiency", "Wilson disease", "Autoimmune hepatitis",
          "PSC & sclerosing cholangitis", "Hepatitis B & D", "Hepatitis C, E & other infections",
          "Pediatric acute liver failure", "Drug-induced liver injury", "Portal hypertension", "Complications of cirrhosis",
          "Pediatric MASLD", "Metabolic liver disease", "CF & fibrocystic liver disease",
          "Intestinal failure, nutrition & gallbladder", "Vascular liver disease", "Liver tumors",
          "Liver transplant I — evaluation & surgery", "Liver transplant II — immunology",
          "Liver transplant III — complications & outcomes", "Liver in systemic disease", "Cross-cutting topics"]
FONTS = ["_abadi-regular.ttf", "_abadi-bold.ttf"]

CSS = """
@font-face{font-family:"Abadi";src:url("_abadi-regular.ttf");font-weight:400;}
@font-face{font-family:"Abadi";src:url("_abadi-bold.ttf");font-weight:700;}
.card{--ink:#1A1A1A;--navy:#1B355E;--grey:#5A5A5A;--rule:#D9DDE3;--paper:#fff;--bg:#E9ECF1;--red:#8C1C1C;--soft:#F1F4F8;
 font-family:"Abadi","Gill Sans","Segoe UI",Helvetica,Arial,sans-serif;font-size:18px;line-height:1.4;color:var(--ink);
 background:var(--bg);text-align:left;margin:0;padding:18px 10px;}
.nightMode.card,.nightMode .card,.night_mode .card{--ink:#E8E8E6;--navy:#A9C1E6;--grey:#A3A7AD;--rule:#343A43;--paper:#191C21;--bg:#0F1114;--red:#E07A74;--soft:#22272F;}
.box{max-width:680px;margin:0 auto;background:var(--paper);padding:20px 24px 22px;box-shadow:0 1px 3px rgba(0,0,0,.10);}
.top{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:var(--grey);margin-bottom:14px;}
.type{font-weight:700;color:var(--red);}
.q{font-weight:700;font-size:22px;line-height:1.3;color:var(--navy);}
.a{font-size:22px;line-height:1.35;margin-top:16px;padding-top:16px;border-top:2px solid var(--rule);}
.why{font-size:16.5px;margin-top:14px;padding:10px 12px;background:var(--soft);}
.src{font-size:12px;color:var(--grey);margin-top:16px;}
@media(max-width:480px){.box{padding:16px 16px 18px;}.q,.a{font-size:20px;}}
"""
FRONT = """<div class="box"><div class="top"><span class="type">{{Type}}</span><span>{{Block}}</span></div>
<div class="q">{{Question}}</div></div>"""
BACK = """<div class="box"><div class="top"><span class="type">{{Type}}</span><span>{{Block}}</span></div>
<div class="q">{{Question}}</div><div class="a" id="answer">{{Answer}}</div>
{{#Why}}<div class="why">{{Why}}</div>{{/Why}}
<div class="src">Lesson {{Lesson}}</div></div>"""

MODEL = genanki.Model(MODEL_ID, "Hepatology Clinical Practice",
                      fields=[{"name": n} for n in ("Question", "Answer", "Why", "Type", "Block", "Lesson")],
                      templates=[{"name": "Question → Answer", "qfmt": FRONT, "afmt": BACK}], css=CSS)


def safe(s):
    s = re.sub(r"&(?!\w+;)", "&amp;", s)
    return re.sub(r"<(?!/?b>)", "&lt;", s)


def main():
    decks, log, total = {}, {}, 0
    for (track, code), les in sorted(load_all().items()):
        n = int(code[:2]); name = f"{ROOT}::{n:02d} {BLOCKS[n]}"
        if name not in decks:
            decks[name] = genanki.Deck(int(hashlib.sha1(name.encode()).hexdigest()[:8], 16), name)
        for c in les["cards"]:
            decks[name].add_note(genanki.Note(
                model=MODEL, guid=genanki.guid_for("clinical-practice", track, code, c["id"]),
                fields=[safe(c["q"]), safe(c["a"]), safe(c["why"]), TYPES[c["type"]], html.escape(BLOCKS[n]), f"{code} · {html.escape(les['title'])}"],
                tags=[f"block{n:02d}", f"lesson::{code}", f"type::{TYPES[c['type']].lower().replace(' ', '_')}", f"added::{c['added']}"]))
            log.setdefault(c["added"], {}).setdefault(f"{code} {les['title']}", 0)
            log[c["added"]][f"{code} {les['title']}"] += 1
            total += 1
    pkg = genanki.Package(list(decks.values()))
    pkg.media_files = [os.path.join(HERE, "..", "work", f) for f in FONTS]
    pkg.write_to_file(OUT)
    with open(os.path.join(HERE, "CHANGELOG.md"), "w", encoding="utf-8") as f:
        f.write(f"# Clinical Practice deck — changelog\n\nCurrent build: {total} cards, {len(load_all())} lessons.\n")
        for d in sorted(log, reverse=True):
            f.write(f"\n## {d} (+{sum(log[d].values())})\n\n" + "".join(f"- {k}: {v}\n" for k, v in log[d].items()))
    print(f"{total} cards, {len(load_all())} lessons, {len(decks)} sub-decks -> {os.path.basename(OUT)}")


if __name__ == "__main__":
    main()
