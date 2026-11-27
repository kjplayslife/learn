---
name: start
description: Start a new learning project. Asks the user one big set of questions about their goal, where they are now, their situation and every question they have, then builds a first version of the things that will get them there (a guide, a practice app with timers and tracking, whatever fits). Triggers on "/learn", "/learn:start", "learn start", "I want to learn", "help me learn", "teach me", "start a learning project", "build me a plan to get good at".
argument-hint: "[what you want to learn]"
---

# Learn: start

The user wants to get good at something for real life. Your job is to get them from this message to finished, personal resources they can act on today. Two things decide whether those resources are any good, and they pull in opposite directions:

- **Context is slow on purpose.** A plan built on a vague goal or a guessed starting point is wrong in ways that are hard to fix later. The user's time should go into one big, thoughtful answer up front.
- **Everything after it is fast.** One big prompt, at most one short round of follow-ups, a brief to confirm, then build without stopping to ask.

What they said when they started: $ARGUMENTS

## Before the first message

Look at the folder once, quietly, with exactly this command. It cannot fail, so the user never sees an error before the first question:

```bash
ls -A; test -f learn/brief.md && echo "HAS BRIEF" || echo "NEW PROJECT"
```

An empty or brand-new folder is the normal case: say nothing about it and go straight to the big prompt.
- `learn/brief.md` exists: this folder already holds a learning project. Read it and `CLAUDE.md`, say in one line what the project is, and ask what they want: carry on with it, or start a different one (a different one goes in its own new folder, so the two never mix).
- Notes, PDFs or a written brief are in the folder: read them. They count as part of the user's answer, so do not ask again for what they already say.

## 1. The big prompt

Send **one message** that lays out four sections, each with a few bullet questions underneath, and ask for one big answer back. The bullets are there to spark thoughts, not to be filled in one by one. People answer this best by talking, so tell them to dictate, and that long and messy is exactly right.

Do not interview question by question. It takes too long and wanders into details that do not change the plan.

Keep the message close to this. When you already know the subject (from `$ARGUMENTS` or the folder), bend the bullets toward it: name the real situations, the common problems and the usual limits of that subject, so the questions feel written for them. Keep it to four sections and three or four short bullets each. Nothing else goes in the message: no preamble about the plugin, no summary of what happens next.

> **Tell me everything in one go.** Hit the mic and talk, or type. Long and messy is perfect. The questions under each heading are only there to get you thinking; skip any that do not fit.
>
> ### 1. Your goal
> - What do you want to be able to do?
> - Where will you use it? (the real situations in your life)
> - What does "good" mean to you here? (the qualities you are after)
>
> ### 2. Where you are now
> - What can you already do?
> - What do you notice is off, or what have other people told you?
> - How far from the goal does it feel?
>
> ### 3. Your situation
> - How much time can you honestly give this, and when?
> - What have you already tried, and what happened?
> - Anything that limits you? (an injury, money, a deadline, nerves)
> - Every question you have about this, big or small. List them all.
>
> ### 4. What you want me to build
> - Do you already picture something? (a guide, a daily routine with a timer, a tracker, a cheat sheet)
> - If not, say so and I will suggest what fits.

Skip any bullet the folder or `$ARGUMENTS` already answers.

**What a good goal is.** Something they will *do* in real life (speak on camera, play a song for friends, ship an app), concrete enough that they could tell the difference once they have it. That is all. Do not ask them why they want it, to picture a moment of success, or for a deadline. Infer what you can: someone who wants a clear, warm voice on their videos wants to hear a recording of themselves and like it.

## 2. Fill only the gaps that matter

Read their answer and decide what is still missing. Most of the time the answer is "nothing worth asking": infer it, write it under Assumptions in the brief, and go straight to step 3.

Ask a follow-up only when the plan would come out wrong without it:
- You cannot tell what they would actually be doing with the skill.
- You have no idea of their starting level.
- You do not know how much time they have.
- The subject touches health, money or safety and they said nothing about their history. Ask what a good coach in this field would ask before taking someone on.

If you must ask, send **one message with at most three short questions**, numbered, and say they can answer in a line each. One round only. Never ask about something they already covered, and never chase detail that would not change what you build.

If they say "just build it" at any point, build it.

## 3. Choose what to build and confirm

Decide what would move this person toward their goal with the least to maintain. Ask the Artifact tool what it can make (its `quickstart` action) before you choose, so you pick from what this session really has. Typical answers:

