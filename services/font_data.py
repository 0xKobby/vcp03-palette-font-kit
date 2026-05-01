"""
services/font_data.py — Font Pairing Definitions & Mood Mapping

This module is a data layer, not logic. It stores a curated set of
Google Fonts pairings organised by mood/style tag.

Design constraints enforced here:
  - Every pairing mixes a SERIF with a SANS-SERIF (never same classification).
  - Heading fonts are expressive/display; body fonts are highly legible.
  - Each mood has 2–3 pairings to give the user real choice.

The Google Fonts API URL is pre-built here so the frontend only needs to
inject a single <link> tag to load both fonts simultaneously — no runtime
URL construction needed on the client side.
"""

from typing import Dict, List
from models.schemas import FontPairing

# Base URL for loading two Google Fonts families in one request.
# The 'display=swap' param ensures text stays visible while fonts load
# (prevents invisible text flash — a subtle but important UX detail).
GOOGLE_FONTS_BASE = "https://fonts.googleapis.com/css2?family={}&family={}&display=swap"


def _build_url(heading: str, h_weight: str, body: str, b_weight: str) -> str:
    """
    Build a Google Fonts embed URL for a heading + body pairing.

    Google Fonts URL format for a weighted family:
        family=Playfair+Display:wght@500
    The '+' replaces spaces in multi-word family names.
    """
    heading_encoded = heading.replace(" ", "+") + f":wght@{h_weight}"
    body_encoded = body.replace(" ", "+") + f":wght@{b_weight};{int(b_weight) + 100}"
    return GOOGLE_FONTS_BASE.format(heading_encoded, body_encoded)


# ---------------------------------------------------------------------------
# Curated Pairing Database
# ---------------------------------------------------------------------------
# Structure: { mood_tag: [FontPairing, ...] }
#
# Each entry is a FontPairing — the Pydantic model defined in schemas.py.
# We instantiate them here so the data is validated at import time,
# not at request time. Fail fast is better than fail later.

