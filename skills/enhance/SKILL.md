---
name: enhance
description: Enhance a learning project with YouTube. Finds where the guide and practice page are thin, searches YouTube for the people who teach exactly that, lets the user pick videos on a picker page that opens beside their other pages, reads the transcripts, and builds a version 2 as a new, separate page and doc with links to the exact moments, leaving version 1 exactly as it was. Triggers on "/learn:enhance", "learn enhance", "enhance my learning project", "enhance with youtube", "add youtube to this", "done picking videos", "search for more videos", "run another round".
argument-hint: "[what to focus on]"
---

# Learn: enhance

The user has a version 1 built from your own knowledge and their brief. YouTube has what you lack: people demonstrating the technique, specialists giving real numbers, and coaches who disagree with the common advice. This skill finds those videos, the user chooses which to trust, and you fold what they add into a version 2 that sits beside version 1.

Focus for this run, if the user gave one: $ARGUMENTS

## How it runs

One script does the YouTube work. Always run it from inside the project's own folder (step 0 finds it), so begin every command with the `cd`:

```bash
S="${CLAUDE_PLUGIN_ROOT}/skills/enhance/scripts"
cd "<the project folder>" && python3 "$S/yt.py" <command>
```

(On Windows the command is `python`, not `python3`.) Everything it saves goes in `learn/youtube/` inside the project folder. Every path in this skill (`learn/brief.md`, `<Name>.html`, `CLAUDE.md`) is inside the project folder too.

## 0. Where are we

**Find the project first.** The user normally opens their main Learn Projects folder, which holds one folder per project. Look once:

```bash
test -f learn/brief.md && echo "THIS FOLDER IS A PROJECT"; find . -maxdepth 3 -path './*/learn/brief.md' 2>/dev/null
```

- This folder is a project → use it.
- Projects are listed below it → use the one the user named, or the one this conversation is already about, or the only one there is. If you still cannot tell, ask which with a question card listing them. Never guess between two.
- Neither → there is nothing to enhance yet. If the folder holds things worth enhancing that are not a learn project, make a project folder for them as the `start` skill describes, write a short brief there from what you find, show it in two lines, and go on. Otherwise run the `start` skill first.

Then read that project's `learn/brief.md` and `CLAUDE.md`.

Then look in `learn/youtube/` and resume from the right step, saying where in one line:
- nothing there → step 1
- `searches/` but no `selected.json` → step 3 (give the picker link from `learn/youtube/picker-link.txt`, or read the picks if they say they are done; if that file is missing, run `yt.py page` and publish the picker as in step 3)
- `selected.json` but missing transcripts → step 4
- transcripts but no `learn/changes.md` for them → step 5

## 1. Ready check

```bash
python3 "$S/yt.py" check
```

- **READY** → go on.
- **NOT READY** → read [setup.md](setup.md) and follow it, then come back here.
- **Claude plan: not asked yet** → ask once whether they are on Pro or Max and save it with `yt.py config plan pro` or `max`. It decides how many videos to read: Pro has less room, so aim for about 8 videos a round; Max can take about 25.

## 2. Search

Read everything that was built (the doc through the docs tools, the page from its `.html` file) and list the thin spots. A thin spot is a place where a video could change what the user does:
- a step you marked as your own judgment or best guess
- a technique named but never shown, where feel or form matters
- an instruction with no number (how long, how many, how often, how hard)
- a claim touching health, money or safety with nothing behind it
- one of the user's questions that got a general answer
- anything they have struggled with since, if they reported back

Write 6 to 9 search terms from those spots, not from the topic in general. Use the words a professional in the field would use, add the kind of person when it helps ("physical therapist", "luthier", "CPA"), and aim at least one term at finding a demonstration. Give the user one line per term saying what it is after. Then:

```bash
python3 "$S/yt.py" search "term one" "term two" "term three" ...
```

It keeps about 12 videos per term, drops Shorts, tiny channels, live streams and off-topic padding, and builds the picker page in `learn/youtube/picker/`. Useful flags: `--after 2024-01-01` for subjects that change fast, `--order viewCount`, `--max 20`, `--lang es`.

**Then select a starting set for them.** The search prints every new video (id, length, views, channel, title). Choose the ones you would pick in their place and save them:

```bash
python3 "$S/yt.py" suggest <id> <id> <id> ...
```

