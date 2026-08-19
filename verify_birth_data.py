"""
Checks on the reference birth data and the profiles computed from it.

    python verify_birth_data.py

These guard the property that makes the chart comparison defensible: every number
shown about a real person is computed from that person's sourced birth data, and
nothing about them is hand-authored.
"""

import datetime
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "astro_probability_engine"))

from astrology.birth_data import BIRTH_RECORDS  # noqa: E402
from engine.stats import STAT_NAMES, compute_stats, moon_nakshatra_name  # noqa: E402
from engine.llm_engine import find_closest_chart, load_reference_profiles  # noqa: E402

PROFILES_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "astro_probability_engine", "data", "celebrity_profiles.json",
)

checks_run = 0


def check(condition, message):
    global checks_run
    checks_run += 1
    if not condition:
        raise AssertionError(message)


def test_every_record_is_sourced():
    for r in BIRTH_RECORDS:
        check(r.source_url.startswith("http"), f"{r.name}: no source URL")
        check(isinstance(r.birth_date, datetime.date), f"{r.name}: bad birth date")
        check(-90 <= r.lat <= 90, f"{r.name}: latitude out of range")
        check(-180 <= r.lon <= 180, f"{r.name}: longitude out of range")
        check(bool(r.birth_place), f"{r.name}: no birth place")


def test_birth_time_never_asserted_without_a_source():
    """A birth time with no citation is exactly the invented data this replaced."""
    for r in BIRTH_RECORDS:
        check(
            (r.birth_time is None) == (r.birth_time_source is None),
            f"{r.name}: birth_time and birth_time_source must be set together",
        )


def test_records_carry_no_hand_authored_attributes():
    """Birth records hold facts. Personality numbers come from the chart, not a table."""
    for r in BIRTH_RECORDS:
        for stat in STAT_NAMES:
            check(not hasattr(r, stat), f"{r.name}: hand-authored '{stat}' on a birth record")
        check(not hasattr(r, "element"), f"{r.name}: element must be computed, not stored")
        check(not hasattr(r, "nakshatra"), f"{r.name}: nakshatra must be computed, not stored")


def test_historical_timezones_apply():
    """zoneinfo must give the offset in force then, not today's."""
    def offset(name):
        r = next(x for x in BIRTH_RECORDS if x.name == name)
        return r.utc_offset(datetime.datetime.combine(r.birth_date, datetime.time(12, 0)))

    check(offset("Amitabh Bachchan") == datetime.timedelta(hours=6, minutes=30),
          "India ran on +6:30 in 1942; got a different offset")
    check(offset("Rabindranath Tagore") == datetime.timedelta(hours=5, minutes=53, seconds=20),
          "Calcutta ran on local mean time in 1861; got a different offset")
    check(offset("Virat Kohli") == datetime.timedelta(hours=5, minutes=30),
          "modern IST should be +5:30")


def test_profiles_are_generated_not_edited():
    """Re-derive each profile's stats from its recorded inputs."""
    payload = json.load(open(PROFILES_PATH))
    profiles = payload["profiles"]
    check(profiles, "no profiles built -- run scripts/build_celebrity_profiles.py")

    by_name = {r.name: r for r in BIRTH_RECORDS}
    for p in profiles:
        check(p["name"] in by_name, f"{p['name']}: profile has no birth record")
        record = by_name[p["name"]]
        check(p["birth_date"] == record.birth_date.isoformat(), f"{p['name']}: birth date drifted")
        check(p["birth_place"] == record.birth_place, f"{p['name']}: birth place drifted")
        check(p["source_url"] == record.source_url, f"{p['name']}: source URL drifted")

        recomputed = compute_stats(p["planetary_strength"], [{"name": n} for n in p["yogas"]])
        check(recomputed == p["stats"],
              f"{p['name']}: stats do not match their inputs -- edited by hand? "
              f"file={p['stats']} recomputed={recomputed}")


def test_untimed_charts_sweep_the_whole_day():
    for p in load_reference_profiles():
        if not p["birth_time_known"]:
            check(p["charts_sampled"] == 24,
                  f"{p['name']}: birth time unknown, so the day must be swept; "
                  f"got {p['charts_sampled']} charts")


def test_closest_chart_distance_is_real_and_non_negative():
    """
    Regression: the old formula squared the distance then subtracted a bonus
    larger than any real squared distance. That drove the total negative, and
    (-n) ** 0.5 is complex in Python, so int() raised and the whole insight fell
    back to boilerplate. With real profiles the stats cluster tightly, which is
    precisely when it triggers.
    """
    profiles = load_reference_profiles()
    check(profiles, "no profiles to match against")

    for element in ["Fire", "Earth", "Air", "Water", "Ether"]:
        # Stats identical to a real profile: the worst case for the old formula.
        for p in profiles:
            match = find_closest_chart(p["stats"], element)
            check(match is not None, f"no match returned for {element}")
            check(isinstance(match["distance"], float), "distance must be a real number")
            check(match["distance"] >= 0, f"negative distance {match['distance']}")


def test_element_bonus_does_not_decide_every_match():
    """
    The bonus must stay smaller than the spread it competes with, or the stats
    become decorative and the comparison is really just 'same element'.
    """
    from engine.llm_engine import ELEMENT_MATCH_BONUS
    profiles = load_reference_profiles()
    spread = max(
        max(p["stats"][s] for p in profiles) - min(p["stats"][s] for p in profiles)
        for s in STAT_NAMES
    )
    check(ELEMENT_MATCH_BONUS < spread,
          f"element bonus {ELEMENT_MATCH_BONUS} >= stat spread {spread}: it would decide every match")


def test_moon_nakshatra_strips_the_epithet():
    """Identity lines read '**Moon in Rohini (The Creator)** - ...'."""
    parsed = moon_nakshatra_name({"universal_identity": ["**Moon in Rohini (The Creator)** - x"]})
    check(parsed == "Rohini", f"expected 'Rohini', got {parsed!r}")
    check(moon_nakshatra_name({"moon_nakshatra_id": 24}) == "Shatabhisha", "id lookup failed")


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
        print(f"  ok  {test.__name__}")
    print(f"\n{len(tests)} tests passed ({checks_run} checks).")


if __name__ == "__main__":
    main()
