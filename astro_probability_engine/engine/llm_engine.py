import json
import math
import os
from typing import Any, Dict, List, Optional

from engine.stats import STAT_NAMES, compute_chart_profile

# Reference chart profiles, computed from sourced birth data by
# scripts/build_celebrity_profiles.py. The records and their citations live in
# astrology/birth_data.py. Nothing in that file is hand-authored: each profile's
# stats come out of the same engine and the same stat function as the user's.
_PROFILES_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "celebrity_profiles.json",
)

# How much a shared dominant element counts for, in the same units as the stat
# distance. Kept deliberately small: measured across the computed profiles the
# mean pairwise distance is about 14 and the maximum about 27, so a large bonus
# would decide every comparison on element alone and make the stats decorative.
ELEMENT_MATCH_BONUS = 6.0

_profiles_cache: Optional[List[Dict[str, Any]]] = None


def load_reference_profiles() -> List[Dict[str, Any]]:
    """Computed reference profiles, or an empty list if they have not been built."""
    global _profiles_cache
    if _profiles_cache is None:
        try:
            with open(_PROFILES_PATH) as fh:
                _profiles_cache = json.load(fh).get("profiles", [])
        except (OSError, ValueError):
            # No profiles built yet -- the comparison is skipped rather than faked.
            _profiles_cache = []
    return _profiles_cache


def find_closest_chart(user_stats: Dict[str, int], user_element: str) -> Optional[Dict[str, Any]]:
    """
    The reference chart nearest the user's, by Euclidean distance across the six
    stats, with a small bonus for sharing a dominant element.

    Returns None when no profiles are available. Distance is a plain Euclidean
    distance, not the squared value: the previous code squared it and then
    subtracted a bonus larger than any real squared distance, which drove the
    total negative, and a negative number raised to the power 0.5 is complex in
    Python -- int() then raised and the whole insight fell back to boilerplate.
    """
    best, best_distance = None, float("inf")

    for profile in load_reference_profiles():
        stats = profile.get("stats", {})
        if not stats:
            continue

        distance = math.sqrt(sum(
            (user_stats.get(name, 70) - stats.get(name, 70)) ** 2 for name in STAT_NAMES
        ))
        if profile.get("element") == user_element:
            distance = max(0.0, distance - ELEMENT_MATCH_BONUS)

        if distance < best_distance:
            best, best_distance = profile, distance

    if best is None:
        return None

    return dict(best, distance=round(best_distance, 1))


