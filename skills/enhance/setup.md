# First-time setup

Read this only when `yt.py check` says NOT READY. It lists what is missing; fix only that. Setup happens once per computer, then every project works.

Keep each turn short: one step, then wait for the user.

## uv is missing

uv is a small free tool that fetches the transcript libraries. The check prints a one-line installer. Give the user that line to run themselves (in the app's terminal panel or any terminal), then run the check again. If it still says uv is missing, they need to start a new session so the new tool is found.

## Python is missing or too old

macOS: running `python3` once offers to install Apple's command line tools; accept it. Windows: install Python from python.org and tick "Add to PATH". Then run the check again.

## The YouTube key

The search needs a YouTube Data API key from Google. It is free, needs no payment details, takes about five minutes, and allows roughly 100 searches a day.

If they already have one from another tool, they can paste it and skip to "Save it".

Otherwise ask how they want to do it, with a question card when you have one:

1. **In the browser pane here (recommended).** You open each page in the built-in browser and say what to click. They sign in to Google themselves and accept Google's terms themselves. With their go-ahead you may click the plain steps for them (New project, Create, Enable, Create credentials).
2. **In their own browser.** You give each link and the click to make, one at a time.
3. **Just the steps.** You give the whole list below at once and wait for the key.

The steps:

1. Open https://console.cloud.google.com and sign in with any Google account. A first-time visitor is asked to agree to the terms; that is theirs to accept.
2. Make a project: the project picker at the top → **New project** → any name (for example "Learn") → **Create**. Make sure it is the selected project.
3. Turn the API on: open https://console.cloud.google.com/apis/library/youtube.googleapis.com and click **Enable**.
4. Make the key: open https://console.cloud.google.com/apis/credentials → **Create credentials** → **API key**. If Google asks which API the key may use, choose **YouTube Data API v3**. Copy the key; it starts with `AIza`.
5. Paste the key into this chat.

## Save it

```bash
python3 "$S/yt.py" config key <the key>
```

This saves it in the user's home folder (`~/.config/learn-plugin/config.env`), readable only by them, so it works in every project from now on. Do not repeat the key back in chat.

## Check again

```bash
python3 "$S/yt.py" check
```

It makes one tiny request and, if Google refuses, says exactly why in plain words (the API is not enabled, the key was copied wrong, the key is restricted to other APIs, today's quota is used up). Fix that and run it again until it says **READY**. Then go back to the enhance steps.
