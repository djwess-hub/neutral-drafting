---
name: book-voice
description: Build or update a writer's voice profile from samples of their own writing, so book-draft and book-revise can calibrate to it. Use when the user says "build my voice profile", "learn my voice", "book voice", or supplies writing samples for that purpose. Args, paths to five or more sample files, and optionally a profile name. Profiles are stored locally and never committed.
---

# Book voice

Turns a writer's own samples into a profile that the other skills read. A profile is measured numbers plus observed habits, with evidence for each habit quoted from the samples.

## Requirements

Five or more samples. Three thousand words or more in total. Mixed modes if the writer has them (a scene, an explanation, a memoir passage, a letter). The writer's own words. Ask directly: were any of these drafted or rewritten by an LLM? Exclude those, because a profile built on machine prose reproduces machine prose. Fewer than five samples, or fewer than three thousand words, is not enough. Say so and stop.

## Step 1. Measure

```
python3 ~/.claude/skills/flow-check/flow_check.py --profile <file1> <file2> ...
```

This prints the rhythm fingerprint across all samples. Mean, median and spread of sentence length. Share of very short and very long sentences. Paragraph length. Opener distribution. How often the last sentence of a paragraph is its shortest. Transition density. First-person density. Dialogue share. Punctuation habits (semicolons, parentheses, dashes, exclamation marks, question marks per 1,000 words).

## Step 2. Read

Read every sample for what a script cannot see.

- Signature moves. Recurring things the writer does on purpose. For each one, quote one short example from the samples as evidence. Aim for five to ten.
- How they open a section and how they close a paragraph.
- Favourite connectives and how they move between ideas.
- How they handle a number, a technical term, a quotation, and a moment of doubt.
- Anti-patterns. What they never do. This is half of a voice.
- Register range. How formal at their most formal, how loose at their loosest.
- Defaults. Spelling (British or American), tense, person, how they write numbers and dates.

## Step 3. Calibrate with the writer

Take one plain sentence from the samples. Show three rewrites, one in the measured profile, two deliberately off (one more formal, one more clipped). Ask which sounds like them. Then show the signature-move list and ask them to strike any that are not theirs.

## Step 4. Write the profile

Save to `~/.claude/neutral-drafting/voices/<name>.md`. Use this shape.

```
# Voice profile: <name>
Built <date> from <n> samples, <words> words.

## Rhythm fingerprint
(the numbers from Step 1)

## Openers and closers
## Signature moves (with evidence)
## Anti-patterns
## Defaults
## Where this profile overrides the register
(habits: punctuation, openers, connectives, sentence length)
## Where the register overrides this profile
(tells: anything in no-tells.md, even if the samples have it)
```

## Privacy

The profile and the samples stay on the writer's machine. The repo's `.gitignore` excludes `voices/` and `samples/`. Do not paste samples into a shared document or an issue. If the writer shares the profile with a collaborator, that is their choice to make.

## Updating

Rebuild when the writer has 3,000 new words. Keep the old profile as `<name>.<date>.md` so drift is visible.

## Related

- `book-draft` and `book-revise` read the profile.
- `flow-check` provides the measurements.
