"""
Sourced birth records for the public figures used by the chart comparison.

Every field here is traceable to the cited public source. Nothing in this file is
estimated, reconstructed, or characterised -- the records carry birth date, birth
place and coordinates, and that is all. Personality attributes are never stored
here: they are computed from the chart by the same code that computes the user's.

BIRTH TIME
----------
None of these records carries a birth time, and `birth_time` is None throughout.

Reliable birth times for public figures live in Astro-Databank (astro.com), rated
on the Rodden scale, where "AA" means the time is backed by a birth certificate.
That database -- and its mirrors -- could not be reached when this dataset was
compiled. An unsourced birth time is exactly the kind of invented data this module
exists to remove, so none was written down.

Records with no birth time are swept across the full local day of birth: 24 hourly
charts at the real birth coordinates, aggregated. This is the same treatment the
app already gives the user, whose birth time it also does not collect, so the two
sides of the comparison are computed alike.

If a birth time is later sourced, fill in `birth_time` and `birth_time_source`
together and the engine will use that exact moment instead of sweeping. Never set
one without the other.

TIMEZONE
--------
`tz_name` is an IANA zone, resolved through `zoneinfo` so that historical offsets
apply rather than today's. This matters: Calcutta in 1861 was +5:53:20 (local mean
time), not +5:30, and India ran on +6:30 during the Second World War, which is the
offset in force for the 1942 record below.

`tz_name` is None for births predating standard time in that country, where no
zone applies. Those use local mean time derived from the birth longitude, which is
what a clock in that town would actually have read.
"""

import datetime
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class BirthRecord:
    """One sourced birth record. Facts only -- no personality attributes."""

    name: str
    known_for: str          # factual public role, not a characterisation
    birth_date: datetime.date
    birth_place: str
    lat: float
    lon: float
    tz_name: Optional[str]  # IANA zone; None => local mean time from longitude
    source_url: str
    birth_time: Optional[datetime.time] = None
    birth_time_source: Optional[str] = None

    @property
    def has_birth_time(self) -> bool:
        return self.birth_time is not None

    def utc_offset(self, at: datetime.datetime) -> datetime.timedelta:
        """UTC offset in force at this place on this date."""
        if self.tz_name is None:
            # Pre-standard-time: local mean time is longitude / 15 degrees per hour.
            return datetime.timedelta(hours=self.lon / 15.0)
        from zoneinfo import ZoneInfo
        return at.replace(tzinfo=ZoneInfo(self.tz_name)).utcoffset()

    def to_utc(self, local_dt: datetime.datetime) -> datetime.datetime:
        """Convert a naive local datetime at this birth place to naive UTC."""
        return local_dt - self.utc_offset(local_dt)

    @property
    def location(self) -> dict:
        """Shape the engine's calculate_chart() expects."""
        return {"name": self.birth_place, "lat": self.lat, "lon": self.lon}


