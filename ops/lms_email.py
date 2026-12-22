"""The shared email theme for every project — v2 "Night" (23 Oct 2026).

Single source of truth for the HTML all of the automated emails use: My Robot I.S.A., Stock Boom Hunter, Points Per Pound,
Clipped Daily, Last Man Standing and the ops tasks. It lives in this PUBLIC repo because a scheduled task fetches with no
credentials, so a raw URL in any of the private code repos returns 404 and the module never loads.

v2 (Amit, 23 Oct 2026: "Sample D — I like, it's more in keeping with our theme ... change all emails to this theme,
including the internal ones to me, and flag (Internal) in the subject"):
  * deep purple page, plum cards, white text, green accents, a brand tile + wordmark above the first card, uppercase
    condensed headings (Impact on Apple/Windows, falling back to Arial Narrow Bold);
  * dark-mode safe: `color-scheme: light only` declared in both metas and in :root, and every coloured block carries a
    `bgcolor` attribute as well as the inline background longhand, so Apple Mail and Outlook leave the colours alone;
  * `subject()` prefixes "(Internal) " unless `internal=False` — only emails to members or customers pass False.

v2.14 (21 Dec 2026, Amit chose "C with A's shorter list" for the Sunday plan) - member mail, additive: a block
  {"change": [(label, split), ...]} draws one labelled pot bar per row, in the pot card's colours: the pot now, and after
  the plan. CHANGE_BLOCK marks it. A `pot` may carry `colours` ({group label: "green"|"pink"|"muted"}): its groups are then
  drawn in the bar's colours, each holding with its own bar. Without it the pot card renders exactly as before.
v2.13 (14 Dec 2026, Amit chose option A for the plan emails: "the bold number can be somewhat shocking") — member mail,
  additive: figure={...} may carry `size` (px for the big number), `sub` (text, tone) drawn under it ("into cash" in green),
  stats as (label, value, tone) where tone "sell" outlines the box in pink and "buy" in green, and `after`, a line under the
  boxes. FIGURE_SPLIT marks it. Older callers (two-item stats, no sub) render exactly as before.
v2.12 (11 Dec 2026, Amit chose option B: "Videos needs to be separate tile and presented better") — internal mail: a block
  can carry `views` {today, week, week_label, days, platforms, clips, note}: today's video views as the headline, a bar per
  day (today green, pink label), one share bar per platform with today and total, and the top clips. VIEWS_BLOCK marks it.
v2.11 (4 Dec 2026, Amit: "make it more obvious ... Pill at the top?") — member mail: render(chip_tone="pink") fills the top-bar
  chip in pink, so a practice account's email reads "Practice" at a glance. CHIP_TONES marks it.
v2.9 (21 Nov 2026, Amit) — internal mail only: the black scheme becomes "Petrol" (page #0B2530, cards #143746), because
  My Robot Trader's public site now uses black. Background shades only; see _INTERNAL. Member mail is unchanged.
v2.8 (18 Nov 2026, Amit chose "A" for the daily P&L: "most people just want to see how much money the robot has lost or made") —
  member mail only, additive and opt-in: render(figure={...}) puts the day's money in the header card as the biggest thing in the
  email, with the day's one-liner under it and two stats in inset boxes (v2.8.1). FIGURE_HEADER = True marks it. See _figure_header().
v2.7 (4 Nov 2026, Amit: "ensure these are the templates and no drift") — every internal email is one of six notices, so its
  colour says what it means before it's opened (hub DECISIONS D37). NOTICES below is the one table; the top card's outline, the
  INTERNAL NOTICE label, the eyebrow, status pills and the robot all come from it. Only the top card has an outline: no logo ring and no
  coloured rule on other cards (Amit, 4 Nov 2026). render() always picks one: pass notice=
  to say which, otherwise notice_for() works it out, so an internal email can't go out without one. Member mail is unchanged.
  last-man-standing's internal_email.ts copies NOTICES and a test there fails if the two differ.

v2.5 (23 Oct 2026, approved by Amit) — additive: the same cards as v2.4, plus (v2.5.1) the green tag sits at the right edge and
(v2.5.3, 24 Oct) tag columns are pinned right at 1% width and ticks get an 8px gap, because the iPhone Gmail app enlarges
text and re-shares spare width, which pulled tags in from the edge and butted ticks against their text:
  * render(..., badge="Setup check") replaces the green INTERNAL pill's text (the email type: Health, Setup check, ...);
  * a block can carry `checks` [(status, name, note)] (ok = green tick, bad = amber cross, off = muted dash) and
    `link` (label, url) for one green text link under the card;
  * SBH_BRAND is the Stock Boom Hunter robot (S.B.H. tag) with a one-line STOCK BOOM HUNTER wordmark, and its emails
    use the S.B.H.-tagged mood robots automatically (MOODS_SBH, myrobotisa.com/email/sbh/).
v2.6.1 (24 Oct 2026, approved by Amit: "go ahead with the black theme ... for internal") — internal vs member:
  * every internal=True email (My Robot I.S.A., Last Man Standing, Stock Boom Hunter, the other ops repos) renders in a
    black scheme: near-black page, graphite cards, solid tags, the project's logo top left (MRI avatar, the S.B.H.
    robot, the LMS app icon), an INTERNAL NOTICE tag top right, no wordmark; `badge` (Health, Setup check ...) moves
    into the pink eyebrow; LMS gets L.M.S.-tagged robots (myrobotisa.com/email/lms/); iOS data detectors are off;
  * internal=False (anything a member or player reads) is byte-for-byte the v2.5.3 purple theme, untouched;
  * new blocks: `items` [(tag, kind, title, note, link|None)] numbered rows with the tag pinned right (a tag that
    repeats the card's own tag is dropped), and `tiles` [(label, value, note)] in the website dashboard's tile style;
  * LMS_BRAND / LMS_LOGO added; solid_tag(label, kind) for callers that build their own rows.
v2.6.8 (2 Nov 2026, Amit) — internal mail only: headings break long words so a phone layout can't overflow, and a black
  outline covers the side strips the iPhone Gmail app adds. `light only` stays: declaring dark, or nothing, made that app
  invert the black page to white. Member mail is unchanged.
v2.6.5 (25 Oct 2026, Amit's robot picks) — member emails get one robot per email type, in the course style with
  hands and no tag: up day upchart, quieter day tea, all quiet sleep, your turn phone, paused pause sign, milestone trophy,
  setup check magnifier tick; new moods reminder (alarm clock), sent (paper plane), refused / setupfix (wrench), answer
  (bulb), advice (shrug), reply (chat phone), signin (code card). New file names, so emails already sent are unchanged;
  tagged internal emails (S.B.H., L.M.S., D.T.L.) map back to their existing tagged files.
v2.6.4 (24 Oct 2026, Amit's review of the member emails) — additive and opt-in: render(label="Daily digest") puts the logo
  top left and that label top right with no wordmark (member emails, like the internal notices); the headline is always
  white (a gain is said in the green subtitle, not the headline); key/value labels wrap with a gap before the value, and a
  "\n" in a label is a line break; new moods headset (helpdesk), sorry (a person will reply), setup (setup check); the
  calm robot now holds an umbrella (a quieter day) instead of the shield.
v2.6.3 (24 Oct 2026) — the robot is part of the brand: a render with no mood gets the calm robot (up robot when
  tone="up"), tagged for its project; mood=False opts out. Renders that pass a mood are unchanged.
v2.6.2 (24 Oct 2026, Amit chose option C) — Day Trade Lab gets its own logo (the robot with a lab flask, D.T.L. tag,
  DTL_BRAND / DTL_LOGO) and D.T.L.-tagged robots (myrobotisa.com/email/dtl/); detected from the brand or a
  "Day Trade Lab" eyebrow, like the other projects. Member emails unchanged.

Public surface (unchanged from v1, two optional additions):

    render(title, eyebrow_text, subtitle, blocks, cta=None, footnote=None, brand=None, buttons=None, mood=None)
    subject(project, type_, detail, internal=True)
    london(ts=None)

`blocks` is a list of dicts, each one card: `heading`, optional `status` (label, kind), and one of `prose` (str or list),
`table` ({"headers": [...], "rows": [[...]]}), `pills` (list of str or (label, kind)), or `kv` (list of (label, value)).
A block may set `accent: True` to draw it with a green left rule (use for the one thing that needs the reader).
`button`, `small` and `health` blocks: see v2.6.8 below. `kind` for a pill is green / amber / red / muted. `buttons` is a list of (label, url, primary_bool) shown under the cards.
`tone="up"` turns the headline green (a gain); `subtitle` and prose paragraphs may be lists of strings and (text, "gain")
pairs so successes read in bold green. A `days` block ([(label, change), ...]) draws a week strip; add "today": <index> to outline today's tile. `internal` (default True) puts a green INTERNAL badge beside the wordmark: pass internal=False for anything a member,
customer or player receives (same rule as subject()). `brand` is (tile_letter, wordmark, pink_suffix[, logo_url]); with a logo_url the tile is that image (the website's mark), else a green
tile with the letter. `mood` is an image URL shown beside the headline (the robot moods live at myrobotisa.com/email/robot-*.png;
use `mood_for(change)`). A block may carry `more: {"summary": "Show the funds", "items": [...]}`: a show/hide list (<details>, which
Apple Mail opens and closes; Gmail ignores the tag and simply shows the list).

    python3 ops/lms_email.py --demo   # writes sample emails to files
"""
from __future__ import annotations

import argparse
import html
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LONDON = ZoneInfo("Europe/London")

# ---------------------------------------------------------------- theme (v2 Night)
PAGE = "#34003B"        # deep purple page
CARD = "#4B1155"        # plum card
CARD_DEEP = "#3E0A47"   # inset panels / table header
GREEN = "#00E87A"
PINK = "#EA00AB"
INK = "#FFFFFF"
MUTED = "#D9C6DE"
HAIRLINE = "#5E2468"
ON_GREEN = "#34003B"
AMBER_FG, AMBER_BG = "#FFD27A", "#5A3A0E"
RED_FG, RED_BG = "#FF8FB0", "#5C1236"
GREEN_FG, GREEN_BG = "#00E87A", "#14402C"
MUTED_FG, MUTED_BG = "#D9C6DE", "#5A2366"

CARD_RADIUS = 18
PANEL_RADIUS = 14

FONT_STACK = "Poppins,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
HEAD_STACK = "Impact,'Arial Narrow Bold',sans-serif"
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

