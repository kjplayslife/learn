# Learn

A Claude Code plugin for getting good at something in real life. You tell Claude what you want to learn. It builds you a personal guide and a practice app, then improves both with the best YouTube videos on the subject.

## One folder for everything

Make one folder, for example **Learn Projects**, and open that same folder every time you use the plugin. Each thing you learn gets its own folder inside it, made for you:

```
Learn Projects/
  Meal Prep/
  Guitar Basics/
```

## The two commands

**`/learn:start`** in your Learn Projects folder.
1. Claude sends one big prompt in four sections: your goal, where you are now, your situation (time, what you have tried, every question you have), and what you want built. Answer it all in one go, by talking if you can. Long and messy is good.
2. It asks a follow-up only if something important is missing, then shows a short brief for you to confirm.
3. It builds version 1: usually a guide (a Claude Doc) and a practice page with timers and tracking. It depends on your goal.
4. It walks you through each one and asks whether to enhance now or later.

**`/learn:enhance`** in the same folder, any time after. Say which project if you have more than one.
1. First time only: a five minute setup for a free YouTube key. Claude walks you through it.
2. Claude finds where version 1 is thin and searches YouTube for exactly that.
3. You pick the videos on a Video Picker page that opens next to your guide. Bookmark the ones you want, press Save selection, and paste the message it gives you into the chat.
4. Claude reads the transcripts and builds version 2, with links to the exact moments in the videos. Version 2 is a new page and a new guide beside the originals, which stay exactly as they were. Your tracked progress is copied into version 2.

After that, use what it built and come back to your Learn Projects folder whenever you have a question or results to report.

## What you need
- The Claude desktop app (Code tab) or Claude Code.
- Python 3.9 or newer.
- [uv](https://docs.astral.sh/uv/), for the transcript step. Claude gives you the one-line installer if it is missing.
- A free YouTube Data API key. No payment details. Saved once, works in every project.
- Optional: a free [Supadata](https://supadata.ai) key. Only a backup for the days YouTube limits how many transcripts your computer can pull. Claude offers it if that happens.

## Install
```
/plugin marketplace add kjplayslife/learn
/plugin install learn@kj-builds-learn
```

## Where things live
- Your Learn Projects folder holds one folder per project, plus a `CLAUDE.md` that lists them.
- Inside each project:
  - `learn/brief.md`: your goal and context. `learn/changes.md`: what each version changed and why.
  - `learn/youtube/`: searches, your picks, transcripts.
  - `<Name>.html`, `<Name> v2.html`: the source of each version of a practice page.
- The YouTube key and your Claude plan are saved once per computer, outside your projects (`~/.config/learn-plugin/config.env`), so every project uses them and sharing a project folder never shares your key.
- A project made before this layout still works if you open its folder directly. To tidy up, move it into your Learn Projects folder.

## What is inside
```
skills/start/SKILL.md      the interview and the first build
skills/start/design.md     the shared look for practice pages
skills/enhance/SKILL.md    search, pick, read, build version 2
skills/enhance/setup.md    the YouTube key walk-through
skills/enhance/scripts/    yt.py (one script) and the picker page
```
