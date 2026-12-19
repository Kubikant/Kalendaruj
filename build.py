import json
import shutil
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from astral import Observer
from astral.sun import sun
from jinja2 import Environment, FileSystemLoader

YEAR = 2027
LANGUAGE = "HU"  # "SK" or "HU"
LATITUDE = 49.2231
LONGITUDE = 18.7394
TIMEZONE = ZoneInfo("Europe/Bratislava")

WEEKDAYS_SK = ["Pondelok", "Utorok", "Streda", "Štvrtok", "Piatok", "Sobota", "Nedeľa"]
MONTHS_SK = [
    "Január",
    "Február",
    "Marec",
    "Apríl",
    "Máj",
    "Jún",
    "Júl",
    "August",
    "September",
    "Október",
    "November",
    "December",
]

WEEKDAYS_HU = ["Hétfő", "Kedd", "Szerda", "Csütörtök", "Péntek", "Szombat", "Vasárnap"]
MONTHS_HU = [
    "Január",
    "Február",
    "Március",
    "Április",
    "Május",
    "Június",
    "Július",
    "Augusztus",
    "Szeptember",
    "Október",
    "November",
    "December",
]

WEEKDAYS = WEEKDAYS_HU if LANGUAGE == "HU" else WEEKDAYS_SK
MONTHS = MONTHS_HU if LANGUAGE == "HU" else MONTHS_SK

MOON_EMOJI = {0: "🌑", 1: "🌓", 2: "🌕", 3: "🌗"}

ROOT = Path(__file__).parent
DATA = ROOT / "data"
DIST = ROOT / "dist"

events_file = "eventsHU.json" if LANGUAGE == "HU" else "eventsSK.json"
namedays_file = "namedaysHU.json" if LANGUAGE == "HU" else "namedaysSK.json"

events = json.loads((DATA / events_file).read_text(encoding="utf-8"))
namedays = json.loads((DATA / namedays_file).read_text(encoding="utf-8"))
moon_phases = json.loads((DATA / "moon_phases.json").read_text(encoding="utf-8"))
observer = Observer(latitude=LATITUDE, longitude=LONGITUDE)


def day_key(d):
    return f"{d.day:02d}/{d.month:02d}"


def week_monday(d):
    return d - timedelta(days=d.weekday())


def week_sunday(d):
    return week_monday(d) + timedelta(days=6)


def year_label(d):
    monday, sunday = week_monday(d), week_sunday(d)
    if monday.year == sunday.year:
        return str(monday.year)
    return f"{str(monday.year)[2:]}/{sunday.year}"


def month_label(d):
    monday, sunday = week_monday(d), week_sunday(d)
    first, last = MONTHS[monday.month - 1], MONTHS[sunday.month - 1]
    return first if first == last else f"{first[:3]}/{last}"


def sun_times(d):
    times = sun(observer, date=d, tzinfo=TIMEZONE)
    return " ".join(times[part].strftime("%H:%M") for part in ("sunrise", "noon", "sunset"))


moon_by_date = {}
for entry in moon_phases:
    date_part, time_part = entry["Date"].split("T")
    moon_by_date[date_part] = f"{time_part[:5]} {MOON_EMOJI[entry['Phase']]}"


def moon_phase(d):
    return moon_by_date.get(d.isoformat(), "")


def in_range(d, range_key):
    start, end = range_key.split("-")
    parse = lambda s: date(2000, int(s.split("/")[1]), int(s.split("/")[0]))
    probe = date(2000, d.month, d.day)
    return parse(start) <= probe <= parse(end)


def holidays(d):
    for range_key, label in events["prazdniny"].items():
        if in_range(d, range_key):
            return label
    return ""


def build_day(d):
    key = day_key(d)
    return {
        "isoDate": d.isoformat(),
        "dayOfMonth": d.day,
        "yearLabel": year_label(d),
        "dayNumber": d.timetuple().tm_yday,
        "dayName": WEEKDAYS[d.weekday()],
        "month": month_label(d),
        "week": d.isocalendar().week,
        "sun": sun_times(d),
        "moonPhase": moon_phase(d),
        "nameDay": namedays.get(key, ""),
        "holidays": holidays(d),
        "statneSviatky": events["statneSviatky"].get(key, ""),
        "medzDni": events["medzDni"].get(key, ""),
        "slnovraty": events["slnovraty"].get(key, ""),
        "isWeekend": d.weekday() >= 5,
    }


def build_weeks():
    first_day = week_monday(date(YEAR, 1, 1)) - timedelta(days=7)
    last_day = week_sunday(date(YEAR, 12, 31)) + timedelta(days=7)

    all_days = []
    d = first_day
    while d <= last_day:
        all_days.append(build_day(d))
        d += timedelta(days=1)

    weeks = []
    for index in range(len(all_days) // 7):
        weeks.append({"page": index + 1, "days": all_days[index * 7 : index * 7 + 7]})
    return weeks


def build_sheets():
    pages = [None] + build_weeks()
    half = len(pages) // 2
    return [{"left": pages[i], "right": pages[i + half]} for i in range(half)]


def render():
    sheets = build_sheets()
    env = Environment(loader=FileSystemLoader(ROOT / "templates"))
    template = env.get_template("index.html")
    html = template.render(year=YEAR, sheets=sheets)

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    (DIST / "index.html").write_text(html, encoding="utf-8")

    shutil.copytree(ROOT / "static", DIST / "static")
    cname = ROOT / "CNAME"
    if cname.exists():
        shutil.copy(cname, DIST / "CNAME")


if __name__ == "__main__":
    render()
    print(f"Built {DIST / 'index.html'}")
