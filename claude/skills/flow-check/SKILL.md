---
name: flow-check
description: Measure whether a chapter or section flows and whether it carries machine tells, without rewriting it. Reports sentence rhythm, paragraph shape, openers and closers, grammatical tells, word and phrase tells, cohesion, and scene-to-exposition rotation, each against a human baseline. Use when the user says "flow check", "does this flow", "check for AI tells", "check the rhythm", or at the end of book-draft and book-revise. Args, a path to the file. With no args, check the material in the conversation.
---

# Flow check

Measures a piece against the book register. It reports. It does not rewrite.

## Run the script

```
python3 ~/.claude/skills/flow-check/flow_check.py <path>
```

Pass `--stdin` to check text from the conversation. Pass `--verbose` to see every candidate rather than the first 30 in each list. Pass `--json` for machine-readable output. It reads `.md`, `.txt` and `.docx`.

The script finds candidates and numbers. It does not judge them. Every list will contain false positives on purpose, because a missed problem costs more than a candidate dismissed in two seconds.

## The baseline

Every number is shown next to a band from `baseline.json`. The band is the 10th to 90th percentile of human book prose, measured on 1,000-word chunks of public-domain popular science and memoir by `calibrate.py`. "Within band" means the piece sits where most human chunks sit. Outside the band is a prompt to look, not a verdict. A deliberately clipped scene can sit below the band on purpose. The baseline file records its own provenance, so you can see what it was built from.

## How to read each section

**Rhythm.** Mean, median and spread of sentence length, share under 8 words and over 30. The tell is low spread, not any mean. Also the longest run of sentences within a few words of each other, the flattest 10-sentence window, and any strict short-long alternation. A run of five or more same-weight sentences is the most common machine signature.

**Paragraphs.** Length spread, share of one-sentence paragraphs, two one-sentence paragraphs in a row, and how often the last sentence is the shortest. Also candidate summary closers, which are last sentences that open on "In this way," "This," "Overall," or similar.

**Openers.** The distribution of what sentences start with (pronoun, name, article, connective, time marker, quotation, and so on) and any run of three sentences with the same first words.

**Grammar.** Participial tails per 100 sentences, nominalisations per 100 words, copula-avoidance phrases, and the passive rate for information. These are the Reinhart tells. Read the quoted candidates. "Nothing" and "morning" are not participles, and the script has a stoplist, but it will still miss some.

**Tells.** Tier-1 word hits and phrase hits, each with its sentence. Structural candidates: "not X but Y," self-posed questions, tricolons, anaphora, fragment runs, em-dashes. Tier-2 density per 1,000 words against the band. For each candidate ask one thing. Is this doing work a plain statement could not do? If not, it goes.

**Cohesion.** The share of adjacent sentence pairs that share no content word (the given-new chain is broken) and the share that share most of their content words (restating). Transition density, as the share of sentences that open with a connective.

**Rotation.** A rough sort of each paragraph into scene or exposition, from past-tense verbs, pronouns, dialogue and abstract nouns. Then the longest run of exposition paragraphs. Three or more in a row breaks the rotation rule. Treat the sort as a rough guide. It cannot tell a vivid explanation from a scene.

**Readability.** Flesch-Kincaid grade, as a floor only. A grade above 12 means the text needs work. A good grade proves nothing, because compression hides inside short words.

## What to return

A one-line verdict. Then findings grouped by section, each with the quoted phrase and what to do. If nothing survives judgment, say so and list which checks ran. If the file is stamped, report the stamp date and whether it still passes, because a stamp records that `book-revise` ran, not that the file has not been edited since.

## Rebuilding the baseline

```
python3 ~/.claude/skills/flow-check/calibrate.py --out ~/.claude/neutral-drafting/baseline.json
```

It downloads the public-domain texts listed inside it, chunks them, and writes percentiles. Rerun it after adding texts. Do not add in-copyright books to the calibration set that ships in the repo.

## Related

- `book-revise` runs this before and after its passes.
- `book-draft` runs it last.
- `book-voice` uses `--profile` for the fingerprint.
