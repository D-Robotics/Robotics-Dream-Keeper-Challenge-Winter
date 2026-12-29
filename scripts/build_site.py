#!/usr/bin/env python3
"""Build the GitHub Pages site from projects/*.md. Standard library only.

    python3 scripts/build_site.py            # writes _site/

Stage, creator and links are read from each showcase file. site/projects.json
adds the short title, tagline, cover image and headline result. A project
without an entry there still appears, using its own heading and summary.
site/summer.json holds the finished 2026 Summer season. site/events.json holds
events and recordings; an event moves from upcoming to past once it ends.
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE, OUT = ROOT / "site", ROOT / "_site"
REPO = "D-Robotics/Robotics-Dream-Keeper-Challenge-Winter"
BLOB = f"https://github.com/{REPO}/blob/main/projects/"
SUMMER = "https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge/blob/develop/projects/"
SKIP = {"README.md", "Example-Project-SampleVision.md"}
esc = html.escape


def fields(text):
    """The '**Name:** value' lines that precede the summary."""
    found = {}
    head = re.split(r"^##\s+(?:\d+\.\s*)?(?:Project\s+)?Summary", text, maxsplit=1, flags=re.M | re.I)[0]
    for line in head.splitlines():
        m = re.match(r"\s*(?:[-*]\s+)?\*\*(.+?)\*\*\s*(.*)", line)
        if m:
            found.setdefault(m[1].strip(" :").lower(), m[2].strip())
    return found


def pick(found, *names):
    return next((found[n] for n in names if n in found), "")


def first_url(value):
    m = re.search(r"https://[^\s<>()\[\]\"'`]+", value)
    return m[0].rstrip(".,;") if m else ""


def stage_of(found):
    """Highest stage submitted. Parts described as 'in progress' do not count."""
    stages = []
    for name in ("stage completed", "stage submitted", "current stage", "stage", "current submission"):
        for part in found.get(name, "").split(";"):
            if "in progress" in part.lower():
                stages += re.findall(r"^\W*([123])()()\s*\(", part)  # "2 (Stage 3 in progress)" is Stage 2
            else:
                stages += re.findall(r"^\W*([123])\b|\bStage\s+([123])\b|\band\s+([123])\b", part)
    return max((int(n) for groups in stages for n in groups if n), default=0)


def plain(md):
    md = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", md)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|[*`]", "", md)).strip()


def load():
    curated = json.loads((SITE / "projects.json").read_text("utf-8"))
    replaced = {old for c in curated.values() for old in c.get("replaces", [])}
    projects = []
    for path in sorted((ROOT / "projects").glob("*.md")):
        if path.name in SKIP | replaced:
            continue
        text, extra = path.read_text("utf-8"), curated.get(path.name, {})
        found = fields(text)
        stage = stage_of(found)
        if not stage:
            print(f"warning: no stage found in {path.name}; left out", file=sys.stderr)
            continue
        heading = re.search(r"^#\s+(.+)", text, re.M)
        summary = re.search(r"^##[^\n]*Summary\s*\n+(.+?)(?:\n\s*\n|\Z)", text, re.M | re.S | re.I)
        blurb = plain(summary[1]) if summary else ""
        who = re.split(r"\s*[(（·,]", plain(pick(found, "participant")))[0]
        projects.append({
            "stage": stage,
            "title": extra.get("title") or (plain(heading[1]) if heading else path.stem),
            "tagline": extra.get("tagline") or re.split(r"(?<=[.!?])\s", blurb)[0][:160],
            "result": extra.get("result", ""),
            "cover": extra.get("cover", ""),
            "who": who,
            "page": BLOB + path.name,
            "code": first_url(pick(found, "repository", "source repository", "project repository", "public source")),
            "demo": extra.get("demo") or first_url(pick(found, "demo video", "demo", "demo evidence")),
        })
    return sorted(projects, key=lambda p: (-p["stage"], p["title"].lower()))


def load_summer():
    blank = {"result": "", "cover": "", "code": "", "demo": ""}
    return [{**blank, **p, "page": SUMMER + p["file"]}
            for p in json.loads((SITE / "summer.json").read_text("utf-8"))]


def open_submissions():
    """Count open PRs that touch projects/. Returns None when GitHub is unreachable."""
    def get(path):
        req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/{path}",
                                     headers={"Accept": "application/vnd.github+json"})
        if os.environ.get("GITHUB_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        with urllib.request.urlopen(req, timeout=20) as res:
            return json.load(res)
    try:
        return sum(any(f["filename"].startswith("projects/") for f in get(f"pulls/{pr['number']}/files?per_page=100"))
                   for pr in get("pulls?state=open&per_page=100"))
    except (OSError, ValueError) as err:
        print(f"warning: open pull requests not counted: {err}", file=sys.stderr)
        return None


def when(stamp):
    return datetime.strptime(stamp, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)


def day(moment):
    return f"{moment:%b} {moment.day}, {moment.year}"


def load_events():
    data = json.loads((SITE / "events.json").read_text("utf-8"))
    now = datetime.now(timezone.utc)
    upcoming = sorted((e for e in data["events"] if when(e["end"]) > now), key=lambda e: e["start"])
    past = sorted((e for e in data["events"] if when(e["end"]) <= now), key=lambda e: e["start"], reverse=True)
    return upcoming, past, data["recordings"]


def upcoming_event(e):
    start = when(e["start"])
    cover = f'<img src="covers/{esc(e["cover"])}" alt="" loading="lazy">' if e.get("cover") else ""
    about = f'<p class="tagline">{esc(e["about"])}</p>' if e.get("about") else ""
    return f"""<article class="next">{cover}<div>
  <p class="meta">Next event</p>
  <h3>{esc(e['title'])}</h3>
  <p class="result">{day(start)}, {start:%H:%M} UTC · {esc(e['place'])}</p>
  {about}
  <p class="actions"><a class="button" href="{esc(e['url'])}">Register on Luma</a></p>
