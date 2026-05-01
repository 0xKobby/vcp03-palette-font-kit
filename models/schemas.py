"""
models/schemas.py — Pydantic Request & Response Models

All data shapes flowing in and out of the API are defined here.
Pydantic handles validation automatically — if a request body doesn't
match the schema, FastAPI returns a 422 with a human-readable error
before our route logic even runs.

Think of these models as the "contract" between the frontend and backend:
both sides agree on what data looks like, and Pydantic enforces it.
"""

import re
from typing import List, Literal, Optional
from pydantic import BaseModel, field_validator


# ---------------------------------------------------------------------------
# Shared / Reusable Types
# ---------------------------------------------------------------------------

# Valid colour theory modes the API accepts.
ColourMode = Literal["complementary", "analogous", "triadic"]

# Valid export formats the API accepts.
ExportFormat = Literal["css", "hex", "json"]

# Valid mood tags for font pairing suggestions.
MoodTag = Literal["modern", "elegant", "playful", "minimal", "bold", "soft"]


def validate_hex_colour(value: str) -> str:
    """
    Shared validator for hex colour strings.
    Accepts both 3-digit (#FFF) and 6-digit (#FFFFFF) formats,
    with or without the leading '#'.
    Returns the colour normalised to 6-digit uppercase WITHOUT the '#'.
    """
    # Strip the '#' if present, then check the remaining characters.
    stripped = value.lstrip("#")

    if not re.match(r"^[0-9A-Fa-f]{3}$|^[0-9A-Fa-f]{6}$", stripped):
        raise ValueError(
            f"'{value}' is not a valid hex colour. "
            "Expected a 3- or 6-digit hex string like '#6C63FF' or '6C63FF'."
        )

    # Expand 3-digit shorthand to 6-digit: #ABC → #AABBCC
    if len(stripped) == 3:
        stripped = "".join(c * 2 for c in stripped)

    return stripped.upper()


# ---------------------------------------------------------------------------
# Palette Generation
# ---------------------------------------------------------------------------

class PaletteRequest(BaseModel):
    """
    Request body for POST /api/palette/generate.
    The client sends a base colour and a colour theory mode.
    """
    base_colour: str  # Hex string, e.g. "6C63FF" or "#6C63FF"
    mode: ColourMode = "complementary"

    @field_validator("base_colour")
    @classmethod
    def validate_base_colour(cls, v: str) -> str:
        return validate_hex_colour(v)


class ColourSwatch(BaseModel):
    """Represents a single colour in a palette."""
    hex: str          # 6-digit hex, e.g. "6C63FF"
    name: str         # Human-friendly label, e.g. "Primary", "Accent 1"
    rgb: dict         # {"r": 108, "g": 99, "b": 255}
    hsl: dict         # {"h": 243, "s": 100, "l": 69}


class PaletteResponse(BaseModel):
    """
    Response shape for POST /api/palette/generate.
    Returns the full palette with metadata about how it was generated.
    """
    base_colour: str
    mode: ColourMode
    colours: List[ColourSwatch]  # Always 4–5 swatches depending on mode


# ---------------------------------------------------------------------------
# Font Suggestions
# ---------------------------------------------------------------------------

class FontRequest(BaseModel):
    """Request body for GET /api/fonts/suggest."""
    mood: MoodTag


class FontPairing(BaseModel):
    """
    A single heading + body font pairing.
    Always one serif + one sans-serif (never two of the same classification).
    """
    heading_font: str       # Google Fonts family name, e.g. "Playfair Display"
    body_font: str          # Google Fonts family name, e.g. "Inter"
    heading_weight: str     # CSS font-weight, e.g. "600"
    body_weight: str        # CSS font-weight, e.g. "400"
    description: str        # Short label explaining the pairing mood
    google_fonts_url: str   # Pre-built Google Fonts embed URL for this pairing


class FontResponse(BaseModel):
    """Response shape for GET /api/fonts/suggest."""
    mood: MoodTag
    pairings: List[FontPairing]  # 2–3 pairings


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

class ExportRequest(BaseModel):
    """
    Request body for GET /api/export.
    The client sends the current palette colours and desired export format.
    """
    colours: List[str]        # List of 6-digit hex strings, e.g. ["6C63FF", "FF6363"]
    format: ExportFormat = "css"
    palette_name: Optional[str] = "palette"  # Used as JSON key / CSS comment prefix

    @field_validator("colours")
    @classmethod
    def validate_colours(cls, v: List[str]) -> List[str]:
        # Validate every colour in the list using our shared validator.
        return [validate_hex_colour(c) for c in v]


class ExportResponse(BaseModel):
    """Response shape for GET /api/export."""
    format: ExportFormat
    content: str  # The raw export string — CSS, newline-separated hex, or JSON
