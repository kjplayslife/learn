#!/usr/bin/env python3
"""YouTube helper for the learn plugin. One file, standard library only.
(The transcripts command pulls two libraries through uv the first time it runs.)

Run it from inside the project's own folder (the one that holds learn/brief.md):

  python3 yt.py check                      is everything ready? (Python, uv, the YouTube key)
  python3 yt.py config key <KEY>           save the YouTube key once, for every project
  python3 yt.py config plan pro|max        remember the user's Claude plan
  python3 yt.py config supadata <KEY>      optional: a Supadata key, the backup when YouTube limits transcripts
  python3 yt.py search "term" "term" ...   search, then build the picker page
  python3 yt.py suggest ID ...             pre-select these videos on the picker page
  python3 yt.py page                       rebuild the picker page
  python3 yt.py picks [ID ...]             save the user's picks (when ids are given) and list them
  python3 yt.py transcripts [ID ...]       fetch transcripts for the picks (or the given ids)
  python3 yt.py verify FILE ...            check every YouTube timestamp link in these files

Everything it writes goes in learn/youtube/ inside the project folder.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
HOME_CONFIG = pathlib.Path(os.environ.get("XDG_CONFIG_HOME") or (pathlib.Path.home() / ".config"))
CONFIG = HOME_CONFIG / "learn-plugin" / "config.env"
# Keys saved by KJ's earlier plugins are reused, so nobody has to make a second one.
OLD_KEY_FILES = [HOME_CONFIG / "enhance-with-youtube" / ".env"]
API = "https://www.googleapis.com/youtube/v3"
ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def find_root():
    """The project folder: the nearest folder at or above here that has learn/brief.md, else here."""
    cwd = pathlib.Path.cwd().resolve()
    for d in [cwd, *cwd.parents]:
        if d == pathlib.Path.home():
            break
        if (d / "learn" / "brief.md").exists():
            return d
    return cwd


ROOT = find_root()


def projects_below():
    """Project folders inside this one, when this folder is the main Learn Projects folder and not a project itself."""
    if (ROOT / "learn" / "brief.md").exists():
        return []
    try:
        return sorted(d for d in ROOT.iterdir() if d.is_dir() and (d / "learn" / "brief.md").exists())
    except OSError:
        return []
DATA = ROOT / "learn" / "youtube"


# ---------- small helpers ----------

def read_env(path):
    out = {}
    try:
        for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return out


def setting(name):
    """Look a setting up: environment, the project's .env, the saved config, then older plugins' key files."""
    if os.environ.get(name):
        return os.environ[name].strip(), "the environment"
    places = [ROOT / ".env", CONFIG] + (OLD_KEY_FILES if name == "YOUTUBE_API_KEY" else [])
    for p in places:
        v = read_env(p).get(name)
        if v:
            return v, str(p)
    return "", ""


def save_setting(name, value):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    env = read_env(CONFIG)
    env[name] = value
    CONFIG.write_text("".join(f"{k}={v}\n" for k, v in env.items()), encoding="utf-8")
    try:
        os.chmod(CONFIG.parent, 0o700)
        os.chmod(CONFIG, 0o600)
    except OSError:
        pass


def read_json(path, default=None):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def write_json(path, data):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def clock(sec):
    sec = int(float(sec or 0))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def count(n):
    n = int(n or 0)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


def watch_url(vid, t=None):
    return f"https://www.youtube.com/watch?v={vid}" + (f"&t={int(t)}s" if t is not None else "")


def project_title():
    try:
        for line in (ROOT / "learn" / "brief.md").read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    except OSError:
        pass
    return ROOT.name


def rounds():
    out = [read_json(p) for p in sorted((DATA / "searches").glob("round-*.json"))]
    return sorted([r for r in out if r], key=lambda r: r.get("round", 0))


def all_videos():
    """Every video found so far, keyed by id, with the terms and rounds that found it."""
    out = {}
    for r in rounds():
        for vid, rec in r.get("videos", {}).items():
            if vid not in out:
                out[vid] = dict(rec, round=r["round"], terms=dict(rec.get("terms", {})))
            else:
                out[vid]["terms"].update(rec.get("terms", {}))
    for rec in out.values():
        rec["score"] = round(sum(1.0 / max(1, int(rank)) for rank in rec["terms"].values()), 3)
    return out


def picked_ids():
    d = read_json(DATA / "selected.json", {}) or {}
    return [v for v in d.get("ids", []) if isinstance(v, str) and ID_RE.match(v)]


# ---------- YouTube Data API ----------

class ApiError(Exception):
    def __init__(self, code, reason, message):
        super().__init__(f"{code} {reason}: {message}")
        self.code, self.reason, self.message = code, reason, message


# Google gives every key 10,000 units a day and does not let a key ask how many are left,
# so the plugin keeps its own count of what it has spent. A search costs 100; everything else costs 1.
DAILY_QUOTA = 10000
QUOTA_FILE = CONFIG.parent / "quota.json"


def quota_day():
    """Today's date where Google counts it: the quota resets at midnight Pacific time."""
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()
    except Exception:
        return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=8)).date().isoformat()


