"""
services/colour_theory.py — Pure Python Colour Theory Calculations

This module contains all the colour math. It is intentionally a pure
function layer — no FastAPI imports, no side effects, no I/O.
Every function takes plain values in and returns plain values out,
making them trivially easy to unit test.

Colour theory primer (the mental model):
  - We work in HSL (Hue, Saturation, Lightness) internally.
  - Hue is a degree on the colour wheel (0–360). Red=0, Green=120, Blue=240.
  - Saturation is how vivid (0% = grey, 100% = full colour).
  - Lightness is how bright (0% = black, 100% = white, 50% = pure colour).
  - We convert Hex → HSL to do the math, then HSL → Hex to output results.

Think of HSL like describing a paint colour: the hue is the colour family
(red, blue, etc.), saturation is how much paint vs. water, and lightness
is how much black or white you've mixed in.
"""

import colorsys
import random
from typing import List, Tuple


# ---------------------------------------------------------------------------
# Hex ↔ RGB ↔ HSL Conversion Helpers
# ---------------------------------------------------------------------------

def hex_to_rgb(hex_colour: str) -> Tuple[int, int, int]:
    """
    Convert a 6-digit hex string (WITHOUT '#') to an (R, G, B) tuple.
    Each channel is an integer in the range 0–255.
    """
    r = int(hex_colour[0:2], 16)
    g = int(hex_colour[2:4], 16)
    b = int(hex_colour[4:6], 16)
    return r, g, b


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """
    Convert (R, G, B) integers (0–255) to a 6-digit uppercase hex string.
    """
    return f"{r:02X}{g:02X}{b:02X}"


def rgb_to_hsl(r: int, g: int, b: int) -> Tuple[float, float, float]:
    """
    Convert (R, G, B) (0–255 each) to (H, S, L).
    Returns:
        H — hue in degrees (0.0–360.0)
        S — saturation as a percentage (0.0–100.0)
        L — lightness as a percentage (0.0–100.0)

    We use Python's built-in colorsys, which works with 0.0–1.0 fractions,
    so we normalise in and de-normalise out.
    """
    # colorsys expects values in the 0.0–1.0 range
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    return round(h * 360, 2), round(s * 100, 2), round(l * 100, 2)


def hsl_to_rgb(h: float, s: float, l: float) -> Tuple[int, int, int]:
    """
    Convert (H degrees, S%, L%) back to (R, G, B) integers.
    """
    # Normalise back to 0.0–1.0 for colorsys
    r, g, b = colorsys.hls_to_rgb(h / 360.0, l / 100.0, s / 100.0)
    return round(r * 255), round(g * 255), round(b * 255)


def hsl_to_hex(h: float, s: float, l: float) -> str:
    """Convenience wrapper: HSL degrees/% → 6-digit hex string."""
    r, g, b = hsl_to_rgb(h, s, l)
    return rgb_to_hex(r, g, b)


# ---------------------------------------------------------------------------
# Palette Generation — Colour Theory Modes
# ---------------------------------------------------------------------------

def _build_swatch_data(hex_colour: str, name: str) -> dict:
    """
    Build the full swatch data dictionary for a given hex colour.
    Returns a dict matching the ColourSwatch schema.
    """
    r, g, b = hex_to_rgb(hex_colour)
    h, s, l = rgb_to_hsl(r, g, b)
    return {
        "hex": hex_colour,
        "name": name,
        "rgb": {"r": r, "g": g, "b": b},
        "hsl": {"h": h, "s": s, "l": l},
    }


def generate_complementary(base_hex: str) -> List[dict]:
    """
    Generate a complementary palette from a base colour.

    Complementary = the colour directly opposite on the colour wheel (H + 180°).
    This creates the highest contrast pairing, like a spotlight on a dark stage.

    Returns 5 swatches:
        1. Base colour (darker shade)
        2. Base colour (original)
        3. Base colour (lighter tint)
        4. Complement (original)
        5. Complement (lighter tint)
    """
    r, g, b = hex_to_rgb(base_hex)
    h, s, l = rgb_to_hsl(r, g, b)

    # The complement lives exactly opposite on the wheel
    comp_h = (h + 180) % 360

    # Build tints and shades by adjusting lightness.
    # Clamp lightness to the 10–90 range so we never get pure black/white.
    shade_l = max(10.0, l - 20)   # Darker version of base
    tint_l = min(90.0, l + 20)    # Lighter version of base
    comp_tint_l = min(90.0, l + 15)

    return [
        _build_swatch_data(hsl_to_hex(h, s, shade_l), "Base Dark"),
        _build_swatch_data(base_hex, "Base"),
        _build_swatch_data(hsl_to_hex(h, s, tint_l), "Base Light"),
        _build_swatch_data(hsl_to_hex(comp_h, s, l), "Complement"),
        _build_swatch_data(hsl_to_hex(comp_h, s, comp_tint_l), "Complement Light"),
    ]


