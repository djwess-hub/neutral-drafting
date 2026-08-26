# No tells

This is the shared core of the neutral-drafting skills. It lists the constructions that mark prose as machine-drafted. `book-draft` and `book-revise` read it before they write. `flow-check` measures it. Edit it here and every consumer changes at once.

One instance of most items is harmless. Published writers use every one of them now and then. The tell is density. Rewrite when an item repeats on a page, or when three or more different items appear in one section.

## Structural tells

1. **Negative parallelism.** "It's not X, it's Y." "Not just X but Y." "Not because of X but because of Y." The reader processes the thing you said it is not before the thing it is. Say what it is.
2. **Rule of three.** Three adjectives, three examples, three parallel clauses, when the material has two or five. Use the real count.
3. **The self-posed question.** "The result? Devastating." "So what changed?" Do not ask a question you are about to answer in the next clause.
4. **The summary closer.** A paragraph or section that restates what the reader just read. End on the last fact, image or spoken line instead.
5. **The signposted conclusion.** "In conclusion," "Overall," "Ultimately," "In the end," "At the end of the day." Cut the signpost. If the paragraph still works, it was a summary closer too.
6. **The dramatic fragment run.** "Not once. Not twice. Every time." Fragments stacked for punch.
7. **The punch paragraph.** A one-sentence paragraph placed for effect. Allowed once as a pivot. Never two in a row.
8. **The pivot phrase.** "Here's the thing." "Here's the kicker." "The truth is." "It turns out." "Think of it as." "Imagine a world where." Each one promises a reveal that the sentence then has to deliver. Deliver it without the promise.
9. **Announcing the point.** "It's worth noting," "Importantly," "Interestingly," "Notably," "It's important to remember." If it is worth noting, note it. The announcement adds nothing.
10. **Anaphora.** The same opening words on three sentences or clauses in a row.
11. **Invented labels.** A coined two-word concept in title case or quotation marks, used as a refrain ("the Attention Tax," "the Second Shift Problem"). Describe the thing each time, or name it once and then use ordinary words.
12. **One metaphor beaten through a piece.** A figure introduced on page one and returned to on every page after.
13. **Stacked qualifiers.** "Could potentially," "may possibly," "arguably somewhat." Write the uncertainty once, as a plain statement of what is not known or who says so.
14. **The generic positive ending.** "The future looks bright." "And that makes all the difference." "Only time will tell."
15. **Performed sincerity.** "I'll be honest," "Let me be clear," "Frankly," "To be fair." A sentence is not made more honest by saying so.
16. **Dash asides.** A flourish attached with a dash. The neutral register uses no em-dashes. Use a comma, a full stop, or parentheses.
17. **The enlisting "we".** "We all assume that..." "We tend to think..." Name who assumes it, or say "I assumed."
18. **Elegant variation.** Renaming one thing to avoid repeating a word ("the surgeon... the physician... the clinician"). Repeat the word.

## Grammatical tells

These come from Reinhart, Markey, Laudenbach and others (2025), "Do LLMs write like humans?", PNAS. They are measured against the human rate in a matched corpus, so they hold even when word lists go stale.

- **Participial tails.** A main clause followed by a comma and an "-ing" clause that comments on it: ", highlighting the need for," ", underscoring how," ", ensuring that," ", reflecting a broader." LLM prose has these at 2 to 5 times the human rate. Give the second clause its own subject and its own sentence.
- **Nominalisations.** "The implementation of," "the utilisation of," "the provision of," "the facilitation of." 1.5 to 2 times the human rate. Use the verb. "They implemented it."
- **Copula avoidance.** "Serves as," "stands as," "boasts," "features," "represents," "acts as" where the meaning is "is" or "has."
- **Noun stacking.** "Patient outcome improvement strategy implementation." Unstack it into a clause with a verb.
- **Passives.** LLM prose has fewer agentless passives than human prose. Do not add them for that reason. When the agent is unknown or unimportant ("the drug was approved in 1974"), a passive is correct.

## Word tells

Two tiers, in `lexicon/`.

- **Tier 1** (`tier1_words.txt`, about 50 stems). Words that almost never belong in book prose in their abstract sense. Each occurrence is reported for the writer to judge. "Tapestry," "delve," "testament," "underscore," "pivotal," "realm," "showcase," "intricate," "garner," "bolster," "foster," "leverage," "navigate" (abstract), "landscape" (abstract), "journey" (abstract).
- **Tier 2** (`kobak_style_words.txt`, 407 words, MIT). The style words that rose sharply in 15 million PubMed abstracts after 2022. Many are ordinary in book prose ("across," "approach," "assess"). So the checker reports their density per 1,000 words against the human baseline, and never flags them one by one.

Phrase tells are in `tell_phrases.txt` and are reported one by one.

## What is not a tell

Short sentences. Long sentences. A one-sentence paragraph used once as a pivot. "But" and "So" at the start of a sentence. Repeating a word. First person. A plain summary at the end of a chapter that the author chose on purpose. Any single item on this page, once.

## Sources

Wikipedia, "Signs of AI writing" (WikiProject AI Cleanup), CC BY-SA 4.0, used as a source of observations, not copied. The tropes.fyi list by ossa-ma. Reinhart et al. (2025), PNAS, doi 10.1073/pnas.2422455122. Juzek and Ward (2024), arXiv 2412.11385. Kobak et al. (2025), Science Advances, doi 10.1126/sciadv.adt3813, MIT.
