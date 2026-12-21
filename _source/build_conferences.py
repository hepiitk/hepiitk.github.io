#!/usr/bin/env python3
"""
build_conferences.py — builds conferences.html, then refreshes index.html

    python3 _source/build_conferences.py

Every meeting the group organises (in-house symposium, conference, workshop,
school ...) is one { ... } block in EVENTS below, all in the same form. The page
shows them newest first, sorted by "start", so the order of the blocks in the
list doesn't matter. To add one, copy any block, paste it at the top and change
the fields (explained just above EVENTS).
"""

import datetime
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_all import *  # noqa: F401,F403  (shared helpers: head, footer, img, ICON, build_index, ...)


# ==========================================================================
# EVENTS  —  edit this list
# ==========================================================================
#   kind      : "Symposium", "Conference", "Workshop", "School" ... shown in the badge
#   id        : the page address of this card, conferences.html#<id>
#               (lowercase, hyphens, no spaces; news items can link to it)
#   start     : first day as "YYYY-MM-DD" (or just "YYYY-MM" / "YYYY" if not known).
#               Puts the events in order, newest first.
#   end       : last day as "YYYY-MM-DD" for a meeting of several days (optional —
#               leave the line out for a one-day meeting). Used by the Home-page
#               box: "Upcoming" -> "Happening now" -> "Recently held".
#   dates     : the dates as they should appear;  "&amp;" is how you write "&"
#   title     : heading of the card
#   body      : one or two sentences under the heading
#   poster    : poster file inside assets/conferences/ (click opens it full
#               size), or None — the card then shows the text across the full width
#   website   : the meeting's own web page, or None
#   sheet     : the long ID in the programme's Google-Sheet link
#               docs.google.com/spreadsheets/d/<ID>/...   or None if there is no sheet
#   gid       : the tab number after "#gid=" in the sheet link, or None for the first tab
#   highlight : True -> maroon badge (use it for the upcoming / latest event)
#   open      : True -> the programme starts unfolded
EVENTS = [
    {
        "kind": "Conference",
        "id": "nsm-2026",
        "start": "2026-12-15",
        "end": "2026-12-19",
        "dates": "15-19 December 2026",
        "title": "National Strings Meeting (NSM) 2026",
        "body": "The 2026 NSM is hosted by the String theory group at the Department of Physics, Indian Institute of Technology Kanpur.",
        "poster": "nsm-2026.webp",
        "website": "https://hepiitk.github.io/nsm2026/index.html",
        "sheet": None,
        "gid": None,
        "highlight": True,
        "open": False,
    },
    {
        "kind": "Symposium",
        "id": "symposium-2026",
        "start": "2026-01-31",
        "end": "2026-02-01",
        "dates": "31 January &amp; 1 February 2026",
        "title": "In-House Symposium 2026",
        "body": "The HEP group at IIT Kanpur organised an in-house symposium across the two days.",
        "poster": "symposium-2026.webp",
        "website": None,
        "sheet": "1ZX2D_ekNjg2hT5NVX8TgTxvaQ5XAxYSDIR8cY_kvVFw",
        "gid": None,
        "highlight": False,
        "open": False,
    },
    {
        "kind": "Symposium",
        "id": "symposium-2025",
        "start": "2025-03-22",
        "end": "2025-03-23",
        "dates": "22 &amp; 23 March 2025",
        "title": "In-House Symposium 2025",
        "body": "The HEP group at IIT Kanpur organised an in-house symposium across both days.",
        "poster": "symposium-2025.webp",
        "website": None,
        "sheet": "13BAoV9avu8Uj0lWPkF5D7oqi47VkHMRknYoY67ZOV6g",
        "gid": "1929783250",
        "highlight": False,
        "open": False,
    },
    {
        "kind": "Conference",
        "id": "aspects-of-cfts-2024",
        "start": "2024",
        "dates": "2024",
        "title": "Aspects of CFTs",
        "body": "A focused meeting on conformal field theory, hosted at IIT Kanpur.",
        "poster": None,
        "website": "https://sites.google.com/view/iitkcft/home",
        "sheet": None,
        "gid": None,
        "highlight": False,
        "open": False,
    },
    {
        "kind": "Symposium",
        "id": "symposium-2024",
        "start": "2024-02-02",
        "end": "2024-02-03",
        "dates": "2 &amp; 3 February 2024",
        "title": "In-House Symposium 2024",
        "body": "Two days of talks across the theory, experiment and string subgroups.",
        "poster": "symposium-2024.webp",
        "website": None,
        "sheet": "15Nq03RAkqwOqRto4QZPhdWVYTuY2QAqFZZJ2mBIgmlo",
        "gid": None,
        "highlight": False,
        "open": False,
    },
    {
        "kind": "Workshop",
        "id": "strings-attached-2-0",
        "start": "2023",
        "dates": "2023",
        "title": "Strings Attached 2.0",
        "body": "The second edition of the group's string theory meeting.",
        "poster": "string-attached-2.0.webp",
        "website": "https://sites.google.com/view/arjunbagchi/events/strings-attached-2-0?authuser=0",
        "sheet": None,
        "gid": None,
        "highlight": False,
        "open": False,
    },
    {
        "kind": "Symposium",
        "id": "symposium-2023",
        "start": "2022-12-20",
        "dates": "20 December 2022",
        "title": "In-House Symposium 2023",
        "body": "The first of the recent series of in-house symposia.",
        "poster": "symposium-2023.webp",
        "website": None,
        "sheet": "1NLZrcR9scQTlMbO4JUFqWcmVNvZK5allDG643ur7AXM",
        "gid": None,
        "highlight": False,
        "open": False,
    },
]

