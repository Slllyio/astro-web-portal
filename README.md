# Astrological Probability Engine - Web Portal

## Overview
Web application that generates astrological reports based on date of birth.

## Tech Stack
- **Backend**: Flask (Python web framework)
- **PDF Generation**: WeasyPrint (Markdown → PDF)
- **Frontend**: HTML/CSS/JavaScript (vanilla)

## Project Structure
```
astro_web_portal/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Frontend interface
├── static/
│   ├── style.css         # Styling
│   └── script.js         # Client-side logic
└── reports/              # Generated PDF storage (temporary)
```

## Installation & Setup

### 1. Install Dependencies
```bash
pip install flask weasyprint python-dateutil
```

### 2. Run the Application
```bash
python app.py
```

### 3. Access Portal
Open browser: `http://localhost:5000`

## Reference chart comparison

The report ends by naming the public figure whose chart sits closest to the
user's across six stats. Both sides of that comparison are computed the same way.

**Birth data** lives in `astro_probability_engine/astrology/birth_data.py`. Each
record carries a birth date, birth place and coordinates, with a source URL. It
holds facts only -- no personality attributes, elements or nakshatras are stored
against a person, because those are computed from their chart.

**Birth times are not recorded.** Reliable birth times for public figures live in
Astro-Databank with Rodden ratings, which was unreachable when this dataset was
compiled, and an unsourced birth time would be invented data. Records with no
birth time are swept across all 24 hours of the local day of birth at the real
birth coordinates and aggregated -- the same treatment the app gives the user,
whose birth time it also does not collect. To add a sourced time later, set
`birth_time` and `birth_time_source` together and rebuild.

**Ephemeris range.** `de421.bsp` covers 1899-2053, so pre-1900 births (Einstein,
Tesla, Tagore) are skipped by the builder and listed under `skipped` in the
output. Shipping a wider ephemeris picks them up with no code change.

Rebuild the computed profiles after changing any birth record:

```bash
python scripts/build_celebrity_profiles.py   # writes data/celebrity_profiles.json
python verify_birth_data.py                  # checks nothing was hand-authored
```

`verify_birth_data.py` re-derives every profile's stats from its recorded inputs,
so a hand-edited number in the generated JSON fails the run.

## Features
- ✅ Date of Birth input with validation
- ✅ Real-time report generation
- ✅ PDF download
- ✅ Professional markdown → PDF conversion
- ✅ Loading indicators
- ✅ Chart comparison computed from sourced birth data
