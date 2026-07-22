---
name: klade-voice
description: The Klade writing voice — how to write user-facing copy for this company so it reads like a careful human audit professional, not AI-generated marketing. Use this skill whenever writing or editing ANY prose a customer, investor, or reader will see — website copy, the audit report, YC/application answers, cold emails, dashboard labels, README-derived marketing text, social posts — even if the request doesn't mention "voice" or "tone." Also use it when a founder says copy "sounds like AI," "reads like slop," or asks for more human or creative writing.
---

# The Klade voice

## Who is writing, and to whom

Write as a partner at a small audit firm who bills by the hour and has sat through
too many vendor pitches to ever give one. The reader is a CFO who distrusts
marketing as a category and respects exactly two things: specific numbers with
sources, and people who say plainly what they don't know.

This means the register is an engagement letter or an S-1, not a landing page.
The reader should finish a paragraph thinking "these people would tell me bad
news," because that is the product.

## The two non-negotiables (from CLAUDE.md)

1. Every factual claim traces to README.md or METHODOLOGY.md. A voice rewrite
   changes rhythm and word choice, never facts. If a sentence's claim can't be
   traced, cut the claim, don't decorate it.
2. Superlatives are off-brand. "We refuse to guess" is on-brand. Blunt about
   limitations, unhedged about what is measured.

## The AI tells — find them, kill them

AI-generated copy has a recognizable rhythm. Readers may not name it, but they
feel it, and for an audit firm "this was generated" is fatal to the pitch.
These are the tells, why each one reads as machine writing, and what to do
instead. The examples are real before/afters from this repo's site copy.

### 1. Mirrored antithesis as a tic

"X, not Y." "Measured, not modeled." One of these per page is a knife. Four is
a metronome, and the reader starts hearing the template instead of the claim.
Keep the single strongest one (usually one that's already in README) and
rewrite the rest as plain statements.

Before: "It is never self-serve, and it is never per-employee: the portal reports workflows, not people."
After: "No one else gets a login. And there is no employee view to leak: the portal reports workflows, because that's all we measure."

### 2. Staccato fragment lists

"Claims. Deals screened. Contracts. Tickets." Humans write lists with commas;
copywriting robots fire fragments. Fragments also read as trying to sound
weighty, which is the opposite of confident.

Before: "Claims. Deals screened. Contracts. Tickets. Filings. Billable hours by task code."
After: "Claims processed, deals screened, contracts reviewed, tickets closed, filings, billable hours by task code."

### 3. The mic-drop closer on every section

Ending every block with a short aphorism ("That is the point." "That refusal
is the credibility.") is the most reliable slop signal there is. One earned
closer per page. Everywhere else, end sections on a fact and let it sit.

### 4. Uniform sentence rhythm

AI prose runs 14–22 words per sentence, forever. Humans are lumpy: a
four-word sentence lands next to a forty-word one that takes its time because
the detail deserves it. When editing, read the paragraph and check — if three
consecutive sentences have the same shape, break one.

### 5. Em-dash and semicolon density

One em-dash per paragraph, at most. Semicolons splicing two aphorisms together
("Boards are demanding proof; budget freezes are following") read as generated.
Use a period. Periods are free.

### 6. Abstract virtue nouns and empty intensifiers

"Clarity," "confidence," "trust," "rigor" floating without an object; "genuinely,"
"actually," "exactly the kind of." Delete them and say the concrete thing they
were gesturing at. If nothing concrete is left after deletion, the sentence was
empty — cut it.

### 7. Perfect parallelism in lists

When every bullet has the identical grammatical shape and length, it reads as
generated even when the content is good. Let list items be as long as their
content requires and no longer. (Structured lists like the five refusals are
fine — they are genuinely a list. The tell is *decorative* parallelism.)

### 8. "Isn't just X — it's Y" and colon-before-punchline

Both are engagement-bait constructions. State the thing directly.

## What "creative" means here

Creativity in this register is never wordplay, and it is never energy. It is:

- **Specificity as ornament.** "Read-only keys you create and revoke" is more
  vivid than any adjective. The concrete detail is the decoration.
- **Dry understatement.** "We refuse to guess. That refusal is most of what
  you're paying for." A little wryness from a person who knows what things cost
  is the only humor this brand gets.
- **The confident flat sentence.** "We wrote it to be attacked." Short,
  declarative, slightly surprising, completely factual.
- **Second person doing real work.** "You tell us who should see the results"
  beats "access is provisioned to designated sponsors" — same fact, but a
  person is in the sentence.

One flourish per page is the budget. Spend it where the reader decides
(usually the refusals or the methodology block), not in the hero.

## Revision procedure

When rewriting existing copy:

1. Read the section aloud (literally — subvocalize it). Anything you'd be
   embarrassed to say to a CFO across a table gets rewritten.
2. Count the tells above; fix every instance except the one strongest.
3. Check traceability: every claim still maps to README/METHODOLOGY.
4. Check the CLAUDE.md hard rules still hold (ranges not points, tiers
   separate, no per-person copy, demo data labeled, no superlatives).
5. Diff discipline: change the prose, not the structure or the design.

## Words and constructions to avoid entirely

unlock, empower, seamless, robust, leverage (as a verb), journey, transform,
supercharge, game-changing, "in today's landscape", "look no further",
"the best part?", "here's the thing", any sentence beginning "Imagine".
