# Neutral drafting

Claude Code skills for drafting and revising a nonfiction book so the prose reads like a published book and carries no machine tells. Popular science, memoir, or both.

The register is neutral. It carries no author's signature. You add your voice on top, by hand or through a voice profile built from your own writing.

## What you get

| Item | What it does |
|---|---|
| `book-draft` | Writes a first draft from your notes, a dictation transcript, or an outline. Uses only the facts you supply and marks gaps. |
| `book-revise` | Reworks a chapter in seven ordered passes (structure, paragraphs, sentences, words, truth, tells, read-aloud) without changing what it says. Stamps the file when done. |
| `book-voice` | Builds a voice profile from five or more samples of your own writing, so the other two skills calibrate to you. |
| `flow-check` | Measures a piece against a human baseline and reports rhythm, paragraph shape, grammatical tells, word and phrase tells, cohesion, and scene-to-exposition rotation. It does not rewrite. |
| `book-register.md` | The rules file. Every skill reads it. It also works as a Claude Code output style. |
| `no-tells.md` | The shared list of constructions to leave out, with a tiered word lexicon. |

## Requirements

- Claude Code.
- Python 3.8+. The scripts use only the standard library.
- Network access, only if you rebuild the baseline.

## Install

```
git clone https://github.com/djwess-hub/neutral-drafting.git
cd neutral-drafting
bash install.sh
```

The script copies the files into `~/.claude/` and skips any file that already exists. To overwrite, run `bash install.sh --force`. Then restart Claude Code.

Files land here:

```
~/.claude/output-styles/book-register.md
~/.claude/skills/book-draft/SKILL.md
~/.claude/skills/book-revise/SKILL.md
~/.claude/skills/book-voice/SKILL.md
~/.claude/skills/flow-check/SKILL.md
~/.claude/skills/flow-check/flow_check.py
~/.claude/skills/flow-check/calibrate.py
~/.claude/neutral-drafting/no-tells.md
~/.claude/neutral-drafting/baseline.json
~/.claude/neutral-drafting/lexicon/
~/.claude/neutral-drafting/voices/        (your profiles, created empty)
```

## Use

### Draft a section from notes

```
/book-draft notes/chapter-3.md
```

If you have not given a brief, then the skill asks for one. The brief covers the reader, the section's job, the mode, and whether the "I" is on the page. The skill then shows you a one-paragraph plan, drafts, and runs the checker. It returns the draft with a list of `[gap]` markers where your notes did not supply what the prose needed. It does not invent facts, quotations, or memories.

### Revise a chapter

```
/book-revise chapters/chapter-3.md
```

The skill runs its passes in order and edits the file in place. It returns a change note grouped by pass and the before and after checker numbers. It also returns a `[verify]` list of every claim, number, name, and quotation it could not confirm from your material. It stamps the file with a `book_register:` line in the frontmatter.

### Check a piece without changing it

```
/flow-check chapters/chapter-3.md
```

Or run the script directly:

```
python3 ~/.claude/skills/flow-check/flow_check.py chapters/chapter-3.md
python3 ~/.claude/skills/flow-check/flow_check.py --stdin < draft.txt
python3 ~/.claude/skills/flow-check/flow_check.py --json chapters/chapter-3.md
```

Every number is shown beside the band for most human prose in books. Outside the band is a prompt to look, not a verdict.

### Build a voice profile

```
/book-voice samples/*.md
```

Supply five or more pieces of your own writing, three thousand words or more in total. The skill refuses samples that a large language model (LLM) drafted or rewrote. A profile built on machine prose reproduces it. The profile is saved to `~/.claude/neutral-drafting/voices/` and is never committed.

### Write every reply in the register

Run `/output-style` and pick **Book register**. This is optional. The skills work without it.

## The baseline

`baseline.json` holds the 10th to 90th percentile of every metric. The percentiles come from 984 chunks of about 1,000 words, drawn from ten public-domain books of popular science and memoir published between 1861 and 1939. Those books run longer in the sentence than modern narrative nonfiction. So the metrics that drift with period carry a modern band instead, taken from measurements of five living authors. The file records its own provenance.

To rebuild it, or to add books you own for a private baseline:

```
python3 ~/.claude/skills/flow-check/calibrate.py --out ~/.claude/neutral-drafting/baseline.json
python3 ~/.claude/skills/flow-check/calibrate.py --extra ~/my-books --out ~/.claude/neutral-drafting/baseline.json
```

Keep a baseline built from in-copyright books on your own machine.

## Privacy

Voice profiles and writing samples stay on your machine. The repo's `.gitignore` excludes `voices/` and `samples/`.

## How the rules were made

The register comes from measurements of about 100,000 words of published narrative nonfiction by five authors. It measures them. It does not imitate them. The tells come from three places. Wikipedia's essay on the signs of machine-generated writing. Two peer-reviewed word studies, Kobak et al. 2025 (released under a permissive open-source licence, MIT) and Juzek and Ward 2024. The grammatical findings in Reinhart et al. 2025, published in the Proceedings of the National Academy of Sciences (PNAS). `eval/RESULTS.md` shows the checker separating default machine prose from human prose and from prose written to the rules. It also states the limits of that test.

## Edit the rules

Edit `~/.claude/output-styles/book-register.md` for the register and `~/.claude/neutral-drafting/no-tells.md` for the tells. Every skill reads those two files, so one edit changes everything.
