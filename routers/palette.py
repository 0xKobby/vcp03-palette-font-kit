"""
routers/palette.py — Palette Generation API Endpoints

This router owns everything related to generating colour palettes.
It acts as the thin HTTP layer: validate inputs (via Pydantic),
call the pure service layer, return structured responses.

Routes:
    POST /api/palette/generate  — Generate a palette from a base colour + mode
    GET  /api/palette/random    — Generate a palette from a random base colour
"""

from fastapi import APIRouter, HTTPException
from models.schemas import PaletteRequest, PaletteResponse, ColourMode
from services.colour_theory import generate_palette, generate_random_hex

# APIRouter lets us group these routes and register them in main.py with a prefix.
# Think of it like a Flask Blueprint — it's a mini-app that plugs into the main app.
router = APIRouter(prefix="/palette", tags=["Palette"])


@router.post("/generate", response_model=PaletteResponse)
async def generate_colour_palette(request: PaletteRequest) -> PaletteResponse:
    """
    Generate a colour palette from a base hex colour and a colour theory mode.

    The Pydantic model (PaletteRequest) handles all validation before this
    function body even runs — malformed hex or unknown mode → 422 automatically.
    """
    try:
        colours = generate_palette(request.base_colour, request.mode)
    except ValueError as e:
        # This shouldn't be reachable in normal usage (Pydantic catches bad modes),
        # but we guard defensively in case the service layer raises directly.
        raise HTTPException(status_code=422, detail=str(e))

    return PaletteResponse(
        base_colour=request.base_colour,
        mode=request.mode,
        colours=colours,
    )


@router.get("/random", response_model=PaletteResponse)
async def generate_random_palette(mode: ColourMode = "complementary") -> PaletteResponse:
    """
    Generate a palette from a randomly chosen base colour.

    The random colour is constrained to a visually interesting range
    (see colour_theory.generate_random_hex for the strategy).

    Query param:
        mode — colour theory mode (default: "complementary")
    """
    base = generate_random_hex()
    colours = generate_palette(base, mode)

    return PaletteResponse(
        base_colour=base,
        mode=mode,
        colours=colours,
    )
