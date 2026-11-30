# Ben's writing style: audit rubric for SWE readings

Three sources, combined. Where they conflict, **plain English wins** (the
owner's standing decision, 2026-10-06).

## A. Ben's explicit rules (his AI writing guide)

Ben compared a Claude paragraph with his own rewrite of it:

> Claude: "The heading Your Tasks: appears with nothing beneath it. Nothing crashes, because a for loop over an empty list runs zero times. So the check is not there to prevent an error. It is there so that the user reads No tasks yet. Add one!, which tells them what to do next, instead of a heading over an empty space."
>
> Ben: "The heading Your Tasks: appears with nothing beneath it. Nothing crashes because a for loop is allowed to iterate over an empty list, it just runs zero times. Some users may correctly understand that there aren't any tasks, but others may believe that the program froze while trying to display tasks. So, rather than introduce uncertainty, the if statement causes the program to display a clear message about the state of the program ('No tasks yet') and what to do next ('Add one!') instead of showing a header and an empty space."

A1. **State the problem before the solution.** Say what goes wrong, and for whom, before what the code does about it.
A2. **Spell out the consequence, not just the judgment.** Never call something bad, unclear, risky, or confusing without saying what a person would wrongly believe or do because of it.
A3. **Every "so", "because", "therefore", "that's why" must follow from a premise already on the page.** If the justifying step is missing, write it.
A4. **State the rule, not only the result.** "A for loop is allowed to iterate over an empty list", not only "it runs zero times".
A5. **Prefer positive statements to "not X, but Y" / "X isn't…, it's…".** Keep the contrast only when a Fellow is likely to believe X, and only if the positive rule in a nearby sentence doesn't already clear it up.
A6. **The subject of an explanation is the actual code element, with an active verb.** "The `if` statement causes the program to display…", not "it is there so that…" or "the check" when the code has no thing called a check.
A7. **Break a quoted output or message into its parts and give each part its job** when the point is how the message works.
A8. **Brevity must not drop a reasoning step between sentences.** Short clipped sentences that each read fine, with the links between them missing, are the signature failure. A longer sentence that carries the link is better.

## B. Ben's rules for the curriculum docs (docs repo CLAUDE.md)

B1. **A hidden answer or reveal that traces execution or reasoning through 3+ steps: one step per bullet, each bullet keeps its own "so"/"because", and the general lesson goes in a separate paragraph after the list.** This applies to quiz feedback/explanations, `<details>` reveals, and "what happened" walkthroughs.
B2. **A named person is referred to by name, never by pronoun.**
B3. **Use only terms the reading (or an earlier lesson) teaches.** An untaught term is defined in the same or next sentence the first time it appears (the chapter does this for `timedelta`).

## C. Ben's voice, observed in his chapters

Original (JS, his own hand): "Consider this `Person` class." / "I want to make another class called `Student` that can do everything a `Person` can." / "Have you considered how arrays are able to use methods like `push` and `forEach`?" / "Notice that the `fullName` method is inherited… and is NOT overridden." / "Arrays are able to use array methods because: 1. … 2. …"
Python chapter (his review): "They are alike in most ways." / "That repetition costs more than typing:" / "a kind of event whose copy was left out would accept a capacity of `0` and sell seats that do not exist."

C1. **Direct, second person, plain, short paragraphs, occasionally funny.** Talks to "you". No hype, no throat-clearing, no "Let's explore".
C2. **Asks the reader a question before telling them** (a `Q:` in a `<details>`, or "Which lines are the same…?"), then answers in a list.
C3. **Names the concrete cost in the scenario's own terms** ("sell seats that do not exist"), not an abstraction ("data integrity issues").
C4. **Comparisons are laid out as parallel lists or a table** (same vs. different; kind vs. price vs. refunds), not as a paragraph of "while X…, Y…".
C5. **Bolds the one sentence or term that carries the idea** when it is introduced, sparingly.
C6. **"Because" with several reasons becomes a numbered list.**

## D. SWE rules that also apply (SKILL.md, prose-exemplars.md, owner feedback)

D1. Say the fact plainly; don't restate it as an abstraction.
D2. Never defer an answer you just set up ("more on this in section 5" when it can be said now; "that gap is what this is about").
D3. Natural subject and word order: no nominalizations ("a week of $250"), no stranded modifiers ("routes busiest first").
D4. No gendered pronouns for people. Every word means something ("innocent", "elegant", "powerful", "simply", "just" as filler).
D5. Refer to code by name, never by position ("the code above") unless literally adjacent and containing the thing.
D6. Direct, not wordy: cut wind-ups, restatement, hedges, meta-commentary about the reading. One idea per sentence, said once. Feedback strings 1–2 sentences, but rule A8 wins: keep a reasoning link even if it costs words.
D7. 6th–9th grade outside the vocabulary cards.

## Scope of an audit-and-fix pass

- Fix prose: section text, captions, hints, quiz prompts, every answer choice's feedback/explanation, reveals, reflection prompts, flip-card backs (card backs may stay close to the chapter's wording).
- Do NOT change: code, program output, activity mechanics, correct answers, scoring, the time estimate, the scenario's facts, the section structure. If a prose fix seems to need one of these, report it instead.
- A finding must be a real violation you can quote. Don't churn sentences that already pass. A reading that is mostly clean should get a short report.