# ==========================================================================
# Page layout  —  you rarely need to change anything below
# ==========================================================================


# How long a finished meeting is still shown as "Recently held" on the Home page.
RECENT_DAYS = 14
STATUS_LABEL = {"upcoming": "Upcoming", "now": "Happening now", "recent": "Recently held"}


def today_ist():
    """Today's date in India, as "YYYY-MM-DD" (the same day the visitors see)."""
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    return datetime.datetime.now(ist).date().isoformat()


def last_day(e):
    """The "end" date, or the start for a one-day meeting."""
    return e.get("end") or e["start"]


def status(e, today=None):
    """"upcoming", "now", "recent" (ended in the last RECENT_DAYS days), "past",
    or "" for a meeting without an exact start date. assets/js/events.js does the
    same sum in the visitor's browser, so the page stays right between builds."""
    if len(e["start"]) != 10:
        return ""
    today = today or today_ist()
    if e["start"] > today:
        return "upcoming"
    if last_day(e) >= today:
        return "now"
    recent_until = (datetime.date.fromisoformat(last_day(e))
                    + datetime.timedelta(days=RECENT_DAYS)).isoformat()
    return "recent" if recent_until >= today else "past"


def date_attrs(e):
    """data-start / data-end on an element, for assets/js/events.js."""
    if len(e["start"]) != 10:
        return ""
    return f' data-start="{e["start"]}" data-end="{last_day(e)}"'


def check(events):
    """Stop with a clear message if a block is missing something."""
    seen = set()
    for e in events:
        name = e.get("title", "?")
        if not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", str(e.get("start", ""))):
            sys.exit(f'build_conferences.py: "{name}" — "start" must look like "2026-01-31" '
                     f'(or "2026-01" or "2026"), not {e.get("start")!r}')
        if e.get("end") and not (re.fullmatch(r"\d{4}-\d{2}-\d{2}", e["end"]) and e["end"] >= e["start"]):
            sys.exit(f'build_conferences.py: "{name}" — "end" must look like "2026-12-19" '
                     f'and come on or after "start", not {e["end"]!r}')
        if e["id"] in seen:
            sys.exit(f'build_conferences.py: two events have the id "{e["id"]}" — make them different')
        seen.add(e["id"])


def card(e):
    # One event: poster | badge, dates, title, text, buttons — then the
    # Google-Sheet programme in a fold-out panel underneath (if there is one).
    badge = (f'<span class="pill pill--accent">{e["kind"]}</span>' if e["highlight"]
             else f'<span class="pill">{e["kind"]}</span>')
    plain_title = html.unescape(e["title"])

    poster_html, buttons = "", []
    if e["poster"]:
        poster_url = f"{IMG_DIR}/conferences/{e['poster']}"
        poster_html = f"""
        <a class="symposium__poster" href="{poster_url}" target="_blank" rel="noopener"
           title="Open the full-size poster">{img('conferences/' + e['poster'], plain_title + ' poster')}</a>"""
        buttons.append(f'<a class="btn btn--ghost" href="{poster_url}" target="_blank" rel="noopener">View poster</a>')
    if e["website"]:
        buttons.append(ext(e["website"], "Meeting website", "external", "btn btn--ghost"))

    programme = ""
    if e["sheet"]:
        drive_url = f"https://drive.google.com/open?id={e['sheet']}"
        buttons.append(ext(drive_url, "Schedule in Drive", "external", "btn btn--ghost"))
        src = f"https://docs.google.com/spreadsheets/d/{e['sheet']}/htmlembed"
        if e["gid"]:
            src += f"?gid={e['gid']}"
        is_open = " open" if e["open"] else ""
        programme = f"""
        <details class="symposium__schedule"{is_open}>
          <summary><span class="symposium__summary-open">Show the programme</span><span class="symposium__summary-close">Hide the programme</span></summary>
          <div class="embed embed--sheet">
            <iframe src="{src}" title="{html.escape(plain_title, quote=True)} programme" loading="lazy"></iframe>
          </div>
        </details>"""

    actions = (f'\n          <div class="cluster symposium__actions">\n            '
               + "\n            ".join(buttons) + "\n          </div>") if buttons else ""
    cls = "symposium" if e["poster"] else "symposium symposium--noposter"
    return f"""      <article class="{cls}" id="{e['id']}" data-reveal>{poster_html}
        <div class="symposium__body">
          <div class="symposium__meta">{badge}<span class="symposium__dates">{e['dates']}</span></div>
          <h2 class="symposium__title">{e['title']}</h2>
          <p class="muted">{e['body']}</p>{actions}
        </div>{programme}
      </article>"""


def build():
    check(EVENTS)
    events = sorted(EVENTS, key=lambda e: e["start"], reverse=True)   # newest first

    body = head(
        "Conference / Workshop",
        "In-house symposia, conferences and workshops organised by the HEP group at IIT Kanpur.",
        "conferences.html",
    )
    body += page_head_band(
        "Conference / Workshop",
        "The group organises an annual two-day in-house symposium, alongside focused "
        "conferences and workshops hosted at IIT Kanpur. All of them are listed below, "
        "newest first.",
        art="symposium",
    )
    body += f"""
  <section class="section section--tight" id="events">
    <div class="wrap">
      <div class="accent-maroon">
{chr(10).join(card(e) for e in events)}
      </div>
    </div>
  </section>
"""
    body += footer()
    write("conferences.html", body)


if __name__ == "__main__":
    build()
    build_index()  # refresh the Home page (index.html) too