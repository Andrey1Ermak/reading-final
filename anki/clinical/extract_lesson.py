"""Prints all slide text of a lesson: python3 extract_lesson.py 03-07   (listening chapter: pdftotext hepatology/BB-DD_*_audio.pdf -)"""
import glob, os, sys
from pptx import Presentation
HERE = os.path.dirname(os.path.abspath(__file__))


def walk(shapes):
    for s in shapes:
        if s.shape_type == 6: yield from walk(s.shapes)
        elif s.has_text_frame and s.text_frame.text.strip(): yield " / ".join(x.strip() for x in s.text_frame.text.split("\n") if x.strip())
        elif getattr(s, "has_table", False) and s.has_table:
            for r in s.table.rows: yield " | ".join(c.text.replace("\n", " ") for c in r.cells)


for i, sl in enumerate(Presentation(glob.glob(os.path.join(HERE, "..", "..", "hepatology", sys.argv[1] + "_*.pptx"))[0]).slides, 1):
    print(f"#{i}", *walk(sl.shapes), sep="\n")