- Choose about the amount their plan reads in a round (8 on Pro, 25 on Max), fewer if fewer are good. Never pad.
- Judge by title and channel against the thin spots and the brief: does this video look like it answers one? Prefer someone who clearly teaches or practises the subject, a demonstration where form matters, and a spread across the thin spots over five videos on the same one. Skip clickbait, reaction videos and anything aimed at a different level than the user's.
- After a later search round, suggest from the new videos only. Earlier suggestions the user unselected stay unselected.

It is a head start, not a decision: the picker opens with these selected and the user unselects what they do not want.

## 3. The user picks

The picker is a published artifact, so it opens beside the guide and the practice page like everything else in the project. There is no local server and nothing for the user to install or start.

**Publish it** with the Artifact tool, exactly as the script prints:
- `file_path`: the full path it prints, ending `learn/youtube/picker/picker.html`
- `root`: the full path it prints, ending `learn/youtube/picker`; `files`: `["thumbs.json"]` (the thumbnails; a published page cannot load images from YouTube, so they travel with it)
- `capabilities`: `{"db": {}}` (this is what lets the page save the picks where you can read them)
- `icon`: `"video"`

Both files were just generated by the script from the search you ran: the page is the plugin's own template plus the list of videos, and `thumbs.json` holds only the thumbnails and channel pictures. Save the link it returns in `learn/youtube/picker-link.txt`.

Tell the user, briefly: the Video Picker is open next to your other pages with N videos already selected to save them time; unselect any they do not want and add others by clicking a video's bookmark (clicking the thumbnail opens it on YouTube); about N is a good amount (8 on Pro, 25 on Max); when you are happy press **Save selection**, copy the message it shows and paste it here, or tell me what else to look for. Give the link too. Then stop and wait. This is the only place the run waits.

- **They want another direction** → write new terms for it, run `search` again (it adds a round), and run `suggest` for the new videos worth adding, and publish the picker again **to the same link** (pass it as `url`). Their picks are kept, and the new suggestions are added to them. Tell them the page has the new videos.
- **They say done** (or paste the "Done picking" message) → read the picks from the page's database with the `ArtifactData` tool (load it with ToolSearch if needed): `action: "get"`, the picker's `url`, `collection: "picks"`, `doc_id: "current"`. The `ids` field is the list. Save and list them:
  ```bash
  python3 "$S/yt.py" picks <id> <id> <id> ...
  ```
  If it is far over the amount for their plan, say what that costs (slower, more usage) and ask whether to read all or let them trim; otherwise go straight on.
- **Their message contains "My picks:" followed by ids** → the page could not save for them, so the message carries the picks. Use those ids. If the picks come back empty and they pasted nothing, ask them to press Save selection on the page, copy the message and paste it here.

## 4. Transcripts

```bash
python3 "$S/yt.py" transcripts
```

The first run takes a minute while it fetches its libraries. Videos with no captions fail; say which, and carry on without them.

If it says YouTube is turning this computer away, that is a temporary limit, not missing captions. Read the "Transcript backup" part of [setup.md](setup.md) and give the user the choice it describes: wait, or set up the free Supadata backup. Do not carry on to version 2 with most transcripts missing.

Each transcript is `learn/youtube/transcripts/<id>.md`. Every paragraph starts with a ready-made timestamp link like `[4:20](https://www.youtube.com/watch?v=…&t=260s)`. **Those links are the only timestamps you may use.** Copy them; never write or adjust one by hand.

## 5. Read

Read every transcript in full with the brief and the thin spots in front of you. With more than about 10 transcripts, split them into even batches and give each batch to a subagent along with the brief, the thin spots and the note format below; merge what comes back.

Keep notes in `learn/youtube/notes.md` as you go, so nothing depends on memory:

```
## <Channel> · <Title> · <who they are, if they say>
- <timestamp link copied from the transcript> <what is said, one line> → <where it belongs> · adds | sharpens | corrects | shows | disagrees
```

Take only what would change what the user does or understands: a number, a cue that makes a technique click, a missing step, a limit, a way to measure, a demonstration worth watching, a correction. Judge each video before trusting it. Someone with stated credentials or a clear track record outranks a confident stranger, and two independent sources outrank one. If the videos are weak or add nothing, say so and stop here; a version 2 with nothing new in it is worse than none.

## 6. Build version 2

Do not ask for approval of a plan. Build it, then show what changed.