MRI_LOGO = "https://myrobotisa.com/avatar.png"
MRI_BRAND = ("R", "My Robot", "I.S.A.", MRI_LOGO)
SBH_BRAND = ("S", "Stock Boom", "Hunter", "https://myrobotisa.com/email/sbh-robot.png")  # v2.5 (23 Oct 2026): the robot mark in the I.S.A. style, S.B.H. tag
# v2.4 (23 Oct 2026, approved by Amit): six robot moods, one per kind of day. "steady"/"flat" stay as aliases so older
# callers keep working; the original robot-steady.png / robot-flat.png images stay on the site for emails already sent.
_E = "https://myrobotisa.com/email/"
# v2.6.5 (25 Oct 2026, Amit picked one robot per email type from the 3-option sheets): new files, so emails already
# sent keep the robot they went out with. New keys: reminder, sent, refused, setupfix, answer, advice, reply, signin.
MOODS = {"up": _E + "robot-upchart.png", "milestone": _E + "robot-trophy.png", "calm": _E + "robot-tea.png",
         "quiet": _E + "robot-sleep.png", "yourturn": _E + "robot-phonetick.png", "paused": _E + "robot-pausesign.png",
         "headset": _E + "robot-bulb.png", "sorry": _E + "robot-chatphone.png", "setup": _E + "robot-check.png",
         "reminder": _E + "robot-schedule.png", "sent": _E + "robot-paperplane.png", "refused": _E + "robot-wrench.png",
         "setupfix": _E + "robot-wrench.png", "answer": _E + "robot-bulb.png", "advice": _E + "robot-shrug.png",
         "reply": _E + "robot-chatphone.png", "signin": _E + "robot-codecard.png",
         # v2.6.6 (1 Nov 2026, Amit): the welcome and the "sales open" email use the megaphone; newsletter mail the newspaper.
         "welcome": _E + "robot-megaphone.png", "salesopen": _E + "robot-megaphone.png", "newsletter": _E + "robot-newspaper.png"}
MOODS["steady"], MOODS["flat"] = MOODS["calm"], MOODS["quiet"]
# v2.5 (23 Oct 2026): Stock Boom Hunter emails use the same robots with an S.B.H. tag (myrobotisa.com/email/sbh/);
# render() swaps them in automatically whenever the brand is SBH_BRAND.
# v2.6.5: the tagged sets (sbh/, lms/, dtl/) only have the original files, so a v2.6.5 robot maps back to its original
# name before the folder swap. Member (purple, untagged) emails use the new robots.
_TAGGED = {"robot-upchart.png": "robot-up.png", "robot-trophy.png": "robot-milestone.png", "robot-tea.png": "robot-calm.png",
           "robot-sleep.png": "robot-quiet.png", "robot-phonetick.png": "robot-yourturn.png", "robot-pausesign.png": "robot-paused.png",
           "robot-bulb.png": "robot-headset.png", "robot-chatphone.png": "robot-sorry.png", "robot-check.png": "robot-setup.png",
           "robot-schedule.png": "robot-yourturn.png", "robot-paperplane.png": "robot-milestone.png", "robot-wrench.png": "robot-paused.png",
           "robot-shrug.png": "robot-calm.png", "robot-codecard.png": "robot-yourturn.png"}


def _to_tagged(mood: str) -> str:
    head, _, name = mood.rpartition("/")
    return f"{head}/{_TAGGED.get(name, name)}"


MOODS_SBH = {k: _to_tagged(v).replace(_E, _E + "sbh/") for k, v in MOODS.items()}

PILL_COLORS = {
    "green": (GREEN_FG, GREEN_BG),
    "amber": (AMBER_FG, AMBER_BG),
    "red": (RED_FG, RED_BG),
    "muted": (MUTED_FG, MUTED_BG),
}


# ---------------------------------------------------------------- helpers
def london(ts: datetime | None = None) -> str:
    """A UTC instant as London local time, zone spelled out, e.g. "15 Sep 2026, 14:10 BST". Naive = UTC."""
    if ts is None:
        ts = datetime.now(timezone.utc)
    elif ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(LONDON).strftime("%d %b %Y, %H:%M %Z")


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def _bg(color: str) -> str:
    """bgcolor attribute + both background properties: Outlook drops one or the other."""
    return f'bgcolor="{color}" style="background:{color};background-color:{color};'


def pill(label: str, kind: str = "muted") -> str:
    fg, bg = PILL_COLORS.get(kind, PILL_COLORS["muted"])
    return (f'<span style="display:inline-block;padding:4px 11px;border-radius:999px;font-size:11px;font-weight:800;'
            f'letter-spacing:.06em;text-transform:uppercase;color:{fg};background:{bg};background-color:{bg};'
            f'font-family:{FONT_STACK};white-space:nowrap;">{esc(label)}</span>')


def eyebrow(text: str, color: str = PINK) -> str:
    # v2.3 (23 Oct 2026, Amit): the eyebrow is I.S.A. pink, the same shade as the wordmark; 13px so it reads on plum.
    return (f'<div style="color:{color};font-size:13px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;'
            f'margin:0 0 8px;font-family:{FONT_STACK};">{esc(text)}</div>')


def table(headers: list[str], rows: list[list]) -> str:
    th = "".join(
        f'<th align="left" style="padding:9px 12px;border-bottom:1px solid {HAIRLINE};font-size:11px;color:{MUTED};'
        f'text-transform:uppercase;letter-spacing:.08em;font-weight:800;font-family:{FONT_STACK};">{esc(h)}</th>'
        for h in headers)
    body = "".join(
        "<tr>" + "".join(
            f'<td style="padding:9px 12px;border-bottom:1px solid {HAIRLINE};font-size:14px;color:{INK};'
            f'font-family:{FONT_STACK};">{esc(c)}</td>' for c in row) + "</tr>"
        for row in rows)
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(CARD_DEEP)}'
            f'border-collapse:separate;border-radius:{PANEL_RADIUS}px;overflow:hidden;"><tr>{th}</tr>{body}</table>')


def _pill_row(pills) -> str:
    out = []
    for item in pills:
        label, kind = item if isinstance(item, (tuple, list)) else (item, "muted")
        out.append(pill(label, kind))
    return " ".join(out)


def _prose(prose) -> str:
    paras = prose if isinstance(prose, list) else [prose]
    return "".join(f'<p style="margin:0 0 10px;font-size:15px;line-height:1.6;color:{INK};font-family:{FONT_STACK};">'
                   f'{_segments(p)}</p>' for p in paras if p)


def _kv(pairs) -> str:
    rows = "".join(
        f'<tr><td style="padding:7px 0;font-size:12px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;'
        f'color:{MUTED};font-family:{FONT_STACK};width:44%;vertical-align:top;padding-right:14px;">{esc(k).replace(chr(10), "<br>")}</td>'
        f'<td style="padding:7px 0;font-size:15px;font-weight:700;color:{INK};font-family:{FONT_STACK};">{esc(v)}</td></tr>'
        for k, v in pairs)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'


# v2.6.1 (Amit, 24 Oct 2026): figures as the website's dashboard tiles (myrobotisa.com/demo): an inset card per figure
# with a small uppercase label, the value in a monospace face, and a muted line under it whose change is coloured.
# Each tile is (label, value, note), where value and note are strings or lists of strings and (text, kind) pairs,
# kind "up" (green) or "down" (red, internal notices only).
TILE_UP, TILE_DOWN = "#00E87A", "#FF6B8A"


def _tile_text(part) -> str:
    parts = part if isinstance(part, list) else [part]
    out = []
    for x in parts:
        if isinstance(x, (tuple, list)):
            c = TILE_UP if x[1] == "up" else TILE_DOWN if x[1] == "down" else INK
            out.append(f'<span style="color:{c};">{esc(x[0])}</span>')
        else:
            out.append(esc(x))
    return "".join(out)


def _tile(r, top) -> str:
    label, value, note = r[0], r[1], (r[2] if len(r) > 2 else "")
    return (
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(CARD_DEEP)}'
        f'border:1px solid {HAIRLINE};border-radius:14px;margin:{top}px 0 0;"><tr><td style="padding:14px 16px;">'
        f'<div style="font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:{MUTED};font-family:{FONT_STACK};">{esc(label)}</div>'
        f'<div style="margin-top:4px;font-size:22px;font-weight:600;line-height:1.25;color:{INK};font-family:{TILE_MONO};">{_tile_text(value)}</div>'
        + (f'<div style="margin-top:2px;font-size:13px;line-height:1.45;color:{MUTED};font-family:{FONT_STACK};">{_tile_text(note)}</div>' if note else "")
        + '</td></tr></table>')


METER_COLORS = {"green": "#00E87A", "amber": "#FFA63D", "red": "#FF4D7A"}


def _meter(meter: dict) -> str:
    """v2.10 (Amit, 26 Nov 2026, the GitHub minutes card): one bar under a tile. `parts` are (percent, colour) segments
    from the left, the rest is empty track; `key` names the colours; `ends` are the two labels under the bar's ends."""
    parts = [(max(0.0, float(p)), METER_COLORS.get(c, METER_COLORS["green"])) for p, c in meter.get("parts", []) if float(p) > 0]
    total = sum(p for p, _c in parts)
    if total > 100:
        parts = [(p * 100 / total, c) for p, c in parts]
    rest = max(0.0, 100 - sum(p for p, _c in parts))
    cell = 'height:12px;line-height:12px;font-size:0;'
    cells = "".join(f'<td width="{p:.1f}%" bgcolor="{c}" style="width:{p:.1f}%;background:{c};background-color:{c};{cell}">&nbsp;</td>'
                    for p, c in parts)
    if rest:
        cells += f'<td width="{rest:.1f}%" {_bg(PAGE)}width:{rest:.1f}%;{cell}">&nbsp;</td>'
    small = f'font-size:11.5px;line-height:1.4;color:{MUTED};font-family:{FONT_STACK};'
    key = " &nbsp; ".join(f'<span style="color:{METER_COLORS.get(c, METER_COLORS["green"])};">&#9632;</span> {esc(t)}'
                          for t, c in meter.get("key", []))
    ends = list(meter.get("ends", ("", ""))) + ["", ""]
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:14px 0 0;border-radius:6px;overflow:hidden;"><tr>{cells}</tr></table>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:6px 0 4px;"><tr>'
            f'<td style="{small}white-space:nowrap;">{esc(ends[0])}</td><td align="center" style="{small}">{key}</td>'
            f'<td align="right" style="{small}white-space:nowrap;">{esc(ends[1])}</td></tr></table>')


def _tiles(rows, pair=None, meter=None) -> str:
    """Stacked tiles. v2.10: `pair` is two row indices drawn side by side (short values only: each gets half a phone);
    `meter` draws a bar after row `meter["after"]` (default 0). A theme older than v2.10 ignores both and stacks."""
    rows = list(rows)
    pair = [i for i in (pair or []) if isinstance(i, int) and 0 <= i < len(rows)]
    pair = pair if len(pair) == 2 and pair[1] == pair[0] + 1 else []
    out, i = [], 0
    while i < len(rows):
        top = 0 if i == 0 else 10
        if pair and i == pair[0]:
            out.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
                       f'<td width="50%" valign="top" style="width:50%;padding-right:5px;">{_tile(rows[i], top)}</td>'
                       f'<td width="50%" valign="top" style="width:50%;padding-left:5px;">{_tile(rows[i + 1], top)}</td></tr></table>')
            last, i = i + 1, i + 2
        else:
            out.append(_tile(rows[i], top))
            last, i = i, i + 1
        if meter and i - 1 >= meter.get("after", 0) > last - (2 if pair and last == pair[1] else 1):
            out.append(_meter(meter))
    return "".join(out)


TILE_MONO = "'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def _more(more: dict) -> str:
    items = "".join(f'<li style="margin:4px 0;font-size:14px;line-height:1.5;color:{INK};font-family:{FONT_STACK};">{esc(i)}</li>'
                    for i in more.get("items", []))
    return (f'<details style="margin-top:10px;"><summary style="cursor:pointer;font-size:13px;font-weight:800;color:{GREEN};'
            f'font-family:{FONT_STACK};list-style:none;">&#9656; {esc(more.get("summary", "Show more"))}</summary>'
            f'<ul style="margin:8px 0 0;padding-left:18px;">{items}</ul></details>')