# Birth date and birth place: English Wikipedia, retrieved 2026-08-19.
# Coordinates: the Wikipedia article for the birth place itself.
BIRTH_RECORDS: List[BirthRecord] = [
    BirthRecord(
        name="Steve Jobs",
        known_for="Co-founder of Apple",
        birth_date=datetime.date(1955, 2, 24),
        birth_place="San Francisco, California, USA",
        lat=37.7749, lon=-122.4194,
        tz_name="America/Los_Angeles",
        source_url="https://en.wikipedia.org/wiki/Steve_Jobs",
    ),
    BirthRecord(
        name="Albert Einstein",
        known_for="Theoretical physicist",
        birth_date=datetime.date(1879, 3, 14),
        birth_place="Ulm, Kingdom of Wuerttemberg, German Empire",
        lat=48.39861, lon=9.99111,
        tz_name=None,  # Germany adopted standard time in 1893; 1879 is local mean time
        source_url="https://en.wikipedia.org/wiki/Albert_Einstein",
    ),
    BirthRecord(
        name="Nikola Tesla",
        known_for="Electrical engineer and inventor",
        birth_date=datetime.date(1856, 7, 10),
        birth_place="Smiljan, Austrian Empire (now Croatia)",
        lat=44.567, lon=15.317,
        tz_name=None,  # predates standard time in Austria-Hungary; local mean time
        source_url="https://en.wikipedia.org/wiki/Nikola_Tesla",
    ),
    BirthRecord(
        name="Rabindranath Tagore",
        known_for="Poet and Nobel laureate in Literature",
        birth_date=datetime.date(1861, 5, 7),
        birth_place="Calcutta, Bengal Presidency, British India",
        lat=22.5726, lon=88.3639,
        tz_name="Asia/Kolkata",  # resolves to Howrah Mean Time (+5:53:20) for 1861
        source_url="https://en.wikipedia.org/wiki/Rabindranath_Tagore",
    ),
    BirthRecord(
        name="Walt Disney",
        known_for="Animator and studio founder",
        birth_date=datetime.date(1901, 12, 5),
        birth_place="Chicago, Illinois, USA",
        lat=41.8781, lon=-87.6298,
        tz_name="America/Chicago",
        source_url="https://en.wikipedia.org/wiki/Walt_Disney",
    ),
    BirthRecord(
        name="Mother Teresa",
        known_for="Missionary and Nobel Peace Prize laureate",
        birth_date=datetime.date(1910, 8, 26),
        birth_place="Skopje, Ottoman Empire (now North Macedonia)",
        lat=41.99611, lon=21.43167,
        tz_name="Europe/Skopje",
        source_url="https://en.wikipedia.org/wiki/Mother_Teresa",
    ),
    BirthRecord(
        name="Warren Buffett",
        known_for="Investor and chairman of Berkshire Hathaway",
        birth_date=datetime.date(1930, 8, 30),
        birth_place="Omaha, Nebraska, USA",
        lat=41.2565, lon=-95.9345,
        tz_name="America/Chicago",
        source_url="https://en.wikipedia.org/wiki/Warren_Buffett",
    ),
    BirthRecord(
        name="A. P. J. Abdul Kalam",
        known_for="Aerospace scientist and 11th President of India",
        birth_date=datetime.date(1931, 10, 15),
        birth_place="Rameswaram, Madras Presidency, British India",
        lat=9.288, lon=79.313,
        tz_name="Asia/Kolkata",
        source_url="https://en.wikipedia.org/wiki/A._P._J._Abdul_Kalam",
    ),
    BirthRecord(
        name="14th Dalai Lama",
        known_for="Tibetan Buddhist leader and Nobel Peace Prize laureate",
        birth_date=datetime.date(1935, 7, 6),
        birth_place="Taktser, Amdo (Qinghai, China)",
        lat=36.378083, lon=101.865889,
        tz_name="Asia/Shanghai",
        source_url="https://en.wikipedia.org/wiki/14th_Dalai_Lama",
    ),
    BirthRecord(
        name="Ratan Tata",
        known_for="Industrialist and former chairman of Tata Sons",
        birth_date=datetime.date(1937, 12, 28),
        birth_place="Bombay, British India (now Mumbai)",
        lat=19.0760, lon=72.8777,
        tz_name="Asia/Kolkata",
        source_url="https://en.wikipedia.org/wiki/Ratan_Tata",
    ),
    BirthRecord(
        name="Amitabh Bachchan",
        known_for="Actor",
        birth_date=datetime.date(1942, 10, 11),
        birth_place="Allahabad, United Provinces, British India (now Prayagraj)",
        lat=25.43583, lon=81.84639,
        tz_name="Asia/Kolkata",  # +6:30 in 1942 under wartime time; zoneinfo applies it
        source_url="https://en.wikipedia.org/wiki/Amitabh_Bachchan",
    ),
    BirthRecord(
        name="Oprah Winfrey",
        known_for="Broadcaster and producer",
        birth_date=datetime.date(1954, 1, 29),
        birth_place="Kosciusko, Mississippi, USA",
        lat=33.05806, lon=-89.58833,
        tz_name="America/Chicago",
        source_url="https://en.wikipedia.org/wiki/Oprah_Winfrey",
    ),
    BirthRecord(
        name="Elon Musk",
        known_for="Business executive",
        birth_date=datetime.date(1971, 6, 28),
        birth_place="Pretoria, South Africa",
        lat=-25.7479, lon=28.2293,
        tz_name="Africa/Johannesburg",
        source_url="https://en.wikipedia.org/wiki/Elon_Musk",
    ),
    BirthRecord(
        name="Beyonce",
        known_for="Singer and songwriter",
        birth_date=datetime.date(1981, 9, 4),
        birth_place="Houston, Texas, USA",
        lat=29.7604, lon=-95.3698,
        tz_name="America/Chicago",
        source_url="https://en.wikipedia.org/wiki/Beyonc%C3%A9",
    ),
    BirthRecord(
        name="Virat Kohli",
        known_for="Cricketer",
        birth_date=datetime.date(1988, 11, 5),
        birth_place="New Delhi, India",
        lat=28.6139, lon=77.2090,
        tz_name="Asia/Kolkata",
        source_url="https://en.wikipedia.org/wiki/Virat_Kohli",
    ),
]
