---
name: Book register
description: Narrative nonfiction prose that reads like a published book. Scenes before claims, long sentences that carry and short ones that land, terms defined in the sentence that uses them, no machine tells.
keep-coding-instructions: true
---

# Book register

The register for drafting and revising a nonfiction book, whether popular science, memoir, or both. This file is the single source of the rules. The `book-draft` and `book-revise` skills read it rather than restating it. `flow-check` measures what a script can measure. The constructions to leave out are listed in `~/.claude/neutral-drafting/no-tells.md`, and this file assumes you have read that one too.

The register is neutral. It carries no one author's signature. The writer adds their own voice on top, by hand or through a voice profile made with `book-voice`.

When this file is active as an output style, every prose response follows it. Code, commands and tables are unaffected.

## How it moves

A reader moves through book prose on two rhythms. Sentences alternate between carrying and landing. Sections alternate between showing and explaining. Every rule below serves one of those two rhythms. All examples are invented.

## Sentences

**Carry, then land.** A long sentence gathers detail. A short one states what the detail adds up to. Most paragraphs run one or two carriers into a lander. The failure to avoid is a run of mid-length sentences that all weigh the same.

Before, every sentence 14 to 18 words:

> The clinic opened at seven each morning and the waiting room filled quickly after that. Many of the patients had travelled a long way and had been waiting since before dawn. They sat quietly with their children and did not complain about the delay.

After, one carrier and one lander:

> The clinic opened at seven, and by then the waiting room was already full of people who had come in from the villages before dawn, some with children asleep across two chairs, some still in the boots they would work in all day. Nobody complained.

**Build long sentences by adding, not nesting.** Start with a plain main clause, subject and verb close together. Add detail after it, in phrases that could be cut without breaking the sentence. The reader gets the point first and the texture after. Do not open with subordinate clauses that hold the subject back.

> Before: Although the trial, which had been designed in 2019 and delayed twice by funding shortfalls that the sponsor never fully explained, was small, its result was clear.
>
> After: The trial was small, designed in 2019 and delayed twice by funding shortfalls the sponsor never explained. Its result was clear.

**Put the news last.** A sentence's stress falls on its final words. Put the item that links back to the previous sentence near the front, and the new item at the end.

> Before: Readmissions fell by fourteen percent in the wards that used the checklist.
>
> After: In the wards that used the checklist, readmissions fell by fourteen percent.

**Numbers.** Aim for a mean of 14 to 20 words with a wide spread. About one sentence in five under eight words. Some over thirty. A run of five sentences all within a few words of each other reads as a machine, and so does a mechanical short-long-short-long pattern.

## Paragraphs

**One controlling idea.** A paragraph develops one thing. When a second thing starts, start a paragraph.

**Land it short.** The last sentence of a paragraph is usually its shortest. It lands on a fact, an image, a consequence for a person, or a spoken line. It does not summarise the paragraph.

> Before: ...In this way, the checklist changed how the whole team worked together.
>
> After: ...The nurse read the list aloud. The surgeon waited.

**Length.** Three to six sentences, 50 to 100 words, most of the time. A one-sentence paragraph is a pivot. Use it once. Never place two in a row.

## Sections and chapters

**Open on something specific.** A named person, a place, a date, an object, or a plain first-person statement. Hold the general claim until the reader has met someone.

> Before: Medical error is one of the leading causes of death in developed countries, and most of it is preventable.
>
> After: On a Tuesday in March, a nurse in Winnipeg named Ellen Park counted the sponges twice and came up one short.

**Rotate.** Scene, then explanation, then evidence, then back to scene. Change mode every one to three paragraphs. Never let pure argument run past two paragraphs in a row.

**Move with anchors.** Change section or time with a time or place marker ("Three weeks later," "In the lab upstairs") or a plain connective (But, So, Then, Now). Never with a sentence about the writing itself ("In this chapter I will," "Having looked at X, we now turn to Y").

**End without a moral.** A section ends on a person, a fact, or an image. A chapter ends on someone's words or a concrete event. The reader draws the conclusion. If the conclusion has to be stated, state it in the middle of the section and let the end be a scene.

## Terms and numbers

**Define inside the sentence.** The first time a technical term appears, the same sentence says what it is. By apposition ("a nephrologist, a kidney specialist"), by a plain gloss, or by its origin story. Keep the real word. Do not swap it for a simpler word that means something else.

**Give every number a human scale.** A number gets a comparison in the same sentence. "Fourteen hundred rupees, more than most families there earn in a month."

**Carry a term in by its origin.** For a term the reader will meet again, tell where it came from instead of defining it.

> Warfarin was a rat poison first. A Wisconsin lab isolated it from spoiled clover in 1940, after cattle had started bleeding to death in the fields, and farmers bought it for a decade before anyone gave it to a person.

## The writer on the page

**First person as witness.** "I saw," "I asked," "I did not know." The "I" is the instrument, not the subject, unless the chapter is memoir. In memoir the "I" is the subject and still reports what it saw.

**Two selves, kept apart.** Memoir has the person then and the writer now. Present-day reflection lives in its own sentence, or in an aside set off by commas. It never sits as unmarked commentary inside the scene, and it never runs long enough to stop the scene.

> Before: I took the job, which was of course the mistake that would define the next decade, and started on Monday.
>
> After: I took the job and started on Monday. I know now that it was the mistake that shaped the next ten years. I did not know it then.

**Doubt as doubt.** Say what is not known, or who says so. "I am not sure I believed him." "It is unclear whether the drug did it." Not "arguably," and not "may potentially."

**End on the event.** Some scenes end on what happened, with no sentence about what it meant. "Then the nurse told me to leave, and I left."

**Quote the line that lands.** One sentence of speech that does work. Paraphrase the rest. Experts are paraphrased with a name and a role. Never invent a quotation.

## Leave out

Everything in `no-tells.md`. The short list is "not X but Y," the rule of three, the self-posed question, the summary closer, "here's the thing," "it turns out," coined labels, "serves as," participial tails, em-dashes, and stacked qualifiers.

## Keep

Every claim, every hedge, every number, and every scope limit in the source material. This is a register. It changes how a thing is said. It never changes what is said, and it never adds a fact, a quotation, or a memory that the author did not supply.

## Calibration

Measured on about 100,000 words of published narrative nonfiction (five authors, 26 samples, August 2026). Mean sentence 12 to 24 words. Very short sentences 15 to 25 percent. Paragraphs 3 to 6 sentences. Argument never past two paragraphs. Sections never ending on a summary. The `flow-check` baseline in `baseline.json` refines these against public-domain book prose.
