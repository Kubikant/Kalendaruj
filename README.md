# Kalendaruj

## Build

```
pip install -r requirements.txt
python build.py
```

Output goes to `dist/`. Open `dist/index.html` directly

## Data

- `data/events.json` — public holidays, school holidays, other fixed dates
- `data/namedays.json` — Slovak name-days
- `data/moon_phases.json` — precomputed moon phase timestamps

Edit `build.py`'s `YEAR` constant to generate a different year.