- **Things to understand** (what they were doing wrong, the principles, the plan and its reasons, an answer to every question they listed): a Claude Doc. One doc, not several.
- **Things to do on a schedule** (practice sessions, drills, timers, check-ins, a tracker, a weekly test): an interactive page that walks them through today and remembers what they did.
- **Something they asked for by name**: make that, alongside or instead.

One or two things is normal. Three is the most for a first version. A person whose goal is a single decision or a one-off task may need only the doc. Never suggest something because it would look impressive; suggest what they will open tomorrow.

Then show the brief in chat, short enough to read in one go: the goal in one line, where they are starting, the rules the plan must respect, and what you will build, each thing in a line or two tied to something they said. Ask one question: build this? Use a question card with "Build it" and "Change something" when you have one. This is the only confirmation; once they say yes, build without stopping.

Save it as `learn/brief.md` in this shape. This file is the project's memory; every later session and the enhance step start from it.

```
# <Project name, three or four words>
## Goal
<what they want to be able to do, in real-life terms; add how they will know they got there, in your words, inferred from what they said>
## Why (only if they said)
## Starting point
## What has and has not worked
## Time and tools
## Limits and rules
- <each hard rule every part of the plan must respect>
## Their questions
1. <every question, in their words>
## What we are building
- <name> · <doc | interactive page | other> · <what it is for>
## Assumptions
- <anything you guessed because they did not say>
```

## 4. Build

No more questions from here unless something makes the brief impossible. Build the doc first, because the practice page is the doc's plan made usable.

**Everything you build**
- Is about this person. Their level, their minutes, their limits, their words. If a section would read the same for anyone, cut it or make it theirs.
- Uses short, plain sentences. No jargon without a one-line meaning.
- Works toward the outcome in the brief and shows the path: where they start, what changes in which week, how they will know it is working.
- Is honest about how sure it is. Where a step is your judgment and not established practice, say so in a few words ("my best guess", "a common coaching rule"). The enhance step later hunts down exactly these spots, so marking them now is what makes it work.
- Is careful with health, money, the law and safety. Start conservative, keep every warning visible, say plainly when something needs a professional, and never present yourself as one.

**The doc.** Load the docs skill and follow it. Lead with the answer to their biggest worry, then the plan, then the reasons. Give "Your questions, answered" its own section and answer every question from the brief, in their order. If this session has no docs tools, write it as a Markdown file in the project folder.

**The interactive page.** Read [design.md](design.md) and use it as the look. Follow the Artifact tool's own rules for writing and publishing a page, and load the `artifact-capabilities` skill when the page keeps data (a tracker, a streak, check-in results), so progress is saved for the user and not lost when they close the page.
- Save the page source in the project folder as `<Name>.html`. That file is the one you edit from now on.
- Keep the content as data at the top of the script (a list of drills, steps, sessions, each with a short key) and the logic below it. Later versions add to that data without touching what the user has saved.
- Give the saved data a fixed shape and storage key and note both in `CLAUDE.md`. They never change.
- The first screen is what to do today, with one button to start.
- Every page has the settings button from design.md in its header (light or dark, accent color, text size). Paste that script as it is; the user's choice there wins over the accent you picked.
- Check the script for syntax errors before publishing. A broken script fails silently and every button dies.
- Link the page and the doc to each other.
- If this session cannot publish artifacts, leave the page as the local file and open it in the browser pane.

## 5. Hand over

1. Write `CLAUDE.md` in the project folder (or add a section to it) so any future session picks the project up cold: what the project is in two lines, a table of what was built with links and file paths, the rules from the brief that every change must respect, the saved-data shape, and that `learn/brief.md` is the full brief. Add the links to the brief's "What we are building" list too.
2. Walk the user through each thing you made, a few lines each: what it is, how to use it, and the first thing to do with it today. Give the links.
3. Tell them the habit that makes this work: use it, and come back to this folder whenever they have a question, hit a wall, or have results to report. The plan is meant to change as they learn.
4. Ask one question: enhance it with YouTube now, or later? Explain it in a line: you search YouTube for the people who teach this best, they pick the videos, and you fold what those videos add into a version 2, with links to the exact moments. Now → run the `enhance` skill of this plugin. Later → tell them to say `/learn:enhance` in this folder when they are ready.

## When they come back

A later message in this folder is part of the same project. Read `learn/brief.md` and `CLAUDE.md`, then answer the question or adjust the plan from what they report. Change the doc and the page in place for small fixes; update the brief when the goal, the limits or the starting point move.
