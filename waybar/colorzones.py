#!/usr/bin/env python3
"""Office colour-zone schedule for waybar (custom/colorzones, return-type json).

Adapted from AsbjornOlling/plate-nixos home/colorzones.py.
The pill's background colour is set in style.css from the "class" field
(red / green / yellow / blue / free), so the bar text itself has no markup.

  colorzones.py        print one waybar JSON blob and exit
  colorzones.py popup  open a rofi popup listing today's zones
"""

import html
import json
import subprocess
import sys
from datetime import datetime, timedelta

# (start, zone, label): each zone starts at HH:MM local time and runs until
# the next one. Keep the zone names in sync with the classes in style.css.
SCHEDULE = [
    ("06:00", "green", "Green"),
    ("09:00", "blue", "Stand-Up"),
    ("09:15", "green", "Green"),
    ("10:00", "red", "Red"),
    ("12:30", "blue", "Lunch"),
    ("13:00", "green", "Green"),
    ("14:00", "yellow", "Yellow"),
    ("14:50", "blue", "Team break"),
    ("15:00", "red", "Red"),
    ("16:00", "yellow", "Yellow"),
    ("19:00", "green", "Green"),
    ("20:00", "yellow", "Yellow"),
    ("23:00", "free", "Done"),
]

# Only used for the rofi popup; matches the pill colours in style.css.
COLORS = {
    "red": "#B85154",
    "green": "#5E8F52",
    "yellow": "#C99A2E",
    "blue": "#4F7FA8",
    "free": "#808080",
}

WORKDAYS = range(0, 5)  # Mon-Fri; the module hides itself on weekends


def zones(now):
    """[(start, end, zone, label)] for today."""
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    starts = []
    for hhmm, zone, label in SCHEDULE:
        h, m = map(int, hhmm.split(":"))
        starts.append((day.replace(hour=h, minute=m), zone, label))
    ends = [s for s, _, _ in starts[1:]] + [day + timedelta(days=1)]
    return [(s, e, z, l) for (s, z, l), e in zip(starts, ends)]


def countdown(delta):
    mins = max(0, round(delta.total_seconds() / 60))
    if mins < 1:
        return "<1m"
    h, m = divmod(mins, 60)
    return f"{h}h {m:02d}m" if h else f"{m}m"


def current_index(now, zs):
    return next((i for i, (s, e, _, _) in enumerate(zs) if s <= now < e), None)


def waybar_output(now):
    if now.weekday() not in WORKDAYS:
        return json.dumps({"text": "", "class": "weekend"})

    zs = zones(now)
    idx = current_index(now, zs)

    if idx is None:  # before the first zone
        nxt = zs[0]
        text = f"Free · {nxt[3]} in {countdown(nxt[0] - now)}"
        zone = "free"
        summary = [f"Next: {nxt[3]} at {nxt[0]:%H:%M}"]
    else:
        _, end, zone, label = zs[idx]
        if zone == "free":  # last entry runs until midnight
            text = label
            summary = [f"Now: {label}"]
        else:
            text = f"{label} · {countdown(end - now)}"
            summary = [f"Now: {label} (until {end:%H:%M})"]
            if idx + 1 < len(zs):
                nxt = zs[idx + 1]
                summary.append(f"Next: {nxt[3]} at {nxt[0]:%H:%M}")

    # Same proportional font as the rest of the tooltip: times first so they
    # line up (digits are fixed-width), status marker at the end.
    lines = []
    for i, (s, e, _, label) in enumerate(zs):
        mark = "  ◂" if i == idx else "  ✓" if e <= now else ""
        lines.append(f"{s:%H:%M}–{e:%H:%M}   {label}{mark}")

    tooltip = html.escape("\n".join(summary + [""] + lines))
    return json.dumps({"text": text, "tooltip": tooltip, "class": zone})


def popup(now):
    zs = zones(now)
    idx = current_index(now, zs)
    rows = []
    for i, (s, e, zone, label) in enumerate(zs):
        mark, weight = "○", "normal"
        if i == idx:
            mark, weight = "▸", "bold"
        elif e <= now:
            mark = "✓"
        rows.append(
            f"<span foreground='{COLORS[zone]}' weight='{weight}'>"
            f"{mark} {html.escape(label):<9} {s:%H:%M}–{e:%H:%M}</span>"
        )
    subprocess.run(
        ["rofi", "-dmenu", "-i", "-markup-rows", "-p", "colorzones"],
        input="\n".join(rows),
        text=True,
        check=False,
    )


def main():
    now = datetime.now().astimezone()
    if sys.argv[1:2] == ["popup"]:
        popup(now)
    else:
        print(waybar_output(now))


if __name__ == "__main__":
    main()