def quota_used():
    d = read_json(QUOTA_FILE, {}) or {}
    return int(d.get("used", 0)) if d.get("day") == quota_day() else 0


def quota_spend(units=0, all_gone=False):
    used = DAILY_QUOTA if all_gone else min(DAILY_QUOTA, quota_used() + units)
    try:
        write_json(QUOTA_FILE, {"day": quota_day(), "used": used})
    except OSError:
        pass


def quota_left():
    """(units left, searches left) for today, as far as this plugin knows."""
    left = max(0, DAILY_QUOTA - quota_used())
    return left, left // 100


def api_get(endpoint, key, **params):
    params["key"] = key
    url = f"{API}/{endpoint}?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            data = json.load(r)
        quota_spend(100 if endpoint == "search" else 1)
        return data
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            err = json.loads(body)["error"]
            reason = (err.get("errors") or [{}])[0].get("reason", "") or err.get("status", "")
            if "quota" in reason.lower():
                quota_spend(all_gone=True)
            raise ApiError(e.code, reason, err.get("message", "")) from None
        except (ValueError, KeyError):
            raise ApiError(e.code, "", body[:200]) from None
    except urllib.error.URLError as e:
        raise ApiError(0, "network", str(e.reason)) from None


def explain(e):
    text = f"{e.reason} {e.message}".lower()
    if "not valid" in text or "keyinvalid" in text or "badrequest" in text:
        return "Google says this key is not valid. Copy it again from the Credentials page; it starts with AIza."
    if "accessnotconfigured" in text or "has not been used" in text or "disabled" in text:
        return "The key works, but YouTube Data API v3 is not turned on for its Google Cloud project. Open https://console.cloud.google.com/apis/library/youtube.googleapis.com and click Enable."
    if "blocked" in text:
        return "The key is restricted to other APIs. On the Credentials page, edit the key and allow YouTube Data API v3."
    if "quota" in text:
        return "Today's free quota is used up (about 100 searches a day). It resets at midnight Pacific time."
    if e.reason == "network":
        return f"Could not reach Google: {e.message}"
    return f"YouTube refused the request ({e})."


def need_key():
    key, _ = setting("YOUTUBE_API_KEY")
    if not key:
        sys.exit("No YouTube key saved yet. Follow setup.md (next to the enhance skill) to get a free one.")
    return key


# ---------- check and config ----------

def cmd_check(args):
    problems = []
    ok = sys.version_info >= (3, 9)
    print(f"{'ok ' if ok else 'NO '} Python {sys.version.split()[0]}" + ("" if ok else "  (needs 3.9 or newer)"))
    if not ok:
        problems.append("python")

    if shutil.which("uv"):
        print("ok  uv (fetches the transcript libraries)")
    else:
        problems.append("uv")
        fix = ('powershell -c "irm https://astral.sh/uv/install.ps1 | iex"' if os.name == "nt"
               else "curl -LsSf https://astral.sh/uv/install.sh | sh")
        print(f"NO  uv is not installed. The user runs this once, then opens a new session:\n      {fix}")

    key, where = setting("YOUTUBE_API_KEY")
    if not key:
        problems.append("key")
        print("NO  YouTube key: none saved")
    else:
        try:
            api_get("videos", key, part="id", id="jNQXAC9IVRw")
            print(f"ok  YouTube key works (from {where})")
            print(f"--  YouTube quota: about {quota_left()[1]} of 100 searches left today (this plugin's own count; resets at midnight Pacific)")
        except ApiError as e:
            problems.append("key")
            print(f"NO  YouTube key (from {where}): {explain(e)}")

    backup, _ = setting("SUPADATA_API_KEY")
    print("--  Transcript backup (Supadata, optional): " + ("key saved" if backup else "not set up; only needed if YouTube limits transcripts"))
    plan, _ = setting("LEARN_PLAN")
    print(f"--  Claude plan: {plan or 'not asked yet'}")
    print("\nREADY" if not problems else "\nNOT READY: " + ", ".join(problems))
    return 0 if not problems else 1


