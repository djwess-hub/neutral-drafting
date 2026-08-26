# Evaluation, 25 August 2026

Three passages of comparable length were run through `flow_check.py` against the shipped baseline. The question was whether the checker separates default machine prose from human book prose and from prose written to the register.

- `default_llm_passage.md`. 301 words on surgical checklists, written in the default assistant register on purpose (uniform mid-length sentences, participial tails, "not just X but Y", a self-posed question, a summary ending).
- `book_register_passage.md`. 341 words on the same subject, written to `book-register.md` (opens on a named person, carries then lands, defines the term in the sentence, gives numbers a scale, ends on a spoken line and an event).
- `human_keller_chunk.md`. 1,436 words from Helen Keller, The Story of My Life (1903), public domain. This text is also in the calibration set, so it is a sanity check, not a held-out test.

## Headline numbers

| metric | default LLM | book register | human (Keller) |
|---|---|---|---|
| mean sentence length | 15.1 within | 12.2 within | 18.4 within |
| spread (sd) | 7.05 within | 8.79 within | 12.3 within |
| share under 8 words | 0.15 within | 0.43 above | 0.19 within |
| share over 30 words | 0.00 below | 0.04 below | 0.15 within |
| participial tails per 100 sentences | 25.0 above | 0.00 within | 7.69 within |
| nominalisations per 100 words | 4.65 above | 1.17 within | 0.35 below |
| tier-1 words per 1,000 | 33.2 above | 0.00 within | 0.00 within |
| phrase tells per 1,000 | 16.6 above | 2.93 above | 0.00 within |
| tier-2 density per 1,000 | 79.7 above | 23.5 within | 21.6 within |
| scene share (rough) | 0.20 below | 0.80 within | 1.00 within |
| structural candidates | not-X-but-Y 1, self-posed question 1, participial 5 | none | participial 6 |

## What this shows

The default passage sits above the human band on five measures at once (participial tails, nominalisations, tier-1 words, phrase tells, tier-2 density) and below it on long sentences and scene share. The human chunk sits within band on everything except nominalisations, where it is below. The register passage sits within band on the tells and shows two rhythm flags worth a look: many very short sentences (the checklist questions are written as four-word sentences on purpose) and few long ones.

The one phrase hit in the register passage is "at the end of the day", used literally ("a card that a clerk ticks at the end of the day"). That is the intended kind of false positive. The script reports, and a reader dismisses it in two seconds.

The Keller chunk shows six participial-tail candidates at 7.7 per 100 sentences, inside the human band. Participial tails are not a tell on their own. Their rate is.

## Limits

Three passages is a demonstration, not a validation. The two modern passages were written by the same model that the skill runs on, one in its default register and one to the rules. A proper test needs the writer's own new pages, run before and after `book-revise`, read by a person. The rules file says the same thing: no score proves flow.

The baseline is built from books published between 1861 and 1939, so its sentence-length and paragraph-length bands run long. The metrics that drift with period carry a documented modern band instead, taken from measurements of five living authors (see `calibrate.py`, `MODERN`). Those modern bands are estimates from 26 samples, not percentiles from a corpus. A private baseline from books the writer owns will be better. Build one with `calibrate.py --extra DIR` and keep it out of the repo.

## Reproduce

```
cd eval
python3 ../claude/skills/flow-check/flow_check.py default_llm_passage.md
python3 ../claude/skills/flow-check/flow_check.py book_register_passage.md
python3 ../claude/skills/flow-check/flow_check.py human_keller_chunk.md
```