def _segments(sub) -> str:
    """Subtitle as a string, or a list of strings and (text, kind) pairs; kind "gain" is bold green (celebrate every
    success), "note" is muted. Losses are never red in member mail: say them plainly in the normal colour."""
    if isinstance(sub, str):
        return esc(sub)
    out = []
    for part in sub:
        text, kind = part if isinstance(part, (tuple, list)) else (part, "")
        out.append(f'<span style="color:{GREEN};font-weight:800;">{esc(text)}</span>' if kind == "gain" else esc(text))
    return "".join(out)


def _days(days, today=None) -> str:
    """A week strip: one tile per day, green for an up day, plum for a down or flat day (never red).
    v2.7.1 (4 Nov 2026, Amit): `today` is the index of today's tile, drawn with a pink outline and white text so a lone green
    up day isn't read as "you are here". Colour still only means up or down; an up day today stays green inside the outline.
    v2.8.3 (19 Nov 2026, his option 2): the amount sits inside the tile in whole pounds, on one line, because "−£25.09" under a
    phone-width column broke after the minus sign. The exact total is the card's status pill. A tile with no amount (W1 to W7)
    is the label alone, as before."""
    cells = []
    for i, (label, chg) in enumerate(days):
        up = chg is not None and chg > 0
        bgc = GREEN_BG if up else MUTED_BG
        fg = GREEN if up else MUTED
        pounds = None if chg is None else int(abs(chg) + 0.5)
        amt = "" if chg is None else (("+" if chg > 0 and pounds else "\u2212" if chg < 0 and pounds else "") + f"£{pounds:,}")
        now = i == today
        if now and not up:
            fg = INK
        pad = "padding:7px 0;" if amt else "padding:6px 0;"
        ring = f"border:2px solid {PINK};{pad}" if now else f"border:2px solid {bgc};{pad}"   # same size with or without the outline
        inner = (f'<div style="font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;">{esc(label)}</div>'
                 + (f'<div style="margin-top:3px;font-size:12px;font-weight:800;white-space:nowrap;">{esc(amt)}</div>' if amt else ""))
        cells.append(f'<td align="center" valign="top" style="padding:0 3px;vertical-align:top;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">'
                     f'<tr><td align="center" {_bg(bgc)}border-radius:12px;{ring}color:{fg};font-family:{FONT_STACK};">{inner}</td></tr>'
                     f'</table></td>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;"><tr>{"".join(cells)}</tr></table>'


VIEWS_BLOCK = True   # v2.12: blocks may carry `views` (see _views)


def _views(v: dict) -> str:
    """v2.12: the Videos card. v = {"today": int, "week": int, "week_label": str,
    "days": [(label, views|None, is_today)], "platforms": [(name, colour, today, total)],
    "clips": [(title, platform, colour, gained, is_new)], "note": str}. Plain tables only, so every mail app draws it."""
    def lab(t):
        return (f'<div style="font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{MUTED};'
                f'font-family:{FONT_STACK};">{esc(t)}</div>')
    head = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
            f'<td valign="bottom"><div style="font-family:{HEAD_STACK};font-size:46px;line-height:1;color:{INK};">{int(v.get("today") or 0):,}</div>'
            f'<div style="margin-top:4px;font-size:13px;color:{MUTED};font-family:{FONT_STACK};">views today</div></td>'
            f'<td align="right" valign="bottom"><div style="font-size:13px;color:{MUTED};font-family:{FONT_STACK};">{esc(v.get("week_label") or "this week")}</div>'
            f'<div style="font-family:{HEAD_STACK};font-size:24px;color:{INK};">{int(v.get("week") or 0):,}</div></td></tr></table>')
    days = v.get("days") or []
    strip = ""
    if days:
        mx = max([d[1] or 0 for d in days] + [1])
        cells = []
        for label, n, now in days:
            h = 4 if not n else max(6, round(70 * n / mx))
            col = GREEN if now else HAIRLINE
            cells.append(
                f'<td align="center" valign="bottom" style="padding:0 3px;vertical-align:bottom;">'
                f'<div style="font-size:12px;font-weight:800;color:{INK if now else MUTED};font-family:{FONT_STACK};margin-bottom:4px;">'
                f'{"–" if n is None else f"{n:,}"}</div>'
                f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td height="{h}" {_bg(col)}height:{h}px;'
                f'line-height:{h}px;font-size:0;border-radius:6px 6px 2px 2px;">&nbsp;</td></tr></table>'
                f'<div style="margin-top:6px;font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;'
                f'color:{PINK if now else MUTED};font-family:{FONT_STACK};">{esc(label)}</div></td>')
        strip = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;margin-top:16px;">'
                 f'<tr>{"".join(cells)}</tr></table>')
    plats = v.get("platforms") or []
    tot_today = sum(max(p[2] or 0, 0) for p in plats)
    prow = (f'<tr><td></td><td></td><td align="right" style="padding-left:10px;">{lab("Today")}</td>'
            f'<td align="right" style="padding-left:10px;">{lab("Total")}</td></tr>')
    for name, colour, today, total in plats:
        w = round(100 * max(today or 0, 0) / tot_today) if tot_today else 0
        bar = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(CARD_DEEP)}border-radius:5px;"><tr>'
               + (f'<td width="{w}%" height="10" {_bg(colour)}width:{w}%;height:10px;line-height:10px;font-size:0;border-radius:5px;">&nbsp;</td>' if w else "")
               + f'<td height="10" style="height:10px;line-height:10px;font-size:0;">&nbsp;</td></tr></table>')
        prow += (f'<tr><td style="padding:7px 10px 7px 0;white-space:nowrap;width:1%;font-size:13px;color:{INK};font-family:{FONT_STACK};">'
                 f'<span style="display:inline-block;width:9px;height:9px;border-radius:5px;background:{colour};background-color:{colour};margin-right:6px;"></span>{esc(name)}</td>'
                 f'<td style="padding:7px 0;">{bar}</td>'
                 f'<td align="right" style="padding:7px 0 7px 10px;white-space:nowrap;width:1%;font-size:14px;font-weight:800;'
                 f'color:{INK if today else MUTED};font-family:{FONT_STACK};">{"–" if today is None else f"+{today:,}"}</td>'
                 f'<td align="right" style="padding:7px 0 7px 10px;white-space:nowrap;width:1%;font-size:12px;color:{MUTED};'
                 f'font-family:{FONT_STACK};">{(total or 0):,}</td></tr>')
    ptab = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:14px;">{prow}</table>'
            if plats else "")
    clips = v.get("clips") or []
    ctab = ""
    if clips:
        rows = ""
        for i, (title, plat, colour, gained, new) in enumerate(clips, 1):
            line = "" if i == 1 else f"border-top:1px solid {HAIRLINE};"
            tag = (f' <span style="font-size:10px;font-weight:800;letter-spacing:.08em;color:#2A1A00;background:#FFD27A;'
                   f'background-color:#FFD27A;padding:2px 6px;border-radius:6px;">NEW</span>') if new else ""
            rows += (f'<tr><td valign="top" width="22" style="width:22px;padding:9px 0;font-family:{HEAD_STACK};font-size:18px;color:{MUTED};">{i}</td>'
                     f'<td style="padding:9px 8px;{line}font-size:14px;line-height:1.35;color:{INK};font-family:{FONT_STACK};">{esc(title)}'
                     f'<div style="margin-top:3px;font-size:12px;color:{MUTED};"><span style="display:inline-block;width:9px;height:9px;'
                     f'border-radius:5px;background:{colour};background-color:{colour};margin-right:6px;"></span>{esc(plat)}{tag}</div></td>'
                     f'<td align="right" valign="top" width="1%" style="width:1%;padding:9px 0;{line}white-space:nowrap;font-size:16px;'
                     f'font-weight:800;color:{GREEN if gained else MUTED};font-family:{FONT_STACK};">+{gained:,}</td></tr>')
        ctab = (f'<div style="margin-top:16px;">{lab("Top clips today")}</div>'
                f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:4px;">{rows}</table>')
    note = (f'<div style="margin-top:10px;font-size:12px;line-height:1.5;color:{MUTED};font-family:{FONT_STACK};">{esc(v["note"])}</div>'
            if v.get("note") else "")
    return head + strip + ptab + ctab + note


def _spark(sp: dict) -> str:
    """v2.4 (23 Oct 2026, approved by Amit): the pot over time as a row of thin bars built from table cells
    (no images, so it shows in every mail app). Latest bar green, the rest soft plum; start and end labelled beneath."""
    vals = [float(v) for v in sp["values"]]
    lo, hi = min(vals), max(vals); rng = (hi - lo) or 1.0
    cells = []
    for i, v in enumerate(vals):
        h = 10 + round((v - lo) / rng * 50)
        c = GREEN if i == len(vals) - 1 else "#7A3A86"
        cells.append(f'<td valign="bottom" style="padding:0 1px;height:62px;"><div style="height:{h}px;line-height:{h}px;font-size:1px;'
                     f'background:{c};background-color:{c};border-radius:3px 3px 0 0;">&nbsp;</div></td>')
    labels = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
              f'<td style="padding-top:6px;font-size:12px;color:{MUTED};font-family:{FONT_STACK};">{esc(sp.get("start", ""))}</td>'
              f'<td align="right" style="padding-top:6px;font-size:12px;font-weight:800;color:{GREEN};font-family:{FONT_STACK};">{esc(sp.get("end", ""))}</td></tr></table>')
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;"><tr>{"".join(cells)}</tr></table>'
            + labels)


def _did(items) -> str:
    """v2.4: "What the robot did" as short ticked lines, so a member sees the work in one glance."""
    rows = "".join(f'<tr><td valign="top" width="26" style="width:26px;padding:4px 8px 4px 0;font-size:15px;font-weight:900;color:{GREEN};font-family:{FONT_STACK};">&#10003;</td>'
                   f'<td style="padding:4px 0;font-size:15px;line-height:1.5;color:{INK};font-family:{FONT_STACK};">{_segments(t)}</td></tr>' for t in items)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'


def _milestone(m: dict) -> str:
    """v2.4: a milestone card body: big green figure, one warm line, and a pill row of what got them there."""
    big = (f'<div style="font-family:{HEAD_STACK};font-size:44px;line-height:1;letter-spacing:.01em;text-transform:uppercase;'
           f'color:{GREEN};margin:2px 0 10px;">{esc(m["big"])}</div>')
    pills = _pill_row(m["pills"]).replace("letter-spacing:.06em;", f"letter-spacing:.06em;border:1px solid {GREEN};") if m.get("pills") else ""
    return big + _prose(m.get("prose", "")) + pills