def generate_analogous(base_hex: str) -> List[dict]:
    """
    Generate an analogous palette from a base colour.

    Analogous = colours adjacent on the wheel (±30° and ±60° from base).
    This creates harmonious, low-contrast palettes — think a sunset gradient.

    Returns 5 swatches at: H-60, H-30, H (base), H+30, H+60
    """
    r, g, b = hex_to_rgb(base_hex)
    h, s, l = rgb_to_hsl(r, g, b)

    # The step between analogous colours. 30° is the classic textbook value.
    step = 30

    return [
        _build_swatch_data(hsl_to_hex((h - step * 2) % 360, s, l), "Analogous -2"),
        _build_swatch_data(hsl_to_hex((h - step) % 360, s, l), "Analogous -1"),
        _build_swatch_data(base_hex, "Base"),
        _build_swatch_data(hsl_to_hex((h + step) % 360, s, l), "Analogous +1"),
        _build_swatch_data(hsl_to_hex((h + step * 2) % 360, s, l), "Analogous +2"),
    ]


def generate_triadic(base_hex: str) -> List[dict]:
    """
    Generate a triadic palette from a base colour.

    Triadic = three colours equally spaced on the wheel (120° apart).
    This creates vibrant, balanced palettes — a triangle on the colour wheel.

    Returns 5 swatches: the three triadic colours plus tints of each outer pair.
    """
    r, g, b = hex_to_rgb(base_hex)
    h, s, l = rgb_to_hsl(r, g, b)

    # The other two triadic corners
    triad_1_h = (h + 120) % 360
    triad_2_h = (h + 240) % 360

    tint_l = min(90.0, l + 20)

    return [
        _build_swatch_data(base_hex, "Base"),
        _build_swatch_data(hsl_to_hex(triad_1_h, s, l), "Triad 1"),
        _build_swatch_data(hsl_to_hex(triad_1_h, s, tint_l), "Triad 1 Light"),
        _build_swatch_data(hsl_to_hex(triad_2_h, s, l), "Triad 2"),
        _build_swatch_data(hsl_to_hex(triad_2_h, s, tint_l), "Triad 2 Light"),
    ]


# Dispatch table — maps mode string to generator function.
# Using a dict here instead of if/elif makes adding new modes trivial:
# just add another key-value pair. Open/closed principle in practice.
PALETTE_GENERATORS = {
    "complementary": generate_complementary,
    "analogous": generate_analogous,
    "triadic": generate_triadic,
}


def generate_palette(base_hex: str, mode: str) -> List[dict]:
    """
    Main entry point for palette generation.
    Dispatches to the appropriate generator based on the requested mode.

    Args:
        base_hex: 6-digit hex string WITHOUT '#' (already validated upstream).
        mode: One of "complementary", "analogous", "triadic".

    Returns:
        A list of 5 swatch dicts, each matching the ColourSwatch schema.
    """
    generator = PALETTE_GENERATORS.get(mode)
    if not generator:
        raise ValueError(f"Unknown colour mode: '{mode}'. "
                         f"Must be one of: {list(PALETTE_GENERATORS.keys())}")
    return generator(base_hex)


def generate_random_hex() -> str:
    """
    Generate a random visually interesting hex colour.

    Rather than truly random RGB (which often produces muddy or near-black colours),
    we generate a random hue and constrain saturation/lightness to a range
    that produces vivid, palette-friendly colours.

    Think of it as rolling a die that only has the good numbers.
    """
    h = random.uniform(0, 360)        # Any hue on the wheel
    s = random.uniform(50, 90)        # Fairly saturated — avoid grey zone
    l = random.uniform(35, 65)        # Mid-range lightness — avoid near-black/white
    return hsl_to_hex(h, s, l)