FONT_PAIRINGS: Dict[str, List[FontPairing]] = {

    "modern": [
        FontPairing(
            heading_font="DM Serif Display",
            body_font="DM Sans",
            heading_weight="400",
            body_weight="400",
            description="DM family — editorial serif meets geometric sans",
            google_fonts_url=_build_url("DM Serif Display", "400", "DM Sans", "400"),
        ),
        FontPairing(
            heading_font="Fraunces",
            body_font="Outfit",
            heading_weight="700",
            body_weight="400",
            description="Soft serif headline with a clean utility sans",
            google_fonts_url=_build_url("Fraunces", "700", "Outfit", "400"),
        ),
        FontPairing(
            heading_font="Cormorant",
            body_font="Jost",
            heading_weight="600",
            body_weight="400",
            description="High-contrast serif with a modern geometric body",
            google_fonts_url=_build_url("Cormorant", "600", "Jost", "400"),
        ),
    ],

    "elegant": [
        FontPairing(
            heading_font="Playfair Display",
            body_font="Lato",
            heading_weight="500",
            body_weight="400",
            description="Classic editorial display with a humanist sans",
            google_fonts_url=_build_url("Playfair Display", "500", "Lato", "400"),
        ),
        FontPairing(
            heading_font="Libre Baskerville",
            body_font="Source Sans 3",
            heading_weight="700",
            body_weight="400",
            description="Traditional book serif paired with a neutral body",
            google_fonts_url=_build_url("Libre Baskerville", "700", "Source Sans 3", "400"),
        ),
        FontPairing(
            heading_font="Cormorant Garamond",
            body_font="Mulish",
            heading_weight="600",
            body_weight="300",
            description="Luxury narrow serif with an airy light sans body",
            google_fonts_url=_build_url("Cormorant Garamond", "600", "Mulish", "300"),
        ),
    ],

    "playful": [
        FontPairing(
            heading_font="Abril Fatface",
            body_font="Nunito",
            heading_weight="400",
            body_weight="400",
            description="Bold display slab with a rounded, friendly sans",
            google_fonts_url=_build_url("Abril Fatface", "400", "Nunito", "400"),
        ),
        FontPairing(
            heading_font="Lobster Two",
            body_font="Quicksand",
            heading_weight="700",
            body_weight="400",
            description="Script-influenced serif with a light geometric sans",
            google_fonts_url=_build_url("Lobster Two", "700", "Quicksand", "400"),
        ),
        FontPairing(
            heading_font="Alfa Slab One",
            body_font="Karla",
            heading_weight="400",
            body_weight="400",
            description="Heavy slab serif with a quirky grotesque body",
            google_fonts_url=_build_url("Alfa Slab One", "400", "Karla", "400"),
        ),
    ],

    "minimal": [
        FontPairing(
            heading_font="Josefin Sans",
            body_font="EB Garamond",
            heading_weight="300",
            body_weight="400",
            description="Ultra-light geometric sans headline with a classic serif body",
            google_fonts_url=_build_url("Josefin Sans", "300", "EB Garamond", "400"),
        ),
        FontPairing(
            heading_font="Raleway",
            body_font="Merriweather",
            heading_weight="300",
            body_weight="300",
            description="Thin art-deco sans with a refined reading serif",
            google_fonts_url=_build_url("Raleway", "300", "Merriweather", "300"),
        ),
        FontPairing(
            heading_font="Poppins",
            body_font="Lora",
            heading_weight="500",
            body_weight="400",
            description="Geometric sans heading with a warm literary serif body",
            google_fonts_url=_build_url("Poppins", "500", "Lora", "400"),
        ),
    ],

    "bold": [
        FontPairing(
            heading_font="Oswald",
            body_font="Merriweather",
            heading_weight="700",
            body_weight="400",
            description="Condensed display sans with a sturdy reading serif",
            google_fonts_url=_build_url("Oswald", "700", "Merriweather", "400"),
        ),
        FontPairing(
            heading_font="Bebas Neue",
            body_font="IBM Plex Serif",
            heading_weight="400",
            body_weight="400",
            description="All-caps poster display with a technical serif body",
            google_fonts_url=_build_url("Bebas Neue", "400", "IBM Plex Serif", "400"),
        ),
        FontPairing(
            heading_font="Anton",
            body_font="PT Serif",
            heading_weight="400",
            body_weight="400",
            description="Impact-style sans with a neutral newspaper serif",
            google_fonts_url=_build_url("Anton", "400", "PT Serif", "400"),
        ),
    ],

    "soft": [
        FontPairing(
            heading_font="Nunito",
            body_font="Lora",
            heading_weight="600",
            body_weight="400",
            description="Rounded sans heading with a warm conversational serif",
            google_fonts_url=_build_url("Nunito", "600", "Lora", "400"),
        ),
        FontPairing(
            heading_font="Pacifico",
            body_font="Hind",
            heading_weight="400",
            body_weight="400",
            description="Retro cursive display with a clean humanist sans body",
            google_fonts_url=_build_url("Pacifico", "400", "Hind", "400"),
        ),
        FontPairing(
            heading_font="Sacramento",
            body_font="Raleway",
            heading_weight="400",
            body_weight="400",
            description="Delicate script with a refined art-deco sans body",
            google_fonts_url=_build_url("Sacramento", "400", "Raleway", "400"),
        ),
    ],
}


def get_pairings_for_mood(mood: str) -> List[FontPairing]:
    """
    Return the list of font pairings for the requested mood tag.

    Args:
        mood: One of the valid MoodTag literals defined in schemas.py.

    Returns:
        A list of 2–3 FontPairing objects.

    Raises:
        ValueError if the mood is not found (shouldn't happen in practice
        because Pydantic validates the mood tag upstream, but defensive
        coding is a good habit).
    """
    pairings = FONT_PAIRINGS.get(mood)
    if pairings is None:
        raise ValueError(
            f"Unknown mood tag: '{mood}'. "
            f"Must be one of: {list(FONT_PAIRINGS.keys())}"
        )
    return pairings