def _checks(rows) -> str:
    """v2.5 (23 Oct 2026, for the setup check and health emails): one row per check, a mark then the name and a short note.
    status ok = green tick, bad = amber cross (owner mail only; member mail never shows red), off = muted dash."""
    marks = {"ok": ("&#10003;", GREEN), "bad": ("&#10007;", AMBER_FG), "off": ("&ndash;", MUTED)}
    out = []
    for status, name, note in rows:
        m, c = marks.get(status, marks["off"])
        out.append(f'<tr><td valign="top" width="26" style="width:26px;padding:6px 8px 6px 0;font-size:15px;font-weight:900;color:{c};font-family:{FONT_STACK};">{m}</td>'
                   f'<td style="padding:6px 0;font-size:15px;line-height:1.4;color:{INK};font-family:{FONT_STACK};"><b>{esc(name)}</b>'
                   + (f'<br><span style="font-size:13px;color:{MUTED};">{esc(note)}</span>' if note else "") + '</td></tr>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{"".join(out)}</table>'



# v2.6.7 (1 Nov 2026, Amit picked receipt C for the Sunday plan, and for the orders-sent email the receipt led by a
# Face ID strip instead of a stamp, with the member's strategy in the top bar): a receipt.
#   receipt: {"groups": [{"label": "Selling", "kind": "sell"|"buy", "rows": [(title, note, amount_text), ...]}, ...],
#             "total": (label, amount_text, positive),            # the dashed bottom line, e.g. cash after this week
#             "approved": {"title": "Approved with Face ID", "sub": "Sun 1 Nov, 21:07 GMT · nothing left for you to do"}}
# Sell is pink and buy green, the same colours as the red and green solid tags. The Face ID icon is a PNG (email apps
# drop SVG); the words carry the meaning with images off.
FACEID_ICON = _E + "icon-faceid.png"
GREEN_BG_DARK = "#14402C"   # the green pill's background on dark
_SIDE = {"sell": "#FF4D7A", "buy": "#00E87A"}


def _receipt(r: dict) -> str:
    out = []
    ap = r.get("approved")
    if ap:
        sub = f'<div style="margin-top:1px;font-size:13px;line-height:1.45;color:{MUTED};">{esc(ap["sub"])}</div>' if ap.get("sub") else ""
        out.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(GREEN_BG_DARK)}border-radius:14px;margin:0 0 14px;">'
                   f'<tr><td width="52" style="width:52px;padding:12px 0 12px 14px;"><img src="{esc(ap.get("icon") or FACEID_ICON)}" width="38" height="38" '
                   f'alt="" style="display:block;width:38px;height:38px;border:0;"></td><td style="padding:12px 14px 12px 12px;font-family:{FONT_STACK};">'
                   f'<div style="font-size:15px;font-weight:800;color:{GREEN};">{esc(ap.get("title") or "Approved")}</div>{sub}</td></tr></table>')
    rows = []
    for g in r.get("groups") or []:
        col = _SIDE.get(g.get("kind"), MUTED)
        rows.append(f'<tr><td colspan="2" style="padding:10px 0 2px;font-family:{FONT_STACK};">'
                    f'<span style="display:inline-block;width:10px;height:10px;border-radius:5px;background:{col};'
                    f'background-color:{col};margin-right:8px;"></span><span style="font-size:12px;font-weight:900;'
                    f'letter-spacing:.1em;text-transform:uppercase;color:{col};">{esc(g.get("label", ""))}</span></td></tr>')
        for title, note, amount in g.get("rows") or []:
            rows.append(
                f'<tr><td valign="top" style="padding:9px 10px 9px 0;font-family:{FONT_STACK};">'
                f'<div style="font-size:15px;font-weight:700;line-height:1.35;color:{INK};">{esc(title)}</div>'
                + (f'<div style="margin-top:2px;font-size:13px;line-height:1.45;color:{MUTED};">{esc(note)}</div>' if note else "")
                + f'</td><td valign="top" align="right" style="padding:9px 0;font-size:15px;font-weight:800;color:{INK};'
                f'font-family:{FONT_STACK};white-space:nowrap;">{esc(amount)}</td></tr>')
    tot = r.get("total")
    if tot:
        label, amount, positive = tot
        dashed = f"border-top:2px dashed {HAIRLINE};"
        rows.append(f'<tr><td style="padding:12px 0 0;{dashed}font-size:14px;font-weight:800;color:{MUTED};font-family:{FONT_STACK};">'
                    f'{esc(label)}</td><td align="right" style="padding:12px 0 0;{dashed}font-family:{HEAD_STACK};font-size:22px;'
                    f'color:{GREEN if positive else INK};white-space:nowrap;">{esc(amount)}</td></tr>')
    out.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{"".join(rows)}</table>')
    return "".join(out)

def _link(link) -> str:
    """v2.5: a block can end with one green text link: ("Open the run", url)."""
    label, url = link
    return (f'<div style="margin-top:8px;"><a href="{esc(url)}" style="font-size:14px;font-weight:800;color:{GREEN};'
            f'text-decoration:none;font-family:{FONT_STACK};">{esc(label)} &rarr;</a></div>')


def mood_for(change: float | None) -> str:
    """Robot for the headline: arms up on a gain, shield-and-tick on a dip, cup of tea when flat or unknown."""
    if change is None or abs(change) < 0.005:
        return MOODS["quiet"]
    return MOODS["up"] if change > 0 else MOODS["calm"]


def scenario(change: float | None, paused: bool = False, to_approve: int = 0, milestone: str | None = None) -> dict:
    """v2.4: one template, six kinds of day. Picks, in priority order, paused > your turn > milestone > good day > calm dip
    > quiet day, and returns what changes with it: key, robot image, headline tone ("up" = green) and the lead card's job.
    Everything else in the email (holdings, checks, room before the halt, week strip, trend) stays where members expect it."""
    if paused:
        key = "paused"
    elif to_approve:
        key = "yourturn"
    elif milestone:
        key = "milestone"
    elif change is not None and change > 0.005:
        key = "up"
    elif change is not None and change < -0.005:
        key = "calm"
    else:
        key = "quiet"
    lead = {"paused": "why it paused, that your money is safe, and the one thing to do",
            "yourturn": "the orders waiting for you and the deadline",
            "milestone": "the milestone card", "up": "what the robot did today",
            "calm": "a quieter day: the rules held, still ahead since the start", "quiet": "nothing happened, nothing to do"}[key]
    return {"key": key, "robot": MOODS[key], "tone": "up" if key in ("up", "milestone") else None, "lead": lead}


# v2.6.8 (4 Nov 2026, Amit: "Review the fix should be in the same pane"; Health "clearer on what's happening and actions").
#   button: (label, url, primary)   a pill button inside the card that asks for the tap
#   small:  "text"                  a quiet line under it
#   health: [(mark, title, now, robot, you), ...]   mark ok | warn | bad. One row per thing, always answering the same three
#           questions. Owner mail only: member mail never shows red.
BLOCK_BUTTONS = True
_HEALTH = {"ok": ("&#10003;", GREEN), "warn": ("!", AMBER_FG), "bad": ("&#10005;", "#FF8FB0")}


def _health(rows) -> str:
    out = []
    for mark, title, now, robot, you in rows:
        g, c = _HEALTH.get(mark, _HEALTH["ok"])
        strong = c if mark != "ok" else None
        def line(k, v, col=None):
            return (f'<tr><td valign="top" width="58" style="width:58px;font-size:13px;line-height:1.45;color:{MUTED};padding:3px 8px 0 0;font-family:{FONT_STACK};">{k}</td>'
                    f'<td style="font-size:14px;line-height:1.45;color:{col or INK};padding-top:3px;font-weight:{800 if col else 400};font-family:{FONT_STACK};">{esc(v)}</td></tr>')
        out.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 14px;"><tr>'
                   f'<td width="22" valign="top" style="width:22px;color:{c};font-weight:800;font-size:16px;font-family:{FONT_STACK};">{g}</td>'
                   f'<td style="font-size:15px;font-weight:800;color:{INK};font-family:{FONT_STACK};">{esc(title)}</td></tr><tr><td></td><td>'
                   f'<table role="presentation" cellpadding="0" cellspacing="0">{line("Now", now)}{line("Robot", robot)}{line("You", you, strong)}</table></td></tr></table>')
    return "".join(out)


# v2.7.2 (4 Nov 2026, Amit picked this over the top-five list): what's in the pot on one card. A split bar made of table cells
# (no images), every holding in groups with pounds and share lined up on the right, then cash and the total.
#   pot: {"split": [(label, pct, "green"|"pink"|"muted"), ...],
#         "groups": [(label, total_text, [(name, value_text, share_text), ...]), ...],
#         "lines": [(label, value_text), ...]}
POT_BLOCK = True
CHIP_TONES = ("pink",)   # v2.11: render(chip_tone="pink") is understood
_POT_COLOURS = {"green": GREEN, "pink": PINK, "muted": MUTED}


_POT_TEXT = {"green": GREEN, "pink": "#FF7AC0", "muted": MUTED}   # the brand pink is too dark for small text on the card


def _pot_colour(p: dict) -> str:
    """v2.14: the pot card in colour. Each group has a dot, name and total in its colour; each holding a bar, longest = the
    biggest holding, so sizes compare at a glance. The figures say the same with colours or images off."""
    kinds, groups, lines = p["colours"], p.get("groups") or [], p.get("lines") or []
    num = lambda share: int("".join(ch for ch in str(share) if ch.isdigit()) or 0)   # noqa: E731
    top = max([num(sh) for _, _, items in groups for _, _, sh in items] or [1]) or 1
    out = []

    def head(label, total, kind, gap):
        c = _POT_TEXT.get(kind, MUTED)
        return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:{gap}px;"><tr>'
                f'<td style="padding:0 8px 0 0;font-size:16px;font-weight:800;color:{c};font-family:{FONT_STACK};">'
                f'<span style="display:inline-block;width:10px;height:10px;border-radius:5px;background:{_POT_COLOURS.get(kind, MUTED)};'
                f'background-color:{_POT_COLOURS.get(kind, MUTED)};margin-right:8px;"></span>{esc(label)}</td>'
                f'<td align="right" style="font-size:16px;font-weight:800;color:{c};font-family:{FONT_STACK};white-space:nowrap;">{esc(total)}</td></tr></table>')

    for i, (label, total, items) in enumerate(groups):
        kind = kinds.get(label, "muted")
        out.append(head(label, total, kind, 0 if i == 0 else 22))
        for name, value, share in items:
            w = max(4, min(100, round(num(share) / top * 100)))
            rest = f'<td width="{100 - w}%" height="6" {_bg(CARD_DEEP)}width:{100 - w}%;height:6px;line-height:6px;font-size:1px;">&nbsp;</td>' if w < 100 else ""
            out.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:12px;"><tr>'
                       f'<td style="padding-right:8px;font-size:15px;line-height:1.35;color:{INK};font-family:{FONT_STACK};">{esc(name)}</td>'
                       f'<td align="right" valign="top" style="font-size:15px;font-weight:700;color:{INK};font-family:{FONT_STACK};white-space:nowrap;">{esc(value)}'
                       f' <span style="font-size:12px;font-weight:400;color:{MUTED};">&nbsp;{esc(share)}</span></td></tr></table>'
                       f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;border-radius:3px;overflow:hidden;margin-top:6px;"><tr>'
                       f'<td width="{w}%" height="6" {_bg(_POT_COLOURS.get(kind, MUTED))}width:{w}%;height:6px;line-height:6px;font-size:1px;">&nbsp;</td>{rest}</tr></table>')
    for label, value in lines[:-1]:
        out.append(head(label, value, kinds.get(label, "muted"), 22))
    if lines:
        label, value = lines[-1]
        out.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(CARD_DEEP)}border-radius:{PANEL_RADIUS}px;border:2px solid {GREEN};margin-top:20px;"><tr>'
                   f'<td style="padding:12px 14px;font-size:15px;font-weight:800;color:{INK};font-family:{FONT_STACK};">{esc(label)}</td>'
                   f'<td align="right" style="padding:12px 14px;font-family:{HEAD_STACK};font-size:22px;color:{INK};white-space:nowrap;">{esc(value)}</td></tr></table>')
    return "".join(out)


