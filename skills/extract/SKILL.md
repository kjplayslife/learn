---
name: extract
description: Turn one or more YouTube videos into a short written summary without watching them. The user pastes video links; this fetches the transcripts, writes a Claude Doc that explains each video with links to the exact moments, and then answers any questions about what was said. Works by itself in any chat or folder; it needs no YouTube key and no learning project. Triggers on "/extract", "/learn:extract", "extract this video", "summarize this youtube video", "what does this video say", "get the transcript", or a message that is just YouTube links.
argument-hint: "<YouTube link> [more links] [a question]"
---

# Learn: extract

The user saw a video they would rather read than watch. Give them what it says, fast, in a doc they can keep, and then answer whatever they ask about it.

This skill stands alone. It does not need a learning project, a brief or a YouTube key, and it should work in a brand-new chat in an empty folder. Do not run the `start` or `enhance` skills from here and do not ask the user about goals.

What they sent: $ARGUMENTS

## 1. Get the links

Take every YouTube link from the message. Anything else they wrote is either a question about the videos or what they care about; keep it for step 3. If there is no link, ask for one in a single line and stop.

## 2. Fetch the transcripts

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/enhance/scripts/yt.py" extract "<link>" "<link>" ...
```

(On Windows the command is `python`.) The first run takes a minute while it fetches its libraries. Each transcript is saved as `youtube-transcripts/<id>.md` in the current folder, with the title and channel on top.

- **It says the transcript step needs uv** → read [setup.md](../enhance/setup.md), do only its uv part, and run the command again. Skip everything there about the YouTube key; this skill does not use one.
- **A video failed with no captions** → say which one in a line and carry on with the rest. If every video failed, say so and stop.
- **It says YouTube is turning this computer away** → that is a temporary limit, not a missing transcript. Tell the user to try again in an hour or so, and stop.

## 3. Read and write the doc

Read every transcript in full. Never summarize from the title or from memory of the video. With more than about six long videos, give each to a subagent with these instructions and merge what comes back.

Then make **one Claude Doc** (load the docs skill and follow it; if this session has no docs tools, write a Markdown file in the current folder). Title it after the video, or after what the videos have in common when there are several.

For each video:

- **The short version.** Two or three sentences: what the video is, and the main thing it says. Someone who reads only this should know whether the rest matters to them.
- **The key points.** Five to ten, in the order that makes them easiest to understand, not necessarily the order spoken. Each is a plain sentence that carries the actual content (the number, the step, the reason), followed by the timestamp link to where it is said.
- **How to do it.** Only when the video teaches something you do: the steps, in order, with any amounts, times or settings they give.
- **Worth watching.** Up to three moments that lose something in text (a demonstration, a sound, something shown on screen), each with its link and a few words on why. Leave it out if nothing qualifies.

With more than one video, open the doc with **Across these videos**: where they agree, where they disagree and who says what, and which one to watch if they watch only one.

If the user asked a question with the links, answer it first, at the very top, under **Your question**.

Rules for the doc:

- Say what the video says, not what you know. If you add something from your own knowledge, mark it in a few words ("not in the video").
- Report claims as the speaker's ("she says", "his rule is"). Do not present one person's opinion as fact, and where the video touches health, money, the law or safety, say plainly that it is one source.
- Every timestamp link is copied from the start of a transcript paragraph. Never write or adjust one by hand.
- Short, plain sentences. Leave out the intro, the sponsor read and the sign-off.
- Length follows the video: a ten minute video is about one screen; an hour-long one may be three.

## 4. Hand over and take questions

Give the link to the doc and two or three lines on what the video comes down to. Then ask one thing: any questions about it?

Answer each question from the transcript, with the timestamp link to where it is said. If the video does not cover it, say so first, then give your own answer and mark it as yours. When an answer is one they will want to keep, add it to the doc under **Your questions**.

If they paste more links later in the same chat, fetch those too and add them to the same doc.