def cmd_config(args):
    if args.name == "key":
        value = args.value.strip()
        if not re.match(r"^[A-Za-z0-9_-]{30,60}$", value):
            sys.exit("That does not look like a YouTube key (about 39 letters and digits, starting with AIza).")
        save_setting("YOUTUBE_API_KEY", value)
        print(f"Key saved in {CONFIG}. It now works in every project folder.")
    elif args.name == "supadata":
        value = args.value.strip()
        if not re.match(r"^[A-Za-z0-9_.\-]{16,200}$", value):
            sys.exit("That does not look like a Supadata key. Copy it again from https://dash.supadata.ai")
        save_setting("SUPADATA_API_KEY", value)
        print(f"Supadata key saved in {CONFIG}. Transcripts fall back to it whenever YouTube limits this computer.")
    else:
        value = args.value.strip().lower()
        if value not in ("pro", "max"):
            sys.exit("Plan is pro or max.")
        save_setting("LEARN_PLAN", value)
        print(f"Plan saved: {value}")
    return 0


# ---------- search ----------

SKIP_WORDS = set("the and for with how you your what why when can does from into out not get use using best way ways "
                 "tips guide tutorial keep make new all fix this that are its too vs about".split())


def stems(text):
    out = set()
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if len(w) < 3 or w in SKIP_WORDS:
            continue
        for suf in ("ing", "ed", "es", "s"):
            if w.endswith(suf) and len(w) - len(suf) >= 3:
                w = w[: -len(suf)]
                break
        out.add(w)
    return out