def _pot(p: dict) -> str:
    if p.get("colours"):
        return _pot_colour(p)
    parts = [(lab, pct, _POT_COLOURS.get(kind, MUTED)) for lab, pct, kind in p.get("split") or [] if pct > 0]
    bar = "".join(f'<td width="{pct}%" height="12" {_bg(c)}width:{pct}%;height:12px;line-height:12px;font-size:1px;">&nbsp;</td>' for _, pct, c in parts)
    key = "".join(f'<td style="padding-top:8px;font-size:12px;color:{MUTED};font-family:{FONT_STACK};white-space:nowrap;">'
                  f'<span style="display:inline-block;width:8px;height:8px;border-radius:4px;background:{c};background-color:{c};margin-right:5px;"></span>'
                  f'{esc(lab)} {pct}%</td>' for lab, pct, c in parts)
    head = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;border-radius:6px;overflow:hidden;"><tr>{bar}</tr></table>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:6px;"><tr>{key}</tr></table>') if parts else ""
    def sum_row(label, value, colour=MUTED):
        line = f"border-bottom:1px solid {HAIRLINE};" if colour == MUTED else ""
        return (f'<tr><td style="padding:12px 0 6px;{line}font-size:13px;font-weight:800;color:{colour};font-family:{FONT_STACK};">{esc(label)}</td>'
                f'<td colspan="2" align="right" style="padding:12px 0 6px;{line}font-size:13px;font-weight:800;color:{colour};font-family:{FONT_STACK};white-space:nowrap;">{esc(value)}</td></tr>')
    rows = []
    for label, total, items in p.get("groups") or []:
        rows.append(sum_row(label, total))
        for name, value, share in items:
            rows.append(f'<tr><td style="padding:8px 8px 0 0;font-size:15px;line-height:1.35;color:{INK};font-family:{FONT_STACK};">{esc(name)}</td>'
                        f'<td align="right" valign="top" style="padding-top:8px;font-size:15px;font-weight:700;color:{INK};font-family:{FONT_STACK};white-space:nowrap;">{esc(value)}</td>'
                        f'<td align="right" valign="top" width="42" style="width:42px;padding-top:10px;font-size:12px;color:{MUTED};font-family:{FONT_STACK};white-space:nowrap;">{esc(share)}</td></tr>')
    lines = p.get("lines") or []
    for i, (label, value) in enumerate(lines):
        rows.append(sum_row(label, value, INK if i == len(lines) - 1 else MUTED))
    return f'{head}<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{"".join(rows)}</table>'


CHANGE_BLOCK = True


def _change(rows) -> str:
    """v2.14: the same pot at two moments, one bar under the other, so the eye compares them. rows: (label, split as in `pot`)."""
    out = []
    for i, (label, split) in enumerate(rows):
        out.append(f'<div style="margin:{0 if i == 0 else 16}px 0 6px;font-size:14px;font-weight:700;color:{INK};font-family:{FONT_STACK};">{esc(label)}</div>'
                   + _pot({"split": split}))
    return "".join(out)


# v2.7.3 (6 Nov 2026, Amit picked option A): the safety stop card, laid out like the pot card. A bar of table cells runs from
# the stop to the high point and empties as the pot falls, then the figures line up the same way as the pot's.
#   safety: {"fill": 20, "tone": "green"|"amber"|"muted", "ends": (left_label, right_label),
#            "rows": [(label, value_text), ...], "total": (label, value_text, share_text_or_None), "note": str}
SAFETY_BLOCK = True
_SAFETY_TONES = {"green": GREEN, "amber": AMBER_FG, "muted": MUTED}


def _safety(s: dict) -> str:
    fill = max(0, min(100, int(s.get("fill") or 0)))
    colour = _SAFETY_TONES.get(s.get("tone"), MUTED)
    cell = lambda pct, c: f'<td width="{pct}%" height="12" {_bg(c)}width:{pct}%;height:12px;line-height:12px;font-size:1px;">&nbsp;</td>'  # noqa: E731
    cells = (cell(fill, colour) if fill else "") + (cell(100 - fill, CARD_DEEP) if fill < 100 else "")
    left, right = s.get("ends") or ("", "")
    end = lambda text, side: (f'<td align="{side}" style="padding-top:8px;font-size:12px;color:{MUTED};font-family:{FONT_STACK};'  # noqa: E731
                              f'white-space:nowrap;">{esc(text)}</td>')
    head = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;border-radius:6px;overflow:hidden;"><tr>{cells}</tr></table>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:4px;"><tr>{end(left, "left")}{end(right, "right")}</tr></table>')
    rows = "".join(f'<tr><td style="padding:8px 8px 0 0;font-size:15px;line-height:1.35;color:{INK};font-family:{FONT_STACK};">{esc(label)}</td>'
                   f'<td align="right" valign="top" style="padding-top:8px;font-size:15px;font-weight:700;color:{INK};font-family:{FONT_STACK};white-space:nowrap;">{esc(value)}</td></tr>'
                   for label, value in s.get("rows") or [])
    rule = f'<tr><td colspan="2" height="12" style="height:12px;line-height:12px;font-size:1px;border-bottom:1px solid {HAIRLINE};">&nbsp;</td></tr>'
    label, value, share = s["total"]
    tail = (f' <span style="font-size:12px;font-weight:400;color:{MUTED};">{esc(share)}</span>' if share else "")
    total = (f'<tr><td style="padding:12px 8px 0 0;font-size:15px;font-weight:800;color:{INK};font-family:{FONT_STACK};">{esc(label)}</td>'
             f'<td align="right" valign="top" style="padding-top:12px;font-size:15px;font-weight:800;color:{INK};font-family:{FONT_STACK};white-space:nowrap;">{esc(value)}{tail}</td></tr>')
    note = f'<div style="margin-top:14px;font-size:13px;line-height:1.55;color:{MUTED};font-family:{FONT_STACK};">{esc(s.get("note") or "")}</div>'
    return f'{head}<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}{rule}{total}</table>{note}'


def _block_body(block: dict) -> str:
    return (_block_body_inner(block) + (_more(block["more"]) if block.get("more") else "")
            + (_link(block["link"]) if block.get("link") else "")
            + (f'<div style="margin-top:12px;">{button(*block["button"])}</div>' if block.get("button") else "")
            + (f'<div style="margin-top:8px;font-size:13px;line-height:1.5;color:{MUTED};font-family:{FONT_STACK};">{esc(block["small"])}</div>' if block.get("small") else ""))


def _block_body_inner(block: dict) -> str:
    if "views" in block:
        return _views(block["views"])
    if "health" in block:
        return _health(block["health"])
    if "spark" in block:
        return _spark(block["spark"]) + ('<div style="height:12px;line-height:12px;">&nbsp;</div>' + _prose(block["prose"]) if block.get("prose") else "")
    if "items" in block:
        st = (block.get("status") or ("",))[0]
        return _items(block["items"], hide=str(st))
    if "checks" in block:
        return _checks(block["checks"]) + ('<div style="height:8px;line-height:8px;">&nbsp;</div>' + _prose(block["prose"]) if block.get("prose") else "")
    if "did" in block:
        return _did(block["did"])
    if "steps" in block:
        return _steps(block["steps"])
    if "ticks" in block:
        return _ticks(block["ticks"]) + (_prose(block["prose"]) if block.get("prose") else "")
    if "milestone" in block:
        return _milestone(block["milestone"])
    if "change" in block:
        return _change(block["change"])
    if "pot" in block:
        return _pot(block["pot"])
    if "safety" in block:
        return _safety(block["safety"])
    if "days" in block:
        return _days(block["days"], block.get("today")) + ('<div style="height:14px;line-height:14px;">&nbsp;</div>' + _prose(block["prose"]) if block.get("prose") else "")
    if "table" in block:
        return table(block["table"]["headers"], block["table"]["rows"])
    if "pills" in block:
        return _pill_row(block["pills"])
    if "tiles" in block:
        return _tiles(block["tiles"], block.get("pair"), block.get("meter"))
    if "receipt" in block:
        return _receipt(block["receipt"])
    if "kv" in block:
        return _kv(block["kv"])
    return _prose(block.get("prose", ""))


def section(heading: str, body_html: str, status: tuple | None = None) -> str:
    st = pill(*status) if status else ""
    head = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
            f'<td style="font-family:{HEAD_STACK};font-size:20px;font-weight:400;letter-spacing:.02em;'
            f'text-transform:uppercase;color:{INK};line-height:1.15;">{esc(heading)}</td>'
            f'<td align="right" width="1%" style="width:1%;vertical-align:top;padding-left:12px;white-space:nowrap;">{st}</td></tr></table>')
    return f'<tr><td style="padding:20px 24px;">{head}<div style="margin-top:12px;">{body_html}</div></td></tr>'


def panel(inner_rows_html: str, accent: bool = False) -> str:
    rule = f"border-left:4px solid {GREEN};" if accent else ""
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(CARD)}'
            f'border-radius:{CARD_RADIUS}px;margin:0 0 14px;{rule}">{inner_rows_html}</table>')


def button(label: str, url: str, primary: bool = True) -> str:
    bg, fg, bd = (GREEN, ON_GREEN, GREEN) if primary else ("transparent", INK, INK)
    return (f'<a href="{esc(url)}" style="display:inline-block;background:{bg};background-color:{bg};color:{fg};'
            f'border:2px solid {bd};font-weight:800;font-size:14px;text-decoration:none;padding:11px 20px;'
            f'border-radius:999px;margin:6px 8px 6px 0;font-family:{FONT_STACK};">{esc(label)}</a>')


# v2.6.6 (1 Nov 2026, Amit picked options B, D, E and F for the welcome): website-style blocks.
#   steps:  [(when, text), ...]       numbered cards with green number circles (the website's 1-2-3 cards)
#   ticks:  [text, ...]               green-tick lines (the website's check list)
#   banner: {"text", "sub", "link": (label, url)}   a pink box, the website's news banner; a whole card of its own
#   quote:  {"text", "by", "img"}     a short line from a person, with their picture and name in green
def _steps(rows) -> str:
    out = []
    for i, (when, text) in enumerate(rows, 1):
        out.append(
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(CARD_DEEP)}border:1px solid {HAIRLINE};'
            f'border-radius:{PANEL_RADIUS}px;margin:{0 if i == 1 else 10}px 0 0;"><tr><td style="padding:14px 16px;">'
            f'<table role="presentation" cellpadding="0" cellspacing="0"><tr>'
            f'<td width="28" height="28" align="center" {_bg(GREEN)}width:28px;height:28px;border-radius:14px;color:{ON_GREEN};'
            f'font-size:14px;font-weight:900;font-family:{FONT_STACK};">{i}</td>'
            f'<td style="padding-left:10px;font-size:15px;font-weight:800;color:{GREEN};font-family:{FONT_STACK};">{esc(when)}</td></tr></table>'
            f'<div style="margin-top:6px;font-size:15px;line-height:1.55;color:{INK};font-family:{FONT_STACK};">{esc(text)}</div>'
            f'</td></tr></table>')
    return "".join(out)


