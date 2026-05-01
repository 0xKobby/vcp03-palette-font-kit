# Aesthetic Colour Palette & Font Pairing Generator

A full-stack web application for generating colour palettes from colour theory and pairing them with curated Google Fonts. Built as a portfolio project demonstrating full-stack Python + FastAPI thinking, clean API design, and deliberate architectural decisions.

---

## What It Does

1. **Accepts a base hex colour** (via colour picker or typed input) and generates a full palette using one of three colour theory modes: **Complementary**, **Analogous**, or **Triadic**.
2. **Suggests 2–3 curated Google Fonts pairings** based on a mood/style tag (Modern, Elegant, Playful, Minimal, Bold, Soft). Every pairing mixes a serif with a sans-serif.
3. **Renders a live visual preview card** showing the palette and selected font pairing together as a realistic design composition — updates without a page reload.
4. **Exports** the palette in three formats: CSS custom properties, plain hex list, or JSON — copy-ready, no extra formatting.
5. **Encodes the full state into a shareable URL** via query parameters. Pasting the URL in a new tab fully restores the palette and font selection.

---

## Running Locally

### Prerequisites

- Python 3.11+
- pip

### Steps

```bash
# Clone the repo
git clone https://github.com/0xKobby/vcp03-palette-font-kit
cd project

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the development server
python main.py
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

The interactive API docs are available at [http://localhost:8000/docs](http://localhost:8000/docs).

---

## Deployment

The app is designed for zero-friction deployment to Render, Railway, or Fly.io.

### Render (recommended)

1. Connect your GitHub repo in the Render dashboard.
2. Set the start command to:
   ```
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```
3. Set the runtime to Python 3.11.
4. Deploy. No environment variables required — the app is fully stateless.

### Fly.io

```bash
fly launch
fly deploy
```

---

## Project Structure

```
project/
├── main.py                  # FastAPI app entry point; mounts routers, serves frontend
├── routers/
│   ├── palette.py           # POST /api/palette/generate, GET /api/palette/random
│   ├── fonts.py             # GET /api/fonts/suggest, GET /api/fonts/moods
│   └── export.py            # POST /api/export
├── services/
│   ├── colour_theory.py     # Pure HSL/HSV colour calculation logic
│   └── font_data.py         # Curated font pairing definitions keyed by mood
├── models/
│   └── schemas.py           # All Pydantic request/response models
├── docs/
│   └── index.html           # Single-file frontend (HTML + CSS + JS)
├── requirements.txt
└── README.md
```

---

## Architectural Decisions

### Colour logic lives server-side

All palette calculations (HSL conversion, complementary/analogous/triadic generation) are pure Python functions in `services/colour_theory.py`. Moving this to the browser would have been simpler, but keeping it server-side demonstrates the correct instinct for production systems: business logic belongs on the server where it's testable, auditable, and not accessible to manipulation.

### Stateless by design

There is no database, no session management, and no user authentication. All state lives in the URL (via `URLSearchParams`) and the client's DOM. This makes the app trivially deployable — any server that runs Python can host it — and eliminates an entire class of backend complexity.

### Single HTML file frontend

The frontend is one `index.html` with embedded CSS and JavaScript. For a tool of this scope, introducing a bundler (Vite, webpack) would have added configuration overhead with no real benefit. The single-file approach keeps the project immediately approachable and eliminates build steps from the deployment pipeline.

### APIRouter for separation of concerns

Even though the app is small, each domain (palette, fonts, export) has its own router module. This mirrors how a larger FastAPI codebase would be structured and makes it clear that the architecture would scale cleanly.

### Google Fonts loaded dynamically

Font embed URLs are pre-built server-side and returned in the `FontPairing` response. The frontend just injects a `<link>` tag. This keeps font URL construction logic in one place (the server) and means the frontend never needs to know how Google Fonts URLs are formatted.

### Shareable URLs via `URLSearchParams`

State encoding and decoding is handled entirely client-side using the browser's built-in `URLSearchParams` API. The server never needs to parse or store URL state — it's a pure client concern. `history.replaceState()` updates the address bar without a page reload.

---

## Deliberate Omissions

These were consciously left out, not forgotten:

| Feature                                     | Reason for omission                                                                                                                                                   |
| ------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| User accounts / auth                        | Out of scope for a stateless design tool. State lives in the URL.                                                                                                     |
| Database / persistence                      | Stateless apps are simpler to deploy and operate. Nothing to back up, nothing to migrate.                                                                             |
| Server-side sessions                        | Unnecessary when the client holds all state in the URL.                                                                                                               |
| Frontend framework (React, Vue)             | Vanilla JS is sufficient and keeps the project dependency-free on the frontend.                                                                                       |
| Colour name lookup (e.g. "Electric Violet") | Would require a large lookup table or external API. The swatch role labels (Base, Complement, etc.) convey the structural meaning more clearly for a design workflow. |
| Dark/light mode toggle                      | The dark aesthetic is a deliberate design choice, not a default. Adding a toggle would dilute the visual identity.                                                    |

---

## API Reference

All endpoints return JSON. Validation errors return `422 Unprocessable Entity` with a human-readable `detail` field.

### `POST /api/palette/generate`

Generate a palette from a base colour.

**Request body:**

```json
{ "base_colour": "6C63FF", "mode": "complementary" }
```

**Response:** `PaletteResponse` — list of 5 colour swatches with hex, RGB, and HSL values.

---

### `GET /api/palette/random?mode=complementary`

Generate a palette from a randomly chosen base colour.

---

### `GET /api/fonts/suggest?mood=elegant`

Return 2–3 font pairings for the given mood tag.

**Valid moods:** `modern`, `elegant`, `playful`, `minimal`, `bold`, `soft`

---

### `POST /api/export`

Convert a palette to an export format.

**Request body:**

```json
{
  "colours": ["6C63FF", "FF6363"],
  "format": "css",
  "palette_name": "my-palette"
}
```

**Valid formats:** `css`, `hex`, `json`