def parse_duration(s):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m:
        return 0
    d, h, mi, se = (int(x) if x else 0 for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def cmd_search(args):
    key = need_key()
    prior = rounds()
    seen = all_videos()
    rnum = max([r.get("round", 0) for r in prior], default=0) + 1

    try:
        per_term = []
        for term in args.terms:
            # Ask for extra: a search costs the same whatever its size, and Shorts get dropped below.
            params = dict(part="snippet", q=term, type="video", maxResults=min(args.max * 2 + 6, 50), order=args.order,
                          relevanceLanguage=args.lang, safeSearch="none", fields="items(id/videoId)")
            if args.after:
                params["publishedAfter"] = f"{args.after}T00:00:00Z"
            data = api_get("search", key, **params)
            per_term.append((term, [it["id"]["videoId"] for it in data.get("items", []) if it.get("id", {}).get("videoId")]))

        ids = list(dict.fromkeys(v for _, found in per_term for v in found))
        details = {}
        for i in range(0, len(ids), 50):
            data = api_get("videos", key, part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
            for it in data.get("items", []):
                sn, st = it.get("snippet", {}), it.get("statistics", {})
                details[it["id"]] = {
                    "id": it["id"], "title": sn.get("title", ""), "channel": sn.get("channelTitle", ""),
                    "channel_id": sn.get("channelId", ""),
                    "published": sn.get("publishedAt", ""), "views": int(st.get("viewCount", 0) or 0),
                    "duration_s": parse_duration(it.get("contentDetails", {}).get("duration", "")),
                    "description": (sn.get("description", "") or "")[:300],
                    "live": sn.get("liveBroadcastContent", "none") != "none",
                }
    except ApiError as e:
        sys.exit(explain(e))

    videos, dropped, counted = {}, {"short": 0, "small": 0, "live": 0, "off-topic": 0}, set()
    for term, found in per_term:
        want, kept = stems(term), 0
        for rank, vid in enumerate(found, 1):
            d = details.get(vid)
            if not d or kept >= args.max:
                continue
            why = ("live" if d["live"] else
                   "short" if d["duration_s"] < args.min_minutes * 60 else
                   "small" if d["views"] < args.min_views else
                   "off-topic" if want and not (want & stems(d["title"] + " " + d["description"])) else "")
            if why:
                if vid not in counted:
                    counted.add(vid)
                    dropped[why] += 1
                continue
            rec = videos.setdefault(vid, {k: v for k, v in d.items() if k != "live"} | {"terms": {}})
            rec["terms"].setdefault(term, rank)
            kept += 1

    write_json(DATA / "searches" / f"round-{rnum}.json", {
        "round": rnum, "created": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "terms": [t for t, _ in per_term], "videos": videos})

    new = [v for v in videos if v not in seen]
    print(f"Round {rnum}: {len(videos)} videos kept ({len(new)} new) from {len(per_term)} searches. Dropped: "
          + ", ".join(f"{n} {k}" for k, n in dropped.items()) + ".")
    for term, found in per_term:
        print(f"  {sum(1 for v in found if v in videos):>2}  {term}")
    fresh = sorted((videos[v] for v in new), key=lambda r: min(r["terms"].values()))
    if fresh:
        print("\nNew this round (id | length | views | channel | title):")
        for r in fresh:
            print(f"  {r['id']} | {clock(r['duration_s'])} | {count(r['views'])} | {r['channel'][:24]} | {r['title'][:90]}")
        print("\nNext: choose the ones worth starting with and run `yt.py suggest <id> <id> ...` so the picker opens with them selected.")
    return cmd_page(args)


# ---------- the picker page ----------

PICKER = "learn/youtube/picker"


def fetch_image(url, name):
    """Save one image under thumbs/ (once) and return its bytes, or None."""
    path = DATA / "thumbs" / name
    if path.exists():
        return path.read_bytes()
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            data = r.read()
    except Exception:
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return data


def fill_channels():
    """Give every saved video its channel id and channel picture address. Costs almost no quota; skipped quietly without a key."""
    key, _ = setting("YOUTUBE_API_KEY")
    files = [(p, read_json(p)) for p in sorted((DATA / "searches").glob("round-*.json"))]
    recs = [rec for _, r in files if r for rec in r.get("videos", {}).values()]
    if not key or all("channel_avatar" in rec for rec in recs):
        return
    try:
        need = list(dict.fromkeys(rec["id"] for rec in recs if not rec.get("channel_id")))
        owner = {}
        for i in range(0, len(need), 50):
            data = api_get("videos", key, part="snippet", id=",".join(need[i:i + 50]), fields="items(id,snippet/channelId)")
            owner.update({it["id"]: it.get("snippet", {}).get("channelId", "") for it in data.get("items", [])})
        for rec in recs:
            rec.setdefault("channel_id", owner.get(rec["id"], ""))
        chans = list(dict.fromkeys(rec["channel_id"] for rec in recs if rec["channel_id"] and "channel_avatar" not in rec))
        pics = {}
        for i in range(0, len(chans), 50):
            data = api_get("channels", key, part="snippet", id=",".join(chans[i:i + 50]), fields="items(id,snippet/thumbnails/default/url)")
            pics.update({it["id"]: it.get("snippet", {}).get("thumbnails", {}).get("default", {}).get("url", "")
                         for it in data.get("items", [])})
        for rec in recs:
            rec.setdefault("channel_avatar", pics.get(rec["channel_id"], ""))
    except ApiError:
        return
    for p, r in files:
        if r:
            write_json(p, r)


STOP = set("""
a an the and or but nor so yet to of in on at by with for from as into onto over under about after before between during without within vs via per each while because through
i me my we our you your he she it its they them their this that these those is are was were be been being do does did done have has had
how what why when where which who whom can could should would will shall may might must not no yes if then than too very also
video videos youtube channel official full new best top ultimate complete easy quick simple fast free tutorial guide tip tips trick tricks
minute minutes min mins hour hours day days week weeks year years ep episode part live stream review reaction
one two three four five six seven eight nine ten every all any some more most less just like only even still
get got make made need needs want wants use using used way ways thing things stuff really actually much many own self yourself
up down out off here there now
""".split())
PARTICLES = {"up", "down", "out", "off"}


def singular(w):
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith(("shes", "ches", "sses", "xes", "zes")):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def title_keywords(videos, limit=14):
    """The most common title words and two-word phrases across the results, for the filter chips."""
    from collections import Counter
    n = len(videos)
    if n < 4:
        return []
    df = Counter()
    for v in videos:
        words = [singular(w) for w in re.findall(r"[a-z0-9]+", re.sub(r"[-'\u2019]", " ", v.get("title", "").lower()))]
        found = set()
        for i, w in enumerate(words):
            good = len(w) >= 3 and w not in STOP and not w.isdigit()
            if good:
                found.add(w)
            if good and i + 1 < len(words):
                w2 = words[i + 1]
                if len(w2) >= 2 and (w2 not in STOP or w2 in PARTICLES) and not w2.isdigit():
                    found.add(f"{w} {w2}")
        df.update(found)
    floor, ceil = max(3, round(n * 0.04)), n * 0.7
    cands = sorted(((t, c * (1.2 if " " in t else 1.0)) for t, c in df.items() if floor <= c <= ceil), key=lambda x: (-x[1], x[0]))
    stem = lambda w: w[:4] if len(w) >= 6 else w
    picked = []
    for t, _ in cands:
        tw = {stem(w) for w in t.split()}
        if any(tw & {stem(w) for w in pt.split()} for pt in picked):
            continue  # "singing" beside "singer", "warm up" beside "warm"
        if " " not in t and any(" " in b and t in b.split() and c >= 0.8 * df[t] for b, c in df.items()):
            continue  # a word that almost only appears inside a phrase; the phrase carries it
        picked.append(t)
        if len(picked) >= limit:
            break
    return picked


def build_picker(suggest=None):
    """Write picker/picker.html and picker/thumbs.json, ready to publish as one artifact."""
    import base64
    from concurrent.futures import ThreadPoolExecutor
    plan, _ = setting("LEARN_PLAN")
    if suggest is None:
        suggest = {"pro": 8, "max": 25}.get(plan, 12)
    fill_channels()
    vids = sorted(all_videos().values(), key=lambda r: (-r["score"], -r["views"]))
    data = {
        "title": project_title(), "suggest": suggest, "selected": picked_ids(), "keywords": title_keywords(vids),
        "quota": {"day": quota_day(), "searches": quota_left()[1]}, "suggested": suggested_ids(),
        "rounds": [{"round": r["round"], "terms": r.get("terms", [])} for r in rounds()],
        "videos": [{"id": v["id"], "title": v["title"], "channel": v["channel"], "ch": v.get("channel_id", ""),
                    "desc": v.get("description", ""), "views": v["views"],
                    "published": v["published"], "dur": v["duration_s"], "round": v["round"],
                    "score": v["score"], "terms": sorted(v["terms"], key=v["terms"].get)} for v in vids],
    }
    out = DATA / "picker"
    out.mkdir(parents=True, exist_ok=True)
    page = (HERE / "picker.html").read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    (out / "picker.html").write_text(page.replace("__DATA__", blob), encoding="utf-8")
    # A published page cannot load images from other sites, so thumbnails and channel pictures travel with it.
    jobs = [(v["id"], f"https://i.ytimg.com/vi/{v['id']}/mqdefault.jpg", f"{v['id']}.jpg") for v in vids]
    jobs += list({v["channel_id"]: ("ch:" + v["channel_id"], v["channel_avatar"], f"ch-{v['channel_id']}.jpg")
                  for v in vids if v.get("channel_id") and str(v.get("channel_avatar", "")).startswith("https://")}.values())
    with ThreadPoolExecutor(8) as pool:
        got = list(pool.map(lambda j: fetch_image(j[1], j[2]), jobs))
    thumbs = {j[0]: "data:image/jpeg;base64," + base64.b64encode(b).decode() for j, b in zip(jobs, got) if b}
    (out / "thumbs.json").write_text(json.dumps(thumbs), encoding="utf-8")
    return len(vids)


def suggested_ids():
    d = read_json(DATA / "suggested.json", {}) or {}
    return [v for v in d.get("ids", []) if isinstance(v, str) and ID_RE.match(v)]


def cmd_suggest(args):
    """Remember the videos Claude thinks are worth starting with; the picker opens with them already selected."""
    known = all_videos()
    bad = [v for v in args.ids if v not in known]
    if bad:
        print("Not in the search results, skipped: " + ", ".join(bad))
    ids = list(dict.fromkeys(suggested_ids() + [v for v in args.ids if v in known]))
    write_json(DATA / "suggested.json", {"ids": ids})
    print(f"{len(ids)} videos will be selected when the picker opens (the user can unselect any).")
    return cmd_page(args)


def cmd_page(args):
    n = build_picker(getattr(args, "suggest", None))
    if not n:
        sys.exit("No videos to show yet. Run a search first.")
    print(f"\nPicker page built: {n} videos.")
    print(f"YouTube quota: about {quota_left()[1]} of 100 searches left today (shown on the picker too).")
    print("Publish it with the Artifact tool:")
    print(f'  file_path: "{ROOT / PICKER / "picker.html"}"')
    print(f'  root: "{ROOT / PICKER}"   files: ["thumbs.json"]')
    print('  capabilities: {"db": {}}   title: "Video Picker"   icon: "video"')
    print("First time: a new artifact. After another search: publish again to the same link.")
    print('The user\'s picks are then in the artifact\'s database: collection "picks", document "current", field "ids".')
    return 0


def cmd_picks(args):
    """With ids: save them as the user's picks (read from the picker page). Then list the picks."""
    given = [v for v in getattr(args, "ids", []) if ID_RE.match(v)]
    if given:
        write_json(DATA / "selected.json", {"updated": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                                            "ids": list(dict.fromkeys(given))})
    ids, vids = picked_ids(), all_videos()
    if not ids:
        print("Nothing picked yet.")
        return 0
    total = 0
    for vid in ids:
        v = vids.get(vid, {})
        total += v.get("duration_s", 0)
        have = "transcript saved" if (DATA / "transcripts" / f"{vid}.md").exists() else "no transcript yet"
        print(f"{vid} | {clock(v.get('duration_s', 0)):>7} | {count(v.get('views', 0)):>5} views | "
              f"{v.get('channel', '?')[:24]} | {v.get('title', '?')[:70]} | {have}")
    print(f"\n{len(ids)} picked, {clock(total)} of video in all (roughly {total // 60 * 200:,} words to read).")
    return 0


# ---------- transcripts ----------

LIBS = ["youtube-transcript-api", "yt-dlp"]


def captions_api(vid, langs):
    from youtube_transcript_api import YouTubeTranscriptApi
    listing = YouTubeTranscriptApi().list(vid)
    try:
        tr = listing.find_manually_created_transcript(langs)
    except Exception:
        try:
            tr = listing.find_generated_transcript(langs)
        except Exception:
            tr = next((t.translate(langs[0]) for t in listing if getattr(t, "is_translatable", False)), None)
    if tr is None:
        raise RuntimeError("no captions")
    got = tr.fetch()
    return ([(float(s.start), float(s.duration), s.text) for s in got.snippets],
            "auto captions" if got.is_generated else "captions")


def captions_ytdlp(vid, langs):
    with tempfile.TemporaryDirectory() as td:
        run = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-update", "--skip-download", "--write-subs",
                        "--write-auto-subs", "--sub-langs", f"{langs[0]}.*,{langs[0]}", "--sub-format", "json3",
                        "-o", f"{td}/%(id)s.%(ext)s", watch_url(vid)], capture_output=True, text=True, timeout=240)
        files = sorted(pathlib.Path(td).glob("*.json3"))
        if not files:
            raise RuntimeError("429 Too Many Requests" if "429" in (run.stderr or "") else "no captions")
        events = json.loads(files[0].read_text(encoding="utf-8")).get("events", [])
    segs = []
    for ev in events:
        if ev.get("aAppend") or "tStartMs" not in ev:
            continue
        text = "".join(s.get("utf8", "") for s in (ev.get("segs") or [])).replace("\n", " ").strip()
        if text:
            segs.append((ev["tStartMs"] / 1000, ev.get("dDurationMs", 0) / 1000, text))
    if not segs:
        raise RuntimeError("empty captions")
    return segs, "auto captions"