def _ticks(items) -> str:
    rows = "".join(
        f'<tr><td valign="top" width="24" style="width:24px;padding:0 0 8px;color:{GREEN};font-size:16px;font-weight:900;'
        f'font-family:{FONT_STACK};">&#10003;</td><td style="padding:0 0 8px;font-size:15px;line-height:1.55;color:{INK};'
        f'font-family:{FONT_STACK};">{esc(t)}</td></tr>' for t in items)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'


def _banner(b: dict) -> str:
    link = (f' <a href="{esc(b["link"][1])}" style="color:#FFFFFF;font-weight:800;">{esc(b["link"][0])} &rarr;</a>'
            if b.get("link") else "")
    sub = f'<br><span style="font-weight:600;">{esc(b["sub"])}</span>' if b.get("sub") else ""
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(PINK)}border-radius:16px;margin:0 0 14px;">'
            f'<tr><td style="padding:16px 18px;font-size:15px;line-height:1.5;font-weight:800;color:#FFFFFF;font-family:{FONT_STACK};">'
            f'{esc(b["text"])}{sub}{link}</td></tr></table>')


def _quote(q: dict) -> str:
    img = (f'<td valign="top" width="52" style="width:52px;"><img src="{esc(q["img"])}" width="40" height="40" alt="" '
           f'style="display:block;width:40px;height:40px;border-radius:11px;border:2px solid {GREEN};"></td>') if q.get("img") else ""
    return panel(f'<tr><td style="padding:20px 24px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{img}'
                 f'<td style="font-size:15px;line-height:1.6;color:{INK};font-family:{FONT_STACK};">&ldquo;{esc(q["text"])}&rdquo;'
                 f'<div style="margin-top:6px;font-size:13px;font-weight:800;color:{GREEN};font-family:{FONT_STACK};">{esc(q["by"])}</div>'
                 f'</td></tr></table></td></tr>')


def _block_html(block: dict) -> str:
    if "banner" in block:
        return _banner(block["banner"])
    if "quote" in block:
        return _quote(block["quote"])
    if "milestone" in block:
        inner = section(block.get("heading", ""), _block_body(block), block.get("status"))
        return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(GREEN_BG)}'
                f'border-radius:{CARD_RADIUS}px;margin:0 0 14px;border:2px solid {GREEN};">{inner}</table>')
    return panel(section(block.get("heading", ""), _block_body(block), block.get("status")), block.get("accent", False))


# ---------------------------------------------------------------- public API
# v2.8 (18 Nov 2026, Amit chose option A): the day's money is the headline of the member P&L email.
FIGURE_HEADER = True
FIGURE_SPLIT = True   # v2.13: figure sub/after/size and toned stats (see _figure_header)
FIGURE_TONES = {"up": GREEN, "down": "#FF7AC0", "flat": INK}   # a down day is a soft pink, never red


def _figure_header(eyebrow_text: str, fig: dict, mood: str | None) -> str:
    """fig = {"value": "\u2212£19.77", "tone": "up"|"down"|"flat", "label": "The robot today",
    "line": "A quieter day · rules held" (or segments, as for subtitle), "stats": [(label, value), ...] (two fit a phone)}."""
    colour = FIGURE_TONES.get(fig.get("tone") or "flat", INK)
    robot = (f'<td width="56" align="right" style="width:56px;vertical-align:top;"><img src="{esc(mood)}" width="56" height="56" alt="" '
             f'style="display:block;width:56px;height:56px;"></td>') if mood else ""
    top = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td style="vertical-align:top;">{eyebrow(eyebrow_text)}'
           f'<div style="font-size:14px;color:{MUTED};font-family:{FONT_STACK};">{esc(fig.get("label") or "The robot today")}</div></td>{robot}</tr></table>')
    size = int(fig.get("size") or 64)
    sub = fig.get("sub")
    big = (f'<div style="font-family:{HEAD_STACK};font-size:{size}px;font-weight:400;line-height:1;letter-spacing:.01em;color:{colour};'
           f'margin:6px 0 {4 if sub else 10}px;white-space:nowrap;">{esc(fig["value"])}</div>')
    if sub:
        st, stone = (sub, "up") if isinstance(sub, str) else (sub[0], sub[1] if len(sub) > 1 else "up")
        big += (f'<div style="font-size:18px;font-weight:800;color:{FIGURE_TONES.get(stone, INK)};font-family:{FONT_STACK};'
                f'margin:0 0 6px;">{esc(st)}</div>')
    line = f'<div style="font-size:17px;color:{INK};font-family:{FONT_STACK};">{_segments(fig.get("line") or "")}</div>' if fig.get("line") else ""
    stats = fig.get("stats") or []
    # v2.8.1 (Amit, 18 Nov 2026, option 2): the stats are two inset boxes in the body font, one-line labels, so a long label
    # can't wrap and push its figure out of line, and the day's change stays the only big number. v2.8.2 (19 Nov 2026,
    # his option 4, after pink read as too much): each box has a 2px green outline.
    n = len(stats)
    cells = "".join(
        f'<td width="{100 // n}%" style="width:{100 // n}%;padding:{"0 5px 0 0" if i == 0 else "0 0 0 5px" if i == n - 1 else "0 5px"};vertical-align:top;">'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(CARD_DEEP)}border-radius:{PANEL_RADIUS}px;border:2px solid {_stat_edge(st)};"><tr><td style="padding:12px 14px;">'
        f'{_stat_label(st)}'
        f'<div style="font-size:20px;font-weight:800;color:{INK};font-family:{FONT_STACK};margin-top:2px;white-space:nowrap;">{esc(st[1])}</div>'
        f'</td></tr></table></td>'
        for i, st in enumerate(stats))
    grid = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:18px 0 0;"><tr>{cells}</tr></table>'
            if cells else "")
    after = (f'<div style="margin-top:14px;font-size:15px;color:{INK};font-family:{FONT_STACK};">{_segments(fig["after"])}</div>'
             if fig.get("after") else "")
    return panel(f'<tr><td style="padding:22px 24px 24px;">{top}{big}{line}{grid}{after}</td></tr>')


SELL_EDGE = "#FF4D7A"   # the receipt's "Selling" pink, so the header box and the order list match
_STAT_EDGES = {"sell": SELL_EDGE, "buy": GREEN}


def _stat_edge(st) -> str:
    return _STAT_EDGES.get(st[2] if len(st) > 2 else "", GREEN)


def _stat_label(st) -> str:
    """v2.13: a toned box ("sell"/"buy") has its label in caps in the edge colour; a plain one keeps the muted label."""
    tone = st[2] if len(st) > 2 else ""
    if tone in _STAT_EDGES:
        return (f'<div style="font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:{_STAT_EDGES[tone]};'
                f'font-family:{FONT_STACK};white-space:nowrap;">{esc(st[0])}</div>')
    return f'<div style="font-size:12px;color:{MUTED};font-family:{FONT_STACK};white-space:nowrap;">{esc(st[0])}</div>'