</div></article>"""


def past_event(e):
    return (f'<li><time datetime="{esc(e["start"])}">{day(when(e["start"]))}</time>'
            f'<a href="{esc(e["url"])}">{esc(e["title"])}</a><span>{esc(e["place"])}</span></li>')


def recording(r):
    return f"""<li class="card"><a class="video" href="https://www.youtube.com/watch?v={esc(r['video'])}">
  <span class="art"><img src="covers/events/{esc(r['video'])}.jpg" alt="" width="640" height="360" loading="lazy"></span>
  <span class="meta"><span>{esc(r['date'])}</span><span>{esc(r['length'])}</span></span>
  <h3>{esc(r['title'])}</h3>
</a></li>"""


def card(p):
    if p["cover"]:
        art = f'<img src="covers/{esc(p["cover"])}" alt="" width="960" height="600" loading="lazy">'
    else:
        art = f'<span class="wordmark" aria-hidden="true">{esc(p["title"])}</span>'
    links = [("Showcase", p["page"]), ("Code", p["code"]), ("Demo" if p["stage"] == 3 else "Evidence", p["demo"])]
    links = "".join(f'<a href="{esc(u)}" aria-label="{esc(p["title"])}: {n}">{n}</a>' for n, u in links if u)
    badge = f'<p class="badge">{esc(p["award"])}</p>' if p.get("award") else ""
    result = f'<p class="result">{esc(p["result"])}</p>' if p["result"] else ""
    return f"""<li class="card" data-stage="{p['stage']}">
  <a class="art" href="{esc(p['page'])}" tabindex="-1" aria-hidden="true">{art}</a>
  <p class="meta"><span>{esc(p['who'])}</span><span class="track s{p['stage']}"><i></i><i></i><i></i>Stage {p['stage']}</span></p>
  <h3>{esc(p['title'])}</h3>{badge}
  <p class="tagline">{esc(p['tagline'])}</p>
  {result}
  <p class="links">{links}</p>
</li>"""


def versioned(match):
    """Add a content hash to a local file's address, so browsers fetch it again when it changes."""
    path = SITE / match[2]
    if not path.is_file():
        return match[0]
    return f'{match[1]}="{match[2]}?v={hashlib.sha256(path.read_bytes()).hexdigest()[:8]}"'


def main():
    projects, waiting = load(), open_submissions()
    if not projects:
        sys.exit("error: no projects found")
    summer = load_summer()
    upcoming, past, recordings = load_events()
    review = ""
    if waiting:
        noun = "submission is" if waiting == 1 else "submissions are"
        review = (f'<p class="review"><a href="https://github.com/{REPO}/pulls">{waiting} more {noun} open for review</a>'
                  " and will show here once merged.</p>")
    values = {
        "TOTAL": len(projects),
        **{f"S{n}": sum(p["stage"] >= n for p in projects) for n in (1, 2, 3)},
        **{f"ONLY{n}": sum(p["stage"] == n for p in projects) for n in (1, 2, 3)},
        "REVIEW": review,
        "CARDS": "\n".join(map(card, projects)),
        "UPCOMING": "\n".join(map(upcoming_event, upcoming)),
        "RECORDINGS": "\n".join(map(recording, recordings)),
        "PAST": "\n".join(map(past_event, past)),
        "SUMMER_TOTAL": len(summer),
        "SUMMER_TOP": "\n".join(card(p) for p in summer if p.get("award")),
        "SUMMER_MORE": "\n".join(card(p) for p in summer if not p.get("award")),
    }
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: str(values[m[1]]), (SITE / "index.html").read_text("utf-8"))
    # Fonts are left alone: the preload address must match the one in style.css
    page = re.sub(r'\b(src|href)="((?!fonts/)[\w./-]+)"', versioned, page)
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(SITE, OUT, ignore=shutil.ignore_patterns("*.json", ".DS_Store"))
    (OUT / "index.html").write_text(page, "utf-8")
    print(f"built {len(projects)} projects:", {n: values[f"ONLY{n}"] for n in (3, 2, 1)}, "open PRs:", waiting)


if __name__ == "__main__":
    main()