SUPADATA = "https://api.supadata.ai/v1/transcript"


class BackupError(Exception):
    """Supadata could not help. stop=True means asking again for other videos is pointless."""
    def __init__(self, message, stop=False):
        super().__init__(message)
        self.stop = stop


def supadata_get(url, key):
    req = urllib.request.Request(url, headers={"x-api-key": key, "User-Agent": "learn-plugin", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode("utf-8") or "{}")
        except ValueError:
            body = {}
        return e.code, body
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise BackupError(f"could not reach Supadata ({e})", stop=True)


def captions_supadata(vid, langs, key):
    """The backup: Supadata fetches the captions from its own servers. One credit per video on its free plan."""
    q = urllib.parse.urlencode({"url": watch_url(vid), "lang": langs[0], "text": "false", "mode": "native"})
    status, body = supadata_get(f"{SUPADATA}?{q}", key)
    if status == 429 and "quota" not in json.dumps(body).lower():
        time.sleep(3)
        status, body = supadata_get(f"{SUPADATA}?{q}", key)
    if status == 202 and body.get("jobId"):
        job_url = f"{SUPADATA}/{body['jobId']}"
        for _ in range(60):
            time.sleep(2)
            status, body = supadata_get(job_url, key)
            state = body.get("status")
            if state == "completed":
                status = 200
                break
            if state == "failed":
                raise BackupError(f"Supadata could not read it ({body.get('error') or 'failed'})")
            if status not in (200, 202):
                break
        else:
            raise BackupError("Supadata took too long")
    if status == 401:
        raise BackupError("Supadata refused the key. Copy it again from https://dash.supadata.ai and save it with `yt.py config supadata <key>`.", stop=True)
    if status in (402, 429):
        raise BackupError("the Supadata key is out of credits for this month (the free plan gives 100), or it is being asked too fast.", stop=True)
    if status == 206:
        raise BackupError("no captions")
    if status != 200:
        raise BackupError(f"Supadata answered {status} {body.get('message') or body.get('error') or ''}".strip())
    content = body.get("content")
    if not isinstance(content, list) or not content:
        raise BackupError("no captions")
    segs = [(float(c.get("offset") or 0) / 1000, float(c.get("duration") or 0) / 1000, c.get("text") or "") for c in content]
    return segs, "captions via Supadata"


def paragraphs(segs, span=30.0, max_words=80):
    """Group caption lines into short paragraphs: [(start second, text)]."""
    out, start, words = [], None, []
    for s, _, text in segs:
        text = " ".join(str(text).split())
        if not text:
            continue
        if start is not None and (s - start > span or len(words) >= max_words):
            out.append((int(start), " ".join(words)))
            start, words = None, []
        if start is None:
            start = s
        words += text.split()
    if words:
        out.append((int(start), " ".join(words)))
    return out


def with_libs():
    """Make sure the transcript libraries are loaded. Returns an exit code if the command was re-run through uv, else None."""
    try:
        import youtube_transcript_api  # noqa: F401
        return None
    except ImportError:
        if os.environ.get("LEARN_VIA_UV") or not shutil.which("uv"):
            sys.exit("The transcript step needs uv. Run `yt.py check` for the one-line installer.")
        cmd = ["uv", "run", "--quiet", "--no-project"] + [x for lib in LIBS for x in ("--with", lib)]
        cmd += ["python", str(pathlib.Path(__file__).resolve())] + sys.argv[1:]
        return subprocess.call(cmd, env=dict(os.environ, LEARN_VIA_UV="1"))


def save_transcripts(ids, out_dir, vids, lang, force):
    """Fetch each video's captions into out_dir/<id>.md. vids maps id to what is known about it (title, channel)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    langs = [lang, f"{lang}-US", f"{lang}-GB"]
    ok = cached = total_words = 0
    failed, busy = [], False
    backup_key, _ = setting("SUPADATA_API_KEY")
    backup_used, backup_stop = 0, ""
    BLOCK = ("IpBlocked", "RequestBlocked", "429")
    for vid in ids:
        path = out_dir / f"{vid}.md"
        meta = vids.get(vid, {})
        if path.exists() and not force:
            cached += 1
            total_words += len(path.read_text(encoding="utf-8").split())
            continue
        segs, kind, errors = None, "", []
        # Once YouTube has turned this computer away, stop knocking: the rest go straight to the backup.
        for fetch in (() if busy and backup_key and not backup_stop else (captions_api, captions_ytdlp)):
            try:
                segs, kind = fetch(vid, langs)
                break
            except Exception as e:
                errors.append(f"{type(e).__name__}: {str(e).splitlines()[0][:100] if str(e) else ''}")
        blocked = busy if not errors else any(b in e for e in errors for b in BLOCK)
        busy = busy or blocked
        if not segs and blocked and backup_key and not backup_stop:
            try:
                segs, kind = captions_supadata(vid, langs, backup_key)
                backup_used += 1
                time.sleep(1.1)
            except BackupError as e:
                errors.append(f"Supadata: {e}")
                if e.stop:
                    backup_stop = str(e)
        if not segs:
            failed.append(vid)
            print(f"FAILED  {vid} | {meta.get('title', '')[:60]} | {' / '.join(errors)}")
            continue
        paras = paragraphs(segs)
        lines = [f"# {meta.get('title') or vid}",
                 f"{meta.get('channel', '')} · {clock(meta.get('duration_s') or segs[-1][0])} · {kind}",
                 f"Video: {watch_url(vid)}", "",
                 "Each paragraph starts with a ready-made timestamp link. Copy it; never write one by hand.", ""]
        for start, text in paras:
            lines += [f"[{clock(start)}]({watch_url(vid, start)}) {text}", ""]
        path.write_text("\n".join(lines), encoding="utf-8")
        words = sum(len(t.split()) for _, t in paras)
        total_words += words
        ok += 1
        print(f"ok      {vid} | {words:>6,} words | {meta.get('channel', '')[:22]} | {meta.get('title', '')[:60]}")
        time.sleep(0.4)
    print(f"\n{ok} fetched, {cached} already saved, {len(failed)} failed. About {total_words:,} words in all.")
    try:
        print(f"Read them in {out_dir.relative_to(ROOT)}/")
    except ValueError:
        print(f"Read them in {out_dir}/")
    if backup_used:
        print(f"YouTube is limiting this computer, so {backup_used} came through Supadata ({backup_used} of its credits).")
    if failed and busy and backup_stop:
        print("YouTube is limiting this computer and the Supadata backup stopped: " + backup_stop
              + " Still missing: " + ", ".join(failed) + ". Fix that, or wait an hour or so, and run the same command again; nothing saved is lost.")
    elif failed and busy and not backup_key:
        print("YouTube is turning this computer away for asking too often (a temporary limit, not a missing transcript): "
              + ", ".join(failed) + ". Two ways on: wait an hour or so and run the same command again, or set up the "
              "free Supadata backup (setup.md, 'Transcript backup') and run it again now. Nothing saved is lost.")
    elif failed:
        print("No captions for: " + ", ".join(failed) + ". Carry on without them.")


def cmd_transcripts(args):
    ids = args.ids or picked_ids()
    if not ids:
        sys.exit("Nothing to fetch: no picks saved yet. Read them from the picker page and run `yt.py picks <ids>` first.")
    rc = with_libs()
    if rc is not None:
        return rc
    save_transcripts(ids, DATA / "transcripts", all_videos(), args.lang, args.force)
    return 0


# ---------- verify ----------

LINK_RE = re.compile(r"https?://(?:www\.|m\.)?(?:youtube\.com/watch\?(?:[^\s\"'<>)\]]*?&(?:amp;)?)?v=|youtu\.be/)"
                     r"([A-Za-z0-9_-]{11})([^\s\"'<>)\]]*)")


def cmd_verify(args):
    markers, bad, checked = {}, 0, 0
    for name in args.files:
        try:
            text = pathlib.Path(name).read_text(encoding="utf-8")
        except OSError as e:
            sys.exit(f"Cannot read {name}: {e}")
        for m in LINK_RE.finditer(text):
            vid, rest = m.group(1), m.group(2)
            tm = re.search(r"[?&](?:amp;)?t=(\d+)", rest)
            if not tm:
                continue
            checked += 1
            if vid not in markers:
                tp = DATA / "transcripts" / f"{vid}.md"
                markers[vid] = ({int(x) for x in re.findall(r"&t=(\d+)s\)", tp.read_text(encoding="utf-8"))}
                                if tp.exists() else None)
            t = int(tm.group(1))
            if markers[vid] is None:
                bad += 1
                print(f"ERROR {name}: {vid} has no transcript in this project")
            elif t not in markers[vid]:
                bad += 1
                near = min(markers[vid], key=lambda x: abs(x - t))
                print(f"ERROR {name}: {vid} at {clock(t)} is not a paragraph start. Nearest: {clock(near)} -> {watch_url(vid, near)}")
    print(f"{checked} timestamp links checked, {bad} wrong." if bad else f"All {checked} timestamp links are real.")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    p = sub.add_parser("config")
    p.add_argument("name", choices=["key", "plan", "supadata"])
    p.add_argument("value")
    p.set_defaults(fn=cmd_config)
    p = sub.add_parser("search")
    p.add_argument("terms", nargs="+")
    p.add_argument("--max", type=int, default=12, help="results per term (default 12)")
    p.add_argument("--min-minutes", type=float, default=3)
    p.add_argument("--min-views", type=int, default=1000)
    p.add_argument("--order", default="relevance", choices=["relevance", "viewCount", "date"])
    p.add_argument("--after", help="only videos published after YYYY-MM-DD")
    p.add_argument("--lang", default="en")
    p.add_argument("--suggest", type=int, help="how many videos the page suggests picking")
    p.set_defaults(fn=cmd_search)
    p = sub.add_parser("page")
    p.add_argument("--suggest", type=int)
    p.set_defaults(fn=cmd_page)
    p = sub.add_parser("suggest")
    p.add_argument("ids", nargs="+")
    p.set_defaults(fn=cmd_suggest)
    p = sub.add_parser("picks")
    p.add_argument("ids", nargs="*")
    p.set_defaults(fn=cmd_picks)
    p = sub.add_parser("transcripts")
    p.add_argument("ids", nargs="*")
    p.add_argument("--force", action="store_true")
    p.add_argument("--lang", default="en")
    p.set_defaults(fn=cmd_transcripts)
    p = sub.add_parser("verify")
    p.add_argument("files", nargs="+")
    p.set_defaults(fn=cmd_verify)
    args = ap.parse_args()
    if args.cmd not in ("check", "config"):
        below = projects_below()
        if below:
            sys.exit("This is the main folder, not a project. Run the command from inside the project it is for, for example:\n"
                     + "\n".join(f'  cd "{d}" && python3 yt.py {args.cmd} ...' for d in below[:12]))
    sys.exit(args.fn(args) or 0)


if __name__ == "__main__":
    main()