def _render_core(title: str, eyebrow_text: str, subtitle: str, blocks: list[dict],
           cta: tuple[str, str] | None = None, footnote: str | None = None,
           brand: tuple | None = None,
           buttons: list[tuple] | None = None,
           mood: str | None = None,
           internal: bool = True,
           tone: str | None = None,
           badge: str | None = None,
           label: str | None = None,
           hero: dict | None = None,
           chip: str | None = None,
           chip_tone: str | None = None,
           accent: str | None = None,
           figure: dict | None = None) -> str:
    # v2.5: badge overrides the green pill's text (default "Internal"), e.g. "Stock Boom Hunter" on the engine's own emails.
    b = tuple(brand) if brand else ((eyebrow_text.strip()[:1] or "R").upper(), eyebrow_text, "")
    tile, word, suffix = b[0], b[1], b[2]
    if mood and len(b) > 3 and str(b[3]).endswith("sbh-robot.png") and mood.startswith(_E) and "/sbh/" not in mood and "/notice/" not in mood:
        mood = _to_tagged(mood).replace(_E, _E + "sbh/")
    logo = b[3] if len(b) > 3 else None
    suffix_html = ('' if word.endswith('.') else ' ') + '<span style="color:%s">%s</span>' % (PINK, esc(suffix)) if suffix else ""
    stacked = len(word + suffix) > 14   # v2.5.2 (Amit): a long name (Stock Boom Hunter) stays on ONE line, a touch smaller, never wrapping
    if label and not (len(b) > 4 and b[4] == "internal"):
        # v2.6.4: member emails with a label: logo top left, what the email is for top right, no wordmark.
        # v2.6.7 (Amit, 1 Nov 2026, option B): chip="Adventurous" puts the member's strategy between the logo and the
        # label, in a quiet outline chip.
        # v2.11 (Amit, 4 Dec 2026): chip_tone="pink" fills the chip in I.S.A. pink, so a practice account's email says
        # "Practice" at the top and can't be mistaken for real money.
        ring = (f'border:1.5px solid {PINK};background:{PINK};background-color:{PINK};' if chip_tone == "pink"
                else f'border:1.5px solid {HAIRLINE};')
        mid = (f'<td align="center" style="vertical-align:middle;text-align:center;padding:0 8px;"><span style="display:inline-block;'
               f'padding:5px 12px;border-radius:999px;{ring}color:{INK};font-size:11px;font-weight:800;'
               f'letter-spacing:.08em;text-transform:uppercase;font-family:{FONT_STACK};white-space:nowrap;">{esc(chip)}</span></td>') if chip else ""
        left = (f'<img src="{esc(logo)}" width="40" height="40" alt="{esc(word)}" style="display:block;width:40px;height:40px;border-radius:11px;border:2px solid {GREEN};">'
                if logo else f'<span style="font-family:{HEAD_STACK};font-size:22px;text-transform:uppercase;color:{INK};">{esc(word)}{suffix_html}</span>')
        brand_row = (
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;margin:0 0 16px;"><tr>'
            f'<td style="vertical-align:middle;">{left}</td>{mid}'
            f'<td align="right" style="vertical-align:middle;text-align:right;white-space:nowrap;"><span style="display:inline-block;padding:6px 12px;'
            f'border-radius:999px;background:{GREEN};background-color:{GREEN};color:{ON_GREEN};font-size:12px;font-weight:900;letter-spacing:.12em;'
            f'text-transform:uppercase;font-family:{FONT_STACK};white-space:nowrap;">{esc(label)}</span></td></tr></table>')
    elif len(b) > 4 and b[4] == "internal":
        # v2.6.1 (Amit, 24 Oct 2026): internal notices carry the project's logo top left and the INTERNAL NOTICE tag top
        # right; no wordmark (the logo, the sender and the eyebrow already say which project it is).
        # v2.7: the plain label from Amit's option A, in the notice colour.
        badge_html = (f'<span style="color:{accent or GREEN};font-size:11px;font-weight:700;letter-spacing:2.4px;text-transform:uppercase;'
                      f'font-family:{FONT_STACK};white-space:nowrap;">{esc(badge or "Internal notice")}</span>')
        left = (f'<img src="{esc(logo)}" width="40" height="40" alt="{esc(word)}" style="display:block;width:40px;height:40px;border-radius:11px;{"" if accent else f"border:2px solid {GREEN};"}">'
                if logo else
                f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td width="40" height="40" align="center" {_bg(GREEN)}width:40px;height:40px;'
                f'border-radius:11px;color:{ON_GREEN};font-weight:900;font-size:18px;font-family:{FONT_STACK};">{esc(tile or "R")}</td></tr></table>')
        brand_row = (
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;margin:0 0 16px;"><tr>'
            f'<td style="vertical-align:middle;">{left}</td>'
            f'<td align="right" style="vertical-align:middle;text-align:right;white-space:nowrap;">{badge_html}</td>'
            f'</tr></table>')
    else:
      brand_row = (
        # v2.5.1 (Amit, 23 Oct 2026): the green tag (Internal / Health / Setup check) sits at the right, lined up with the card's edge.
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;margin:0 0 16px;"><tr>'
        + (f'<td width="40" height="40" style="width:40px;height:40px;"><img src="{esc(logo)}" width="40" height="40" alt="" '
           f'style="display:block;width:40px;height:40px;border-radius:11px;border:2px solid {GREEN};"></td>' if logo else
           (f'<td width="34" height="34" align="center" {_bg(GREEN)}border-radius:9px;color:{ON_GREEN};font-weight:900;'
           f'font-size:16px;font-family:{FONT_STACK};">{esc(tile)}</td>' if tile else "")) +
        f'<td style="padding-left:{10 if (logo or tile) else 0}px;font-family:{HEAD_STACK};font-size:{18 if stacked else (26 if not (logo or tile) else 22)}px;letter-spacing:{"0" if stacked else ".02em"};text-transform:uppercase;'
        f'color:{INK};{"white-space:nowrap;" if stacked else ""}">{esc(word)}{suffix_html}</td>'
        + (f'<td align="right" width="1%" style="width:1%;padding-left:10px;vertical-align:middle;text-align:right;white-space:nowrap;"><span style="display:inline-block;padding:5px {10 if badge and len(badge) > 10 else 12}px;border-radius:999px;'
           f'background:{GREEN};background-color:{GREEN};color:{ON_GREEN};font-size:{11 if badge and len(badge) > 10 else 12}px;font-weight:900;letter-spacing:{".07em" if badge and len(badge) > 10 else ".14em"};'
           f'text-transform:uppercase;font-family:{FONT_STACK};{"white-space:nowrap;" if badge else ""}">{esc(badge or "Internal")}</span></td>' if (internal or badge) else "") +
        f'</tr></table>')
    mood_td = (f'<td width="96" align="right" style="width:96px;padding:14px 18px 14px 0;vertical-align:middle;">'
               f'<img src="{esc(mood)}" width="96" height="96" alt="" style="display:block;width:96px;height:96px;"></td>') if mood else ""
    if figure and not hero:
        header = _figure_header(eyebrow_text, figure, mood)
    elif hero:
        # v2.6.6 (1 Nov 2026, Amit chose "layout 2b" for the welcome): a centred, website-style header. The robot sits
        # above the eyebrow, the title can end in a pink accent on its own line (the site's two-tone headline), and
        # an optional button sits inside the card. hero = {"accent": "the list", "button": (label, url)}.
        acc = f'<br><span style="color:{PINK}">{esc(hero["accent"])}</span>' if hero.get("accent") else ""
        img = (f'<img src="{esc(mood)}" width="110" height="110" alt="" style="display:block;width:110px;height:110px;margin:0 auto;">'
               if mood else "")
        hb = button(*hero["button"]) if hero.get("button") else ""
        header = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {_bg(CARD)}border-radius:22px;margin:0 0 14px;">'
                  f'<tr><td align="center" style="padding:24px 22px 22px;text-align:center;">{img}'
                  f'<div style="color:{PINK};font-size:13px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin:10px 0 6px;'
                  f'font-family:{FONT_STACK};">{esc(eyebrow_text)}</div>'
                  f'<div style="font-family:{HEAD_STACK};font-size:34px;font-weight:400;letter-spacing:.01em;text-transform:uppercase;'
                  f'line-height:1.04;color:{INK};">{esc(title)}{acc}</div>'
                  f'<div style="font-size:15px;color:{MUTED};margin:10px 0 14px;font-family:{FONT_STACK};">{_segments(subtitle)}</div>'
                  f'{hb}</td></tr></table>')
    else:
      header = panel(
        f'<tr><td style="padding:24px 26px;">{eyebrow(eyebrow_text, accent) if accent else eyebrow(eyebrow_text)}'
        f'<div style="font-family:{HEAD_STACK};font-size:32px;font-weight:400;letter-spacing:.01em;text-transform:uppercase;'
        f'line-height:1.08;color:{INK};margin:0 0 8px;">{esc(title)}</div>'
        f'<div style="font-size:14px;color:{MUTED};font-family:{FONT_STACK};">{_segments(subtitle)}</div></td>{mood_td}</tr>')
      if accent:   # v2.7: Amit's option A, the outline on the top card
          header = header.replace("margin:0 0 14px;", f"margin:0 0 14px;border:2px solid {accent};", 1)
    cards = "".join(_block_html(b) for b in blocks)
    btns = (f'<div style="margin:4px 0 6px;">' + "".join(button(*b) for b in buttons) + "</div>") if buttons else ""
    foot = []
    if footnote:
        foot.append(f'<div style="font-size:12px;line-height:1.6;color:{MUTED};margin:0 0 8px;font-family:{FONT_STACK};">{esc(footnote)}</div>')
    if cta:
        label, url = cta
        foot.append(f'<a href="{esc(url)}" style="font-size:13px;font-weight:700;color:{GREEN};font-family:{FONT_STACK};">{esc(label)} &rarr;</a>')
    footer = f'<div style="padding:16px 6px 0;">{"".join(foot)}</div>' if foot else ""
    body = brand_row + header + cards + btns + footer
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="color-scheme" content="light only">\n'
        '<meta name="supported-color-schemes" content="light only">\n'
        '<style>:root{color-scheme:light only;supported-color-schemes:light only}'
        f'@media (prefers-color-scheme: dark){{body,.mri-page{{background:{PAGE} !important;background-color:{PAGE} !important}}}}'
        '@media only screen and (max-width:480px){.mri-pad{padding:16px 10px !important}}</style>\n'
        f'<title>{esc(title)}</title>\n</head>\n'
        f'<body {_bg(PAGE)}margin:0;padding:0;font-family:{FONT_STACK};">\n'
        f'<table role="presentation" class="mri-page" width="100%" cellpadding="0" cellspacing="0" {_bg(PAGE)}">'
        f'<tr><td align="center" class="mri-pad" style="padding:28px 16px;">\n'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;">\n'
        f'<tr><td>{body}</td></tr>\n</table>\n</td></tr></table>\n</body>\n</html>\n')


# v2.6 (24 Oct 2026, Amit): solid tags that read on any dark card, and a numbered "items" block for internal notices.
SOLID_TAGS = {"amber": ("#FFC94D", "#2A1A00"), "red": ("#FF4D7A", "#FFFFFF"), "green": ("#00E87A", "#0A0A0D"), "muted": ("#3A3A44", "#E6E3EC")}


def solid_tag(label: str, kind: str = "amber") -> str:
    bg, fg = SOLID_TAGS.get(kind, SOLID_TAGS["muted"])
    return (f'<span style="display:inline-block;padding:4px 10px;border-radius:999px;font-size:10.5px;font-weight:900;letter-spacing:.08em;'
            f'text-transform:uppercase;color:{fg};background:{bg};background-color:{bg};font-family:{FONT_STACK};white-space:nowrap;">{esc(label)}</span>')


