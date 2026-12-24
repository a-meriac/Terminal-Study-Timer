#Settings, session history and stats

import json
import os
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

DEFAULTS = {"focus": 25, "short": 5, "long": 15, "rounds": 4}
MIN_LOGGED_SECONDS = 60

def data_dir():
    base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    path = Path(base) / "study-timer"
    path.mkdir(parents=True, exist_ok=True)
    return path

def load_settings():
    settings = dict(DEFAULTS)
    try:
        saved = json.loads((data_dir() / "settings.json").read_text())
        for key in DEFAULTS:
            if type(saved.get(key)) is int and saved[key] > 0:
                settings[key] = saved[key]
    except (OSError, ValueError, AttributeError):
        pass
    return settings

def save_settings(settings):
    (data_dir() / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")

def log_session(subject, start, seconds, completed):
    if seconds < MIN_LOGGED_SECONDS:
        return False
    row = {
        "start": start.isoformat(timespec="seconds"),
        "seconds": round(seconds),
        "subject": subject,
        "completed": completed,
    }
    with open(data_dir() / "sessions.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return True

def load_sessions():
    rows = []
    try:
        text = (data_dir() / "sessions.jsonl").read_text(encoding="utf-8")
    except OSError:
        return rows
    for line in text.splitlines():
        try:
            row = json.loads(line)
            rows.append({
                "day": datetime.fromisoformat(row["start"]).date(),
                "seconds": int(row["seconds"]),
                "subject": str(row["subject"]),
            })
        except (ValueError, KeyError, TypeError):
            continue
    return rows

def recent_subjects(rows):
    return list(dict.fromkeys(r["subject"] for r in reversed(rows)))

def match_subject(name, rows):
    name = " ".join(name.split())
    for known in recent_subjects(rows):
        if known.casefold() == name.casefold():
            return known
    return name[:1].upper() + name[1:]

def seconds_on(rows, day):
    return sum(r["seconds"] for r in rows if r["day"] == day)

def streak(rows, today=None):
    today = today or date.today()
    days = {r["day"] for r in rows}
    day = today if today in days else today - timedelta(days=1)
    count = 0
    while day in days:
        count += 1
        day -= timedelta(days=1)
    return count

def fmt(seconds):
    minutes = int(seconds) // 60
    return f"{minutes // 60}h {minutes % 60:02d}m" if minutes >= 60 else f"{minutes}m"

def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"

def stats_lines(rows, today=None):
    today = today or date.today()
    if not rows:
        return ["Nothing logged yet. Finish a focus session first."]
    week = [today - timedelta(days=n) for n in range(6, -1, -1)]
    totals = [seconds_on(rows, d) for d in week]
    lines = [
        f"Today      {fmt(totals[-1])}",
        f"7 days     {fmt(sum(totals))}",
        f"All time.  {fmt(sum(r['seconds'] for r in rows))}",
        f"Streak     {plural(streak(rows, today), 'day')}",
        "",
        "Last 7 days",
    ]
    lines += _bars([(d.strftime("%a"), t) for d, t in zip(week, totals)])
    subjects = defaultdict(int)
    for r in rows:
        if week[0] <= r["day"] <= today:
            subjects[r["subject"]] += r["seconds"]
    if subjects:
        lines += ["", "By subjects, last 7 days"]
        lines += _bars(sorted(subjects.items(), key =lambda kv: -kv[1]))
    return lines

def _bars(items, width=24):
    top = max(v for _, v in items) or 1
    pad = min(16, max(len(k) for k, _ in items))
    out = []
    for key, value in items:
        bar = "█" * (max(1, round(width * value / top)) if value else 0)
        out.append(f" {key[:pad]:<{pad}} {bar:<{width}} {fmt(value) if value else '-'}")
    return out