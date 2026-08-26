---
name: book-revise
description: Revise a book chapter or section into the book register in ordered passes, without changing what it says. Narrative nonfiction, popular science, or memoir. Use when the user says "revise this chapter", "make this read like a book", "does this flow", "book revise", "line edit", or before a chapter goes to a reader. Args, a path to the file. With no args, revise the material in the conversation.
---

# Book revise

Reworks prose into the book register. It changes how things are said. It never changes what is said. Length may go up or down.

The work happens in passes, in order. Each pass has one job. Do not skip ahead, because a sentence fixed in pass 3 may be cut in pass 1.

## Pass 0. Read

Read `~/.claude/output-styles/book-register.md` and `~/.claude/neutral-drafting/no-tells.md`. Look for a voice profile in `~/.claude/neutral-drafting/voices/` and read it if present. Run the checker and keep its output as the "before".

```
python3 ~/.claude/skills/flow-check/flow_check.py <path>
```

Then read the whole piece once as a reader. Note every place you stumbled, lost the thread, or skimmed. Those notes drive the passes.

## Pass 1. Structure

Openings. Does each section open on something specific, and does the general claim wait until the reader has met someone? Rotation. Does argument run more than two paragraphs without a scene, a person, or a piece of evidence? Transitions. Anchors and plain connectives, or sentences about the writing? Endings. Does any section end on a moral or a summary? Move material. Do not rewrite sentences yet.

## Pass 2. Paragraphs

One controlling idea per paragraph. Split where a second idea starts. Merge where two paragraphs share one. Make the last sentence the shortest, landing on a fact, an image, a consequence for a person, or a spoken line. Cut summary closers. Check one-sentence paragraphs: one is a pivot, two in a row is a tell.

## Pass 3. Sentences

Carry, then land. Break any run of five sentences that weigh the same. Build long sentences by adding after the main clause, not by nesting before it. Put the news last. Fix participial tails, nominalisations and copula avoidance (see the grammatical tells in `no-tells.md`).

## Pass 4. Words

Every technical term defined inside the sentence that first uses it. Every number with a human scale in the same sentence. Tier-1 words and phrase tells out. Elegant variation reversed: repeat the word. Verbs doing the work that adjectives were doing.

## Pass 5. Truth

Sentence by sentence, ask one question. Is this true to the source, or did the draft just think it was? Anything the author did not supply gets a `[verify]` marker. Every quotation, number, date and name gets a look. Do not delete a claim. Mark it. This pass exists because drafting adds plausible detail, and plausible detail in a book is a correction in the next printing.

## Pass 6. Tells

Go through `no-tells.md` as a checklist. Run the checker again. This pass is last on purpose, because the earlier passes create new tells while fixing old ones.

## Pass 7. Read aloud

Read the piece once more for cadence, as if aloud. Fix the sentence you trip on, then move on. Do not start a new round of edits.

## Stamp and return

Stamp the file so the writer can tell it has been through this skill.

```
python3 ~/.claude/skills/flow-check/flow_check.py --stamp YYYY-MM-DD <path>
```

Pass today's date. Markdown gets a `book_register:` line in frontmatter.

Return four things. The revised text (edited in place when the input was a file). A change note grouped by pass, short. The before and after headline numbers from the checker (mean sentence length, spread, share of very short sentences, tier-1 hits, phrase hits). The `[verify]` list.

## When a voice profile is present

Calibrate to its numbers and habits. Where the profile and the register disagree, the profile wins on habits (punctuation, openers, connectives, sentence length) and the register wins on tells. A writer's real habit of starting sentences with "And" is a habit. A writer's real habit of "not X but Y" is still a tell, and the note should say so and leave the choice to them.

## Related

- `book-draft`, which produces the first draft this skill revises.
- `book-voice`, which builds the profile.
- `flow-check`, run before and after.