def _items(rows, hide: str = "") -> str:
    """v2.6: numbered rows, each (tag_label, tag_kind, title, note, link_or_None); the tag sits in its own right-hand
    column (1% wide, so every tag lines up on the card's right edge), the link under the note."""
    out = []
    for i, row in enumerate(rows, 1):
        label, kind, title, note = row[0], row[1], row[2], row[3]
        link = row[4] if len(row) > 4 else None
        sep = f"border-top:1px solid {HAIRLINE};" if i > 1 else ""
        a = (f'<div style="margin-top:6px;"><a href="{esc(link[1])}" style="font-size:13.5px;font-weight:800;color:{GREEN};'
             f'text-decoration:none;font-family:{FONT_STACK};">{esc(link[0])} &rarr;</a></div>') if link else ""
        out.append(f'<tr><td valign="top" width="28" style="width:28px;padding:12px 6px 12px 0;{sep}font-family:{HEAD_STACK};font-size:20px;line-height:1.1;color:{MUTED};">{i}</td>'
                   f'<td valign="top" style="padding:12px 0;{sep}font-family:{FONT_STACK};">'
                   f'<div style="font-size:15px;font-weight:700;line-height:1.35;color:{INK};">{esc(title)}</div>'
                   + (f'<div style="margin-top:2px;font-size:13px;line-height:1.45;color:{MUTED};">{esc(note)}</div>' if note else "") + a + '</td>'
                   f'<td valign="top" align="right" width="1%" style="width:1%;padding:12px 0 12px 12px;{sep}white-space:nowrap;">{"" if hide and label.lower() == hide.lower() else solid_tag(label, kind)}</td></tr>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{"".join(out)}</table>'


# v2.6 / v2.6.1 (24 Oct 2026, Amit): every internal email (internal=True) for My Robot I.S.A., Last Man Standing,
# Stock Boom Hunter and the other ops repos uses a black scheme so it never looks like a member's email: near-black
# page, graphite cards, solid tags, the project's logo top left and an INTERNAL NOTICE tag top right. The email type the
# caller passed as `badge` (Health, Setup check ...) moves into the pink eyebrow line. Member mail (internal=False)
# is untouched.
LMS_LOGO = "https://myrobotisa.com/email/lms.png"
LMS_BRAND = ("L", "Last Man", "Standing", LMS_LOGO)
DTL_LOGO = "https://myrobotisa.com/email/dtl-robot.png"   # v2.6.2 (Amit, 24 Oct 2026: option C, the lab flask)
DTL_BRAND = ("D", "Day Trade", "Lab", DTL_LOGO)
# v2.9 (21 Nov 2026, Amit: "Lets use Petrol for all internal emails for all repos") — internal mail moves off black, now that
# My Robot Trader's public site is the black theme. Only the background shades change (page, cards, insets, hairlines, the
# muted text and pill tints that sit on them, and text on solid green/notice colours, which takes the page colour as before).
# Everything else — notices, pink eyebrow, tags, robots, layout — is unchanged. Was: page #0A0A0D, card #17171D.
_INTERNAL = {"PAGE": "#0B2530", "CARD": "#143746", "CARD_DEEP": "#10303D", "HAIRLINE": "#24505F", "MUTED": "#B7CFD8",
             "ON_GREEN": "#0B2530", "MUTED_BG": "#1A4251", "GREEN_BG": "#12301F",
             "PILL_COLORS": {"green": ("#0B2530", "#00E87A"), "amber": ("#2A1A00", "#FFA63D"), "red": ("#FFFFFF", "#FF4D7A"), "muted": ("#E6E3EC", "#2E5C6C")},
             "SOLID_TAGS": {**SOLID_TAGS, "amber": ("#FFA63D", "#2A1A00"), "green": ("#00E87A", "#0B2530"), "muted": ("#2E5C6C", "#E6E3EC")}}   # v2.7: amber pills match the amber notice


# v2.7 (Amit, 4 Nov 2026): the six internal notices. Robots live at myrobotisa.com/email/notice/<project>-<notice>.png, the
# same art for every project with only the tag different. Change a colour here and in last-man-standing internal_email.ts.
NOTICES = {"gold": "#FFC94D",     # a win
           "red": "#FF4D7A",      # needs you now
           "amber": "#FFA63D",    # needs you soon
           "green": "#00E87A",    # all fine, no action
           "blue": "#4DB8FF",     # for information
           "violet": "#B388FF"}   # someone wrote in
_NOTICE_BY_TYPE = (("gold", ("prize",)), ("violet", ("feedback", "community", "support")), ("blue", ("pr digest", "merges")))


def notice_for(eyebrow_text="", badge=None, blocks=()):
    """The notice for an email that didn't name one: its type first, then the worst status pill on its cards."""
    words = f"{badge or ''} {eyebrow_text or ''}".lower()
    for name, types in _NOTICE_BY_TYPE:
        if any(t in words for t in types):
            return name
    kinds = {b["status"][1] for b in blocks or () if isinstance(b, dict) and isinstance(b.get("status"), (tuple, list)) and len(b["status"]) > 1}
    for kind in ("red", "amber", "green"):
        if kind in kinds:
            return kind
    return "blue"


def notice_robot(notice, project=None):
    return f"{_E}notice/{ {'sbh': 'sbh', 'lms': 'lms', 'dtl': 'dtl'}.get(project, 'isa') }-{notice}.png"


def _project_of(brand, eyebrow_text):
    """'sbh' | 'mri' | 'lms' | 'dtl' | None, from the brand tuple or, failing that, the eyebrow ("Last Man Standing · Autofix")."""
    b = tuple(brand) if brand else ()
    words = (" ".join(str(x) for x in b[1:3]) + " " + (eyebrow_text or "")).lower()
    logo = str(b[3]) if len(b) > 3 and b[3] else ""
    if logo.endswith("sbh-robot.png") or "stock boom" in words:
        return "sbh"
    if logo == MRI_LOGO or "my robot" in words or "i.s.a" in words:
        return "mri"
    if logo == LMS_LOGO or "last man" in words:
        return "lms"
    if logo == DTL_LOGO or "day trade" in words or "day-trade" in words:
        return "dtl"
    return None


def render(title, eyebrow_text, subtitle, blocks, cta=None, footnote=None, brand=None, buttons=None, mood=None,
           internal=True, tone=None, badge=None, scheme=None, label=None, hero=None, chip=None, notice=None, figure=None,
           chip_tone=None):
    # v2.6.3 (Amit, 24 Oct 2026: "the robot graphic is part of the brand and should be written into the theme"):
    # every email carries a robot. A caller that names no mood gets the up robot on an up day, otherwise the calm one;
    # the project tag (I.S.A., S.B.H., L.M.S., D.T.L.) is swapped in below as before. mood=False opts out explicitly.
    if mood is None:
        mood = MOODS["up"] if tone == "up" else MOODS["calm"]
    elif mood is False:
        mood = None
    if scheme is None:
        scheme = "internal" if internal else "night"
    if scheme != "internal":
        return _render_core(title, eyebrow_text, subtitle, blocks, cta=cta, footnote=footnote, brand=brand, buttons=buttons,
                            mood=mood, internal=internal, tone=tone, badge=badge, label=label, hero=hero, chip=chip, chip_tone=chip_tone,
                            figure=figure)
    proj = _project_of(brand, eyebrow_text)
    # v2.7: the notice decides the colours and the robot, whatever the caller asked for, so internal mail can't drift.
    notice = notice or notice_for(eyebrow_text, badge, blocks)
    accent = NOTICES[notice]
    base = {"sbh": SBH_BRAND, "mri": MRI_BRAND, "lms": LMS_BRAND, "dtl": DTL_BRAND}.get(proj) or tuple(brand or ((eyebrow_text.strip()[:1] or "R").upper(), eyebrow_text, ""))
    logo = base[3] if len(base) > 3 else None
    if proj == "sbh" and mood and mood.startswith(_E) and "/sbh/" not in mood:
        mood = _to_tagged(mood).replace(_E, _E + "sbh/")
    if proj in ("lms", "dtl") and mood and mood.startswith(_E) and f"/{proj}/" not in mood:
        mood = _to_tagged(mood).replace(_E + "sbh/", _E).replace(_E, _E + proj + "/")   # the same robots with an L.M.S. / D.T.L. tag
    mood = notice_robot(notice, proj)
    if badge and badge.lower() not in ("internal", "internal notice") and not eyebrow_text.lower().startswith(badge.lower()):
        eyebrow_text = f"{badge} · {eyebrow_text}"
    if not logo and proj is None and brand and brand[1] and str(brand[1]).lower() not in eyebrow_text.lower():
        eyebrow_text = f"{brand[1]} · {eyebrow_text}"   # a project without a logo is named in the eyebrow instead
    ibrand = (base[0], base[1], base[2] if len(base) > 2 else "", logo, "internal")
    g = globals(); saved = {k: g[k] for k in _INTERNAL}
    try:
        g.update(_INTERNAL)
        html = _render_core(title, eyebrow_text, subtitle, blocks, cta=cta, footnote=footnote, brand=ibrand, buttons=buttons,
                            mood=mood, internal=True, tone=tone, badge="Internal notice", accent=accent)
    finally:
        g.update(saved)
    # v2.6.1: stop iOS Mail turning times, amounts and domains into blue underlined links.
    html = html.replace('<meta name="supported-color-schemes" content="light only">\n',
                        '<meta name="supported-color-schemes" content="light only">\n'
                        '<meta name="format-detection" content="telephone=no,date=no,address=no,email=no,url=no">\n', 1)
    # v2.6.8 (Amit, 2 Nov 2026: "email is stretched ... Gmail adds the white border ... fill in with black"): a long
    # unbroken word in a heading (CLAUDE_CODE_OAUTH_TOKEN) pushed a 375px phone layout to 691px, so the iPhone Gmail app
    # shrank the whole email to fit. Headings may now break mid-word. Keep `light only`: declaring dark, or nothing, makes
    # the iPhone Gmail app invert the black page to white (tested on Amit's phone, 2 Nov 2026). Member mail is untouched.
    # The iPhone Gmail app also leaves a light strip down each side of the message: a black outline paints over it. The
    # strips above and below the message are Gmail's own and can't be reached (Test D on Amit's phone, 2 Nov 2026).
    html = html.replace("font-family:Impact,", "word-break:break-word;overflow-wrap:anywhere;font-family:Impact,")
    html = html.replace(f"border-left:4px solid {GREEN};", "")   # v2.7: only the top card has an outline
    # v2.7: main buttons take the notice colour, as Last Man Standing's do (Amit, 4 Nov 2026: "consistent to all internal emails").
    html = html.replace(f"background:{GREEN};background-color:{GREEN};color:{_INTERNAL['ON_GREEN']};border:2px solid {GREEN};",
                        f"background:{accent};background-color:{accent};color:{_INTERNAL['ON_GREEN']};border:2px solid {accent};")
    page_bg = _INTERNAL["PAGE"]
    html = html.replace(f'class="mri-page" width="100%" cellpadding="0" cellspacing="0" bgcolor="{page_bg}" style="',
                        f'class="mri-page" width="100%" cellpadding="0" cellspacing="0" bgcolor="{page_bg}" style="'
                        f'box-shadow:0 0 0 20px {page_bg};outline:20px solid {page_bg};', 1)
    html = html.replace("<style>", "<style>a[x-apple-data-detectors]{color:inherit !important;text-decoration:none !important;"
                        "font-size:inherit !important;font-family:inherit !important;font-weight:inherit !important;line-height:inherit !important}", 1)
    return html


def subject(project: str, type_: str, detail: str, internal: bool = True) -> str:
    """'(Internal) [Project · Type] detail' — pass internal=False only for mail to members or customers."""
    return f"{'(Internal) ' if internal else ''}[{project} · {type_}] {detail}"


# ---------------------------------------------------------------- demo/CLI
def _demo_member() -> str:
    return render(
        title="+£12.00 today",
        eyebrow_text="Your robot · Thursday 22 October",
        subtitle=["£5,260.00 in your ISA · ", ("up £260.00 since you started", "gain"), " (example figures)"],
        tone="up",
        brand=MRI_BRAND,
        mood=mood_for(12.0),
        internal=False,
        blocks=[
            {"heading": "Does it need you?", "status": ("Nothing to do", "green"), "accent": True,
             "prose": ["Nothing today. Next plan: Sunday at 7pm, to approve by 2pm Monday."]},
            {"heading": "Your week so far", "status": ("3 up days", "green"),
             "days": [("Mon", 8.40), ("Tue", -3.10), ("Wed", 15.75), ("Thu", 12.00), ("Fri", None)],
             "prose": [["This week: ", ("+£33.05", "gain"), ". Small steps, every one by the rules."]]},
            {"heading": "What it's holding", "kv": [("Steady funds (core)", "4 funds"), ("Bolder slice (satellite)", "2 shares"),
                                                    ("Cash not invested", "£124.50")],
             "more": {"summary": "Show what's in each", "items": [
                 "Steady funds: Fund A · world, Fund B · world, Fund D · bonds, Fund E · gold",
                 "Bolder slice: Stock E · storage, Stock F · power", "Names are made up for this example."]}},
            {"heading": "Is anything wrong?", "status": ("All good", "green"),
             "prose": ["All checks passed: broker connected, every order confirmed, 6 safety stops checked."]},
            {"heading": "Room before the halt", "status": ("19.2%", "muted"),
             "prose": ["The robot stops itself if your pot falls below £4,250. You're £1,010 above that."]},
        ],
        buttons=[("Open my app", "https://example.com", True)],
        footnote="Core = the steady funds. Satellite = the small, bolder slice. Software and a course, not financial advice; capital at risk.",
    )


def _demo_owner() -> str:
    return render(
        title="2 things need you",
        eyebrow_text="Stock Boom Hunter · Health",
        subtitle=f"Daily digest · {london()}",
        brand=SBH_BRAND,
        blocks=[
            {"heading": "Needs you", "status": ("2", "amber"), "accent": True,
             "table": {"headers": ["What", "Why", "Do"], "rows": [
                 ["Merge PR #298", "Changes a money setting, so auto-merge held it", "Review on GitHub"],
                 ["Answer a member", "Pressed 'I still need help' at 21:31 BST", "Reply from hello@"]]}},
            {"heading": "Robot, today", "status": ("Fine", "green"),
             "pills": [("P&L sent", "green"), ("4 PRs merged", "green"), ("Crons on time", "green"), ("Minutes 3,512", "amber")]},
        ],
        cta=("Open the hub", "https://github.com/amitbharatpatel7-hue/stock-boom-hunter"),
        footnote="Internal. Only what needs you is above the line; everything else is one row of facts.",
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--demo", action="store_true", help="write sample emails")
    args = ap.parse_args()
    if not args.demo:
        ap.print_help(); return
    Path("lms_email_demo_member.html").write_text(_demo_member())
    Path("lms_email_demo_owner.html").write_text(_demo_owner())
    print("wrote lms_email_demo_member.html, lms_email_demo_owner.html")


if __name__ == "__main__":
    main()
