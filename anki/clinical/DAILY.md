# Clinical Practice deck — nightly procedure

Goal: make Andrey (pediatric resident → GI → transplant hepatology) excellent at bedside pediatric hepatology.
The source is his own lessons in `hepatology/`. Each card is one short question he must answer from memory.

## What to make each night

1. **New lessons first.** Every `BB-DD` in `hepatology/` without `cards/hep_BB-DD.txt` gets one: usually 10–18 cards (a synthesis day 14: 3–6, only what is new).
2. **Deepen 3 older lessons.** Take the 3 lowest `BB-DD` whose card file has no `# deepened:` line. Read the whole lesson again (slides and chapter), compare with the cards that exist for the block, and add 4–10 cards on practical points not yet covered. Then add the line `# deepened: YYYY-MM-DD` under `# lesson:`. If nothing worthwhile is left, add only that line. When all lessons are deepened, skip this step.
   A lesson carded for the first time by this procedure (read in full) gets its `# deepened:` line at once.
3. **Original papers, optional.** At most 2 cards a night from a paper cited in tonight's lesson, only if its result changes what is done at the bedside and the lesson leaves it out. Verify on PubMed (WebSearch limited to pubmed.ncbi.nlm.nih.gov, then WebFetch of the abstract). Name the source in `why`. If the abstract cannot be read, skip it.

Read: `python3 extract_lesson.py BB-DD` and `pdftotext hepatology/BB-DD_*_audio.pdf -`. Both, in full.

## The test for every card

"Would knowing this change what I do, order, prescribe, say to the parents, or avoid, for a real child?" If not, no card.

**Make cards on:** diagnostic patterns and the test that settles them; thresholds that trigger an action; first step and next step; drug, dose, duration, monitoring, when to stop; contraindications and dangerous errors; mimics; when to refer or list for transplant; what to tell parents; mechanism only where it explains a treatment choice; a prognosis figure only if it is used in counselling or to time referral.

**Never make cards on:** number of patients, study design, trial names, authors, years, p-values, confidence intervals, hazard ratios, AUROC, registry sizes, response percentages of trial arms, "which study showed…", gene-discovery history, who wrote which guideline. A guideline name may appear only when documents disagree and that changes practice.

## Style

- Question: one line, ideally ≤ 15 words, one thing asked, one possible answer. Mini-cases are welcome ("Week 4 after Kasai, pale stools, GGT doubled, no fever. What is it?").
- Answer: what he should say aloud, in `<b>…</b>`, ideally ≤ 12 words. A list has ≤ 5 items; split longer ones.
- `why`: one short sentence or two: the reason, the trap or the next action. May be empty.
- Simple clear English, short words, standard abbreviations. No "both A and B", no yes/no without the reason.
- Doses with unit, interval and maximum if the lesson gives it.
- No duplicates: search `cards/` for the same fact first. A second card is fine only from a different angle (case vs fact).
- If a lesson contradicts another lesson or what you can verify in a current guideline, check the source and write the verified version; mention it in the final message.

## File format: `cards/hep_BB-DD.txt`

```
# lesson: Cholangitis after the Kasai
# deepened: 2026-12-20
001 | T | 2026-12-16 | Question? | <b>Answer</b> | Why (may be empty)
```

Separator is space-pipe-space. Types: D diagnosis, T treatment, A next step, X trap, P prognosis and counselling, M mechanism.
`added` is today's date in America/New_York. New cards take the next free id.

**Ids are permanent** (they are part of the Anki GUID): never renumber, reuse or delete an id. Wording of an old card may be corrected for a factual error or an unclear question; list it in the commit message. Never change `MODEL_ID`, the field list, deck names or the GUID rule in `build.py`.

## Build and check

Needs `pip install --break-system-packages genanki python-pptx` and pdftotext. From `anki/clinical/`:

1. `python3 check_numbers.py BB-DD BB-DD …` for tonight's lessons. Every NOWHERE line must be fixed or removed (a number from a verified paper is the only exception). The check finds wrong numbers, not wrong meanings: reread each dose and threshold against the lesson sentence yourself.
2. `python3 build.py`. The total must grow by exactly what was added. It regenerates the `.apkg` and `CHANGELOG.md`.
