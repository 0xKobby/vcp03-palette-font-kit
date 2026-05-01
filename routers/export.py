"""
routers/export.py — Palette Export Endpoints

Handles converting a palette (list of hex values) into copy-ready
export formats: CSS custom properties, plain hex list, or JSON.

Routes:
    POST /api/export  — Return formatted export string for a palette
"""

import json
from fastapi import APIRouter, HTTPException
from models.schemas import ExportRequest, ExportResponse, ExportFormat

router = APIRouter(prefix="/export", tags=["Export"])


def _to_css(colours: list[str], palette_name: str) -> str:
    """
    Format a list of hex values as CSS custom properties.

    Output example:
        :root {
          /* palette: my-palette */
          --color-1: #6C63FF;
          --color-2: #FF6363;
          ...
        }

    The naming convention (--color-N) is deliberately generic —
    the user can rename them in their own codebase.
    """
    lines = [":root {", f"  /* palette: {palette_name} */"]
    for i, hex_val in enumerate(colours, start=1):
        lines.append(f"  --color-{i}: #{hex_val};")
    lines.append("}")
    return "\n".join(lines)


def _to_hex_list(colours: list[str]) -> str:
    """
    Format as a plain newline-separated list of hex values with '#' prefix.
    This is the simplest format — compatible with most design tools that
    accept hex imports (Figma, Sketch, etc.).
    """
    return "\n".join(f"#{c}" for c in colours)


def _to_json(colours: list[str], palette_name: str) -> str:
    """
    Format as a JSON object with named colour keys.
    Pretty-printed (indent=2) for readability and direct file use.

    Output example:
        {
          "palette": "my-palette",
          "colors": ["#6C63FF", "#FF6363", ...]
        }
    """
    payload = {
        "palette": palette_name,
        "colors": [f"#{c}" for c in colours],
    }
    # ensure_ascii=False preserves any non-ASCII in the palette name
    return json.dumps(payload, indent=2, ensure_ascii=False)


# Dispatch table — same pattern as in colour_theory.py.
# Adding a new format means adding one function and one dict entry.
FORMATTERS = {
    "css": _to_css,
    "hex": _to_hex_list,
    "json": _to_json,
}


@router.post("/", response_model=ExportResponse)
async def export_palette(request: ExportRequest) -> ExportResponse:
    """
    Convert a palette to the requested export format.

    The output is always a raw string — no markdown fences, no explanation.
    The client can copy it directly or write it to a file as-is.
    """
    formatter = FORMATTERS.get(request.format)
    if not formatter:
        # Belt-and-suspenders check — Pydantic validates the format enum upstream.
        raise HTTPException(
            status_code=422,
            detail=f"Unknown export format: '{request.format}'"
        )

    # CSS and JSON formatters accept a palette_name; the hex formatter doesn't.
    # We handle this by passing name only to formatters that accept it.
    if request.format in ("css", "json"):
        content = formatter(request.colours, request.palette_name or "palette")
    else:
        content = formatter(request.colours)

    return ExportResponse(format=request.format, content=content)