class LLMEngine:
    """
    Native AI Engine v4.0 - Deep Data-Driven Analysis
    Uses: Shad Bala, Yogas, Nakshatras, Dashas
    """
    
    # 27 Nakshatra Archetypes (The "Soul Code")
    NAKSHATRA_ARCHETYPES = {
        "Ashwini": ("The Healer", "Swift action and miraculous recovery"),
        "Bharani": ("The Bearer", "Transformation through intense experiences"),
        "Krittika": ("The Cutter", "Purification through fire and truth"),
        "Rohini": ("The Creator", "Fertility, beauty, and material abundance"),
        "Mrigashira": ("The Seeker", "Endless curiosity and the search for meaning"),
        "Ardra": ("The Storm", "Destruction that leads to renewal"),
        "Punarvasu": ("The Returner", "Renewal, restoration, and second chances"),
        "Pushya": ("The Nurturer", "Nourishment, teaching, and inner strength"),
        "Ashlesha": ("The Serpent", "Hidden power, mysticism, and transformation"),
        "Magha": ("The Throne", "Ancestral power and royal lineage"),
        "Purva Phalguni": ("The Artist", "Creativity, romance, and pleasure"),
        "Uttara Phalguni": ("The Patron", "Generosity, contracts, and partnerships"),
        "Hasta": ("The Craftsman", "Skill, dexterity, and manifestation"),
        "Chitra": ("The Architect", "Beauty, design, and structural perfection"),
        "Swati": ("The Wind", "Independence, flexibility, and trade"),
        "Vishakha": ("The Conqueror", "Focused ambition and triumph"),
        "Anuradha": ("The Devotee", "Friendship, devotion, and success abroad"),
        "Jyeshtha": ("The Elder", "Seniority, protection, and occult power"),
        "Mula": ("The Root", "Destruction of illusion, reaching the source"),
        "Purva Ashadha": ("The Invincible", "Unshakeable conviction and victory"),
        "Uttara Ashadha": ("The Universal", "Final victory through dharma"),
        "Shravana": ("The Listener", "Learning, connection, and fame"),
        "Dhanishta": ("The Drummer", "Wealth, music, and group harmony"),
        "Shatabhisha": ("The Healer", "Secrecy, healing, and aquatic energy"),
        "Purva Bhadrapada": ("The Scorcher", "Intensity, penance, and transformation"),
        "Uttara Bhadrapada": ("The Warrior", "Depth, wisdom, and cosmic protection"),
        "Revati": ("The Nurturer", "Safe travel, prosperity, and completion")
    }
    
    def __init__(self, api_key: str = None):
        self.client = None

    def generate_insight(self, narrative_data: Dict[str, Any]) -> str:
        try:
            # ============= 1. PROFILE THIS CHART =============
            # Same function that profiles every reference chart, so the user's
            # numbers and theirs mean the same thing.
            profile = compute_chart_profile(narrative_data)
            user_stats = profile["stats"]
            element = profile["element"]
            moon_nakshatra = profile["moon_nakshatra"]
            yoga_names = profile["yoga_names"]

            willpower = user_stats["willpower"]
            intellect = user_stats["intellect"]
            intuition = user_stats["intuition"]
            leadership = user_stats["leadership"]
            wealth_iq = user_stats["wealth_iq"]
            empathy = user_stats["empathy"]

            # Dasha
            dasha_periods = narrative_data.get("dasha_periods", [])
            current_dasha = dasha_periods[0] if dasha_periods else {"planet": "Unknown", "years": "N/A"}

            # ============= 4. NAKSHATRA ARCHETYPE =============
            archetype_data = self.NAKSHATRA_ARCHETYPES.get(moon_nakshatra, ("The Seeker", "Endless curiosity"))
            archetype_name = archetype_data[0]
            archetype_desc = archetype_data[1]
            
            # ============= 5. CLOSEST REFERENCE CHART =============
            # Compared against charts computed from sourced birth data, not from
            # hand-written personality scores. See astrology/birth_data.py.
            closest = find_closest_chart(user_stats, element)

            # ============= 6. DASHA-AWARE ADVICE =============
            dasha_planet = current_dasha.get("planet", "Unknown")
            dasha_advice_map = {
                "Sun": "Focus on leadership, recognition, and self-expression.",
                "Moon": "Nurture your emotional world. Home and family are key.",
                "Mars": "Channel your energy into action. Avoid conflicts.",
                "Mercury": "Communication and learning are highlighted. Network!",
                "Jupiter": "Expand, teach, and embrace spiritual growth.",
                "Venus": "Art, love, and luxury are favored. Enjoy beauty.",
                "Saturn": "Discipline, patience, and long-term goals are essential.",
                "Rahu": "Embrace the unconventional. Take calculated risks.",
                "Ketu": "Spiritual detachment and past-life insights emerge."
            }
            dasha_advice = dasha_advice_map.get(dasha_planet, "Trust the cosmic timing.")
            
            # ============= 7. STAT INFERENCES =============
            # Analyze top strengths and weakest area
            stat_analysis = [
                ("Willpower", willpower, "Drive, resilience, and the ability to push through obstacles."),
                ("Intellect", intellect, "Strategic thinking, learning speed, and problem-solving."),
                ("Intuition", intuition, "Inner knowing, spiritual insight, and reading situations."),
                ("Leadership", leadership, "Authority, command presence, and ability to inspire others."),
                ("Wealth IQ", wealth_iq, "Financial instinct, resource management, and abundance attraction."),
                ("Empathy", empathy, "Emotional intelligence, connection, and healing ability.")
            ]
            
            # Sort by score
            sorted_stats = sorted(stat_analysis, key=lambda x: x[1], reverse=True)
            top_stat = sorted_stats[0]
            second_stat = sorted_stats[1]
            weakest_stat = sorted_stats[-1]
            
            # Generate insights
            top_insight = f"<strong>{top_stat[0]}</strong> ({top_stat[1]}) is your superpower. {top_stat[2]}"
            second_insight = f"<strong>{second_stat[0]}</strong> ({second_stat[1]}) supports this as your secondary strength."
            
            # Weakness advice
            weakness_advice_map = {
                "Willpower": "Practice discipline and set small daily goals to build resilience.",
                "Intellect": "Engage in puzzles, reading, or learning new skills to sharpen your mind.",
                "Intuition": "Meditation and journaling can help develop your inner voice.",
                "Leadership": "Take on small leadership roles to build confidence gradually.",
                "Wealth IQ": "Study financial basics and track your spending to build awareness.",
                "Empathy": "Practice active listening and put yourself in others' shoes."
            }
            weak_insight = f"<strong>{weakest_stat[0]}</strong> ({weakest_stat[1]}) is your growth edge. {weakness_advice_map.get(weakest_stat[0], 'Focus here for development.')}"
            
            # Career Insight (based on top 2 stats)
            career_map = {
                ("Leadership", "Willpower"): "Executive roles, entrepreneurship, or military/sports leadership suit you best.",
                ("Intellect", "Leadership"): "Strategic consulting, tech leadership, or research management are ideal paths.",
                ("Wealth IQ", "Intellect"): "Finance, investment banking, or business strategy align with your strengths.",
                ("Empathy", "Intuition"): "Counseling, healthcare, or creative arts will fulfill you deeply.",
                ("Willpower", "Intellect"): "Engineering, law, or competitive fields match your drive and mind.",
                ("Intuition", "Empathy"): "Healing professions, spiritual guidance, or the arts resonate with your soul.",
                ("Leadership", "Empathy"): "HR leadership, coaching, or social entrepreneurship leverage your gifts.",
                ("Wealth IQ", "Leadership"): "Business ownership, real estate, or corporate finance are natural fits."
            }
            # Try to match top 2 stats
            stat_combo = (top_stat[0], second_stat[0])
            stat_combo_rev = (second_stat[0], top_stat[0])
            career_insight = career_map.get(stat_combo, career_map.get(stat_combo_rev, 
                f"Your unique combination of {top_stat[0]} and {second_stat[0]} opens diverse career paths. Trust your instincts."))
            
            # Relationship Insight (based on Empathy + Intuition balance)
            if empathy >= 80 and intuition >= 75:
                relationship_insight = "You form deep, soulful connections. Partners feel truly seen by you. Avoid absorbing others' emotions."
            elif leadership >= 80 and empathy < 60:
                relationship_insight = "You lead in relationships but may need to practice active listening. Balance giving direction with receiving."
            elif intellect >= 85:
                relationship_insight = "You connect through ideas and conversation. Ensure you also nurture emotional intimacy beyond the mental."
            elif willpower >= 85 and empathy >= 70:
                relationship_insight = "You're a protector and provider. Your strength inspires others, but remember to show vulnerability too."
            else:
                relationship_insight = "You seek balance and harmony in relationships. Your adaptability is your strength in love."
            
            # Blessings
            blessings = {
                "Fire": "Go forth and burn bright. Your passion is the light of the world.",
                "Earth": "Build your legacy with patience. You are the mountain.",
                "Air": "Let your ideas soar. Your mind is your wings.",
                "Water": "Flow with your intuition. Your depth is your strength.",
                "Ether": "Trust the unseen. You are guided by the stars."
            }
            blessing = blessings.get(element, blessings["Ether"])
            
            # Format Yoga list
            yoga_display = ", ".join(yoga_names[:3]) if yoga_names else "No major yogas detected"
            
            # Comparison card. Omitted rather than faked when no profiles are built.
            if closest:
                if closest.get("birth_time_known"):
                    basis = (f"chart cast for {closest['birth_date']} at "
                             f"{closest['birth_time']}, {closest['birth_place']}")
                else:
                    basis = (f"born {closest['birth_date']}, {closest['birth_place']} "
                             f"&mdash; birth time unrecorded, so their chart is averaged "
                             f"across all {closest['charts_sampled']} hours of that day, "
                             f"the same way yours is")
                comparison_html = f"""
<div style="background: rgba(107, 70, 193, 0.15); border-radius: 12px; padding: 18px; margin-bottom: 15px;">
    <h4 style="color: var(--gold); margin: 0 0 8px 0; font-size: 1rem;">\U0001F4CA Closest Chart On File</h4>
    <p style="margin: 0 0 6px 0; font-size: 1.1rem;"><strong>{closest['name']}</strong>
       <span style="color: var(--text-secondary);">({closest['known_for']})</span></p>
    <p style="margin: 0; font-size: 0.8rem; color: var(--text-secondary); line-height: 1.5;">
       Nearest of {len(load_reference_profiles())} charts by the six stats above
       (distance {closest['distance']}). Based on published birth data: {basis}.
    </p>
</div>
"""
            else:
                comparison_html = ""

            final_html = f"""
<div style="text-align: center; margin-bottom: 25px;">
    <span style="font-size: 1.1rem; color: var(--text-secondary);">Your Soul Archetype</span><br>
    <span style="font-size: 2.2rem; font-weight: 700; color: var(--gold);">{archetype_name}</span>
    <p style="color: var(--text-secondary); font-style: italic; margin-top: 5px;">"{archetype_desc}"</p>
</div>

<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 25px;">
    <div style="background: rgba(255,255,255,0.05); border-radius: 12px; padding: 15px; text-align: center;">
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Willpower</div>
        <div style="font-size: 1.6rem; font-weight: bold; color: var(--gold);">{willpower}</div>
    </div>
    <div style="background: rgba(255,255,255,0.05); border-radius: 12px; padding: 15px; text-align: center;">
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Intellect</div>
        <div style="font-size: 1.6rem; font-weight: bold; color: var(--gold);">{intellect}</div>
    </div>
    <div style="background: rgba(255,255,255,0.05); border-radius: 12px; padding: 15px; text-align: center;">
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Intuition</div>
        <div style="font-size: 1.6rem; font-weight: bold; color: var(--gold);">{intuition}</div>
    </div>
    <div style="background: rgba(255,255,255,0.05); border-radius: 12px; padding: 15px; text-align: center;">
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Leadership</div>
        <div style="font-size: 1.6rem; font-weight: bold; color: var(--gold);">{leadership}</div>
    </div>
    <div style="background: rgba(255,255,255,0.05); border-radius: 12px; padding: 15px; text-align: center;">
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Wealth IQ</div>
        <div style="font-size: 1.6rem; font-weight: bold; color: var(--gold);">{wealth_iq}</div>
    </div>
    <div style="background: rgba(255,255,255,0.05); border-radius: 12px; padding: 15px; text-align: center;">
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Empathy</div>
        <div style="font-size: 1.6rem; font-weight: bold; color: var(--gold);">{empathy}</div>
    </div>
</div>

{comparison_html}
<div style="background: rgba(255, 215, 0, 0.08); border-radius: 12px; padding: 18px; margin-bottom: 15px;">
    <h4 style="color: var(--gold); margin: 0 0 8px 0; font-size: 1rem;">⏳ Current Life Period: {dasha_planet}</h4>
    <p style="margin: 0; line-height: 1.7;">{dasha_advice}</p>
</div>

<div style="background: rgba(255, 255, 255, 0.03); border-radius: 12px; padding: 18px; margin-bottom: 15px;">
    <h4 style="color: var(--gold); margin: 0 0 8px 0; font-size: 1rem;">✨ Active Yogas</h4>
    <p style="margin: 0; color: var(--text-secondary);">{yoga_display}</p>
</div>

<div style="background: linear-gradient(135deg, rgba(107, 70, 193, 0.12), rgba(255, 215, 0, 0.08)); border-radius: 12px; padding: 20px; margin-bottom: 15px; border-left: 3px solid var(--gold);">
    <h4 style="color: var(--gold); margin: 0 0 12px 0; font-size: 1.1rem;">🔮 Deep Insights from Your Stats</h4>
    <p style="margin: 0 0 10px 0; line-height: 1.8;">✅ {top_insight}</p>
    <p style="margin: 0 0 10px 0; line-height: 1.8; color: var(--text-secondary);">✅ {second_insight}</p>
    <p style="margin: 0; line-height: 1.8; color: #e8a87c;">⚠️ {weak_insight}</p>
</div>

<div style="background: rgba(40, 167, 69, 0.1); border-radius: 12px; padding: 18px; margin-bottom: 15px;">
    <h4 style="color: #7dcea0; margin: 0 0 8px 0; font-size: 1rem;">💼 Career Alignment</h4>
    <p style="margin: 0; line-height: 1.7;">{career_insight}</p>
</div>

<div style="background: rgba(220, 53, 69, 0.08); border-radius: 12px; padding: 18px; margin-bottom: 15px;">
    <h4 style="color: #f5b7b1; margin: 0 0 8px 0; font-size: 1rem;">💝 Relationship Style</h4>
    <p style="margin: 0; line-height: 1.7;">{relationship_insight}</p>
</div>

<p style="text-align: center; font-style: italic; color: var(--gold); font-size: 1.1rem; margin-top: 25px;">
    "{blessing}"
</p>
"""
            return final_html

        except Exception as e:
            return f"""
<div style="text-align: center; padding: 30px;">
    <p style="color: var(--gold); font-size: 1.2rem;">The stars align in mysterious ways.</p>
    <p style="color: var(--text-secondary); font-size: 0.9rem;">Trust your intuition above all.</p>
    <p style="color: #888; font-size: 0.75rem; margin-top: 15px;">(Debug: {str(e)})</p>
</div>
"""