**Version 2 is a new thing beside version 1.** Never edit, rename, republish or open version 1 during this step. The user must be able to tell at a glance which is the original and which is the new one, and must never see the old page pop up half way through and take it for the result.
- **Interactive page:** copy `<Name>.html` to `<Name> v2.html` in the project folder and make every change in the copy. Publish the copy as a **new artifact** (no `url`), with `v2` in its `<title>` and beside the title on the page. The original file, its artifact, its link and its title stay exactly as they are. Publish once, when the page is finished and checked, so the first thing the user sees is the real version 2.
- **Doc:** leave the version 1 doc untouched. Create a new doc titled `<Title> v2`, built section by section from the original with the changes in place. The v2 page links to the v2 doc; the version 1 page keeps its link to the version 1 doc.
- **Local files** (Markdown, or a page that was never published): write `<Name> v2.<ext>` beside the original and leave the original alone.

If a version 2 already exists, the same rule moves up a number: copy the v2 file to `<Name> v3.html`, publish that as a new artifact, and leave v1 and v2 alone.

**Carry their progress over.** A new page starts empty, so right after publishing copy what they have tracked so far from the previous version into the new one. `CLAUDE.md` records where each page saves (the collection and document names). With the `ArtifactData` tool (load it with ToolSearch if needed): `list` that collection on the previous version's link, then write the same documents under the same names to the new link with one `batch`. A page's private data sits under `data/users/me`; shared data sits under its own collection names; copy both. This only fits if the saved-data shape and names stay exactly as `CLAUDE.md` records them: add fields, never rename or remove one. The new page must declare the same capabilities as the old one.
- Check one document came across, then tell the user in one line: their progress up to now is in version 2, and from here they use version 2 (anything they log in version 1 after this will not follow).
- You can only copy the private progress of the person running this session. If the page is shared with someone else who tracks on it, say that their own progress stays in version 1.
- If the previous page saved nothing yet, or only on the device (no database), say so in a line and move on.

**How to weave it in.** Version 2 is the same thing, better. It is not version 1 with a YouTube section bolted on.
- Put each addition inside the section, step or drill it improves. Add a new section only when nothing existing fits.
- Keep the voice, the layout and the look, including the settings button.
- Respect every rule in the brief. A 15 minute routine stays 15 minutes: swap or sharpen, do not pile on.
- When a video is plainly better than what version 1 says (more specific, better argued, more than one good source), change the text. When a video only disagrees, keep version 1 and note the disagreement in the change log.
- Where advice touches health, money, the law or safety: changing what the user does needs two independent videos or one speaker with stated credentials, and no existing warning is ever removed.
- A point from a single source is written as that person's view, by name.
- Each added or changed point carries one timestamp link (two at most) to the moment it comes from. In the page, store them on the item as data and show them in a `.watch` row labelled "Watch"; in the doc, put the link right after the sentence. The links open YouTube at that second in a new tab.
- Mark nothing as "new". The change log is the record.

**Check before showing anything.**
```bash
python3 "$S/yt.py" verify "<Name> v2.html" learn/youtube/notes.md
```
Fix every error it reports. Check the page's script for syntax errors too. Doc links cannot be checked this way, which is why they are only ever copied from the transcripts or from verified notes.

## 7. Show what changed

1. Write `learn/changes.md` (newest run on top):
```
# Version 2 · <date> · <N> videos
## <Thing> → <link>
### Added
- <where>: <what> · <Channel> <timestamp link>
### Sharpened
### Corrected
- <where>: was "<old>", now "<new>" · <why> · <sources>
### Left alone
- <what a video disputed and why version 1 stands>
## Read but not used
- <video> · <why>
## Still thin
- <thin spots no picked video covered>
```
2. Update `CLAUDE.md` and the brief's "What we are building" list: every version of each thing with its link and file, which one is current (the file to edit from now on), and what is still thin.
3. Tell the user, in a few lines per thing: what changed that matters to them, the links (version 2 first, then the original, named so they cannot be mixed up), and what is still thin. Lead with corrections, because those are the changes that alter what they do tomorrow.
4. Offer the next step in one line: another round aimed at what is still thin, or go and use it and come back with results.

## Rules

- Never invent or edit a timestamp. Every one is copied from a transcript in this project.
- A new version is always a new page and a new doc. Earlier versions are never edited, renamed, republished or opened while building.
- Saved progress survives: it is copied into the new version, and the data shape and storage names never change.
- Picks come from the picker page (or from ids and links the user pastes in chat). Save them with `yt.py picks <ids>` before fetching transcripts.
- Nothing in this plugin runs a local server. Pages are published artifacts.
- Do not fetch again what is already saved.
