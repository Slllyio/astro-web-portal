"""
The single definition of the six comparison stats.

Every stat shown in the report -- the radar chart, the stat grid, and the chart
comparison -- comes from this module. That matters most for the comparison: the
user's chart and every reference chart are put through the same function, so the
two sides are like for like. It also keeps the radar chart and the stat grid from
disagreeing, which they previously did, because only one of the two duplicated
copies of this formula applied the yoga bonuses.

Nothing here is hand-authored. Every number traces back to planetary strength and
yogas computed from a real chart by the analyzer.
"""

from typing import Any, Dict, List

STAT_NAMES = ("willpower", "intellect", "intuition", "leadership", "wealth_iq", "empathy")

NAKSHATRA_NAMES = {
    1: "Ashwini", 2: "Bharani", 3: "Krittika", 4: "Rohini", 5: "Mrigashira",
    6: "Ardra", 7: "Punarvasu", 8: "Pushya", 9: "Ashlesha", 10: "Magha",
    11: "Purva Phalguni", 12: "Uttara Phalguni", 13: "Hasta", 14: "Chitra",
    15: "Swati", 16: "Vishakha", 17: "Anuradha", 18: "Jyeshtha", 19: "Mula",
    20: "Purva Ashadha", 21: "Uttara Ashadha", 22: "Shravana", 23: "Dhanishta",
    24: "Shatabhisha", 25: "Purva Bhadrapada", 26: "Uttara Bhadrapada", 27: "Revati"
}


def _planet_strength(planetary_strength: Dict[str, Any], planet: str, default: int = 50) -> int:
    val = planetary_strength.get(planet, default)
    if isinstance(val, str):
        try:
            val = float(val)
        except (TypeError, ValueError):
            val = default
    return min(98, max(20, int(val)))


def compute_stats(planetary_strength: Dict[str, Any], yogas: List[Any] = None) -> Dict[str, int]:
    """
    Derive the six stats from planetary strength, with yoga bonuses applied.

    planetary_strength is the analyzer's simplified Shad Bala (0-100 per planet).
    """
    sun = _planet_strength(planetary_strength, "Sun")
    moon = _planet_strength(planetary_strength, "Moon")
    mars = _planet_strength(planetary_strength, "Mars")
    mercury = _planet_strength(planetary_strength, "Mercury")
    jupiter = _planet_strength(planetary_strength, "Jupiter")
    venus = _planet_strength(planetary_strength, "Venus")
    saturn = _planet_strength(planetary_strength, "Saturn")

    stats = {
        "willpower": int((sun + mars) / 2),
        "intellect": int((mercury + jupiter) / 2),
        "intuition": int((moon + saturn) / 2),   # Moon + Saturn = deep intuition
        "leadership": int((sun + saturn) / 2),
        "wealth_iq": int((jupiter + venus) / 2),
        "empathy": int((venus + moon) / 2),
    }

    for name in yoga_names(yogas or []):
        if "Raj" in name or "Raja" in name:
            stats["leadership"] += 12
        if "Dhan" in name or "Wealth" in name:
            stats["wealth_iq"] += 12
        if "Budh" in name or "Mercury" in name:
            stats["intellect"] += 10

    return {key: min(98, value) for key, value in stats.items()}


def yoga_names(yogas: List[Any]) -> List[str]:
    """Yoga names, whether the analyzer handed back dicts or bare strings."""
    names = []
    for yoga in yogas or []:
        names.append(yoga.get("name", "") if isinstance(yoga, dict) else str(yoga))
    return names


def moon_nakshatra_name(narrative_data: Dict[str, Any]) -> str:
    """
    The Moon's nakshatra name.

    Prefers the id the analyzer records from the reference chart. The fallback
    parses the identity lines, which only mention the Moon when its nakshatra is
    the same across every sampled chart -- often untrue, since the Moon changes
    nakshatra roughly daily.
    """
    nak_id = narrative_data.get("moon_nakshatra_id")
    if isinstance(nak_id, int) and nak_id in NAKSHATRA_NAMES:
        return NAKSHATRA_NAMES[nak_id]

    for entry in narrative_data.get("universal_identity", []) or []:
        if "Moon in " in entry:
            tail = entry.split("Moon in ", 1)[1]
            # Lines read "**Moon in Rohini (The Creator)** - ..." so strip the
            # bold marker and the parenthetical epithet to leave the bare name.
            name = tail.split("**")[0].split(" (")[0].strip()
            if name in NAKSHATRA_NAMES.values():
                return name
            break

    return "Ashwini"


def compute_chart_profile(narrative_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    The full comparison profile for one analysed chart: stats, dominant element,
    Moon nakshatra and yogas. Used for the user and for every reference chart.
    """
    yogas = narrative_data.get("yogas", [])
    return {
        "stats": compute_stats(narrative_data.get("planetary_strength", {}), yogas),
        "element": narrative_data.get("elemental_analysis", {}).get("dominant", "Ether"),
        "moon_nakshatra": moon_nakshatra_name(narrative_data),
        "yoga_names": yoga_names(yogas),
    }
