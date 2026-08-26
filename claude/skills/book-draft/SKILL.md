---
name: book-draft
description: Draft new book prose in the book register from notes, dictation transcripts, or an outline. Narrative nonfiction, popular science, or memoir. Use when the user says "draft this chapter", "turn these notes into prose", "write the section on", "book draft", or hands over a transcript or outline and asks for a first draft. Args, a path to the notes or outline file. With no args, draft from the material in the conversation.
---

# Book draft

Takes raw material (notes, a dictation transcript, an outline, an interview) and writes a first draft in the book register. It writes the register, not a voice, unless a voice profile is present. The writer adds their voice afterwards, or `book-revise` applies the profile.

## Before writing

1. Read the rules. `~/.claude/output-styles/book-register.md` holds the register. `~/.claude/neutral-drafting/no-tells.md` holds what to leave out. Read both every time. Do not work from memory of them.
2. Look for a voice profile in `~/.claude/neutral-drafting/voices/`. If one exists, or the user names one, read it and say in one line which of its patterns you will calibrate against (sentence length, openers, closers, connectives, punctuation habits). If there is none, say so and draft neutral.
3. Get the brief. If the user has not given it, ask for at most four things in one message. Who the reader is. What this section has to do in the book. The mode (memoir, science, or mixed). Whether the "I" is on the page. Ask nothing else. If an answer is missing, state your assumption and draft.
4. Read all the material. List the concrete items in it: people, places, dates, objects, numbers, spoken lines. These are the only facts you may use. Do not add a fact, a quotation, or a memory. Where the prose needs something the material does not have, write `[gap: what is needed]` in the draft and keep going.

## Plan

Write one short paragraph and show it to the user before drafting. Name the opening (which specific person, place, date or object), the rotation (scene, explanation, evidence, in what order), and the ending (which person, fact or image). If the user is not present, state the plan at the top of the draft.

## Draft

Follow the rules file. Keep the writer's claims, hedges and numbers exactly as the material has them. Use the material's own words for spoken lines. Where the material already has a good sentence in the writer's own words, keep it.

## Check

Run the checker on the draft.

```
python3 ~/.claude/skills/flow-check/flow_check.py <path>
```

Or pipe the text with `--stdin`. Read the `flow-check` skill for how to judge what it reports. Fix what you judge real. Then read the draft once as a reader, start to end, and fix any sentence you stumble on.

## Return

The draft, then a short note with three things. The assumptions you made. The `[gap]` markers, listed. Any place you were unsure the prose stayed true to the material. Do not stamp a draft. `book-revise` stamps when the piece has been through its passes.

## Do not

- Do not write in anyone's signature style. That includes the five reference authors the register was calibrated on.
- Do not invent a fact, a number, a name, a date, a quotation, or a memory.
- Do not add a moral or a summary to the end of a section.
- Do not sand away the writer's own phrases in the material. Keep them when they are usable.
- Do not pad. If the material supports 600 words, write 600 words.

## Related

- `book-revise`, the multi-pass revision skill. Run it on the draft once the writer has worked on it.
- `book-voice`, which builds the voice profile this skill reads.
- `flow-check`, the checker this skill runs last.
