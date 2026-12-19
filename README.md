# StarTrail Studio · AI Quest Crafter

![Fantasy landscape with a dragon flying toward a mountain citadel](startrail/static/art/realm.webp)

Choose a theme and difficulty to generate a quest brief with a story, playable objectives, a location and a reward. Compare the five most recent drafts, bookmark favourites in your browser, copy a description or export JSON.

The app runs locally with Python and Flask. The default generator uses a **procedural story deck**. An optional local language model can add a sentence of narration. All core features work without an API key, model download, database or JavaScript build.

## Run locally

Use Python 3.11 or 3.12. Clone the project or open the extracted source directory.

```bash
git clone https://github.com/Navaneeth-007/startrail-quest-crafter.git
cd startrail-quest-crafter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows, create the environment with `py -3.11 -m venv .venv` and activate it with `.venv\Scripts\Activate.ps1` in PowerShell. Open [http://127.0.0.1:8000](http://127.0.0.1:8000). To use another port on macOS or Linux, run `PORT=8080 python app.py`. Stop with Ctrl+C.

1. Start with **Adventure** at **3**. Select **Generate quest** twice and compare the objectives. The example shown on page load does not count toward history.
2. Try **Mystery** at **2** for an investigation, or **Survival** at **5** for a longer challenge. Randomize changes the controls before you generate.
3. Open **API explorer** to run the real endpoints, including invalid examples. Successful POSTs also update recent history.

## API

### POST /generate-quest

Send an object with a **theme** of `adventure`, `mystery`, `exploration` or `survival` and an integer **difficulty** of 1–5. Surrounding whitespace and letter case are normalized for themes. Booleans, strings such as `"3"` and floating-point values are rejected for difficulty.

```bash
curl -i http://127.0.0.1:8000/generate-quest \
  -H 'Content-Type: application/json' \
  -d '{"theme":"mystery","difficulty":2}'
```

Example HTTP 200 response. The complete description is in `quest`. The other fields let the editor render individual parts without parsing prose.

```json
{
  "theme": "mystery",
  "difficulty": 2,
  "title": "The Glass Alibi",
  "location": "Ravenport",
  "story": "In Ravenport, a priceless mirror is gone and every suspect remembers buying it. You must untangle the conflicting memories before the morning trial.",
  "objectives": [
    "Examine the wax seal on the gate",
    "Reveal the thief in the mirror’s reflection"
  ],
  "quest": "In Ravenport, a priceless mirror is gone and every suspect remembers buying it. You must untangle the conflicting memories before the morning trial. Take on these level 2 challenges: examine the wax seal on the gate, then reveal the thief in the mirror’s reflection.",
  "reward": "Prism Lens",
  "source": "procedural"
}
```

For callers using Python directly, the public function returns a string.

```python
from startrail.generator import generate_quest

description = generate_quest("adventure", 3)
assert "defeat the dragon" in description
assert "level 3 challenges" in description
```

### Errors

```bash
curl -i http://127.0.0.1:8000/generate-quest \
  -H 'Content-Type: application/json' -d '{"theme":"unknown","difficulty":6}'
curl -i http://127.0.0.1:8000/generate-quest \
  -H 'Content-Type: application/json' -d '{"theme":"","difficulty":""}'
```

Both return HTTP 400. Errors are collected in one pass so the user can correct both fields.

```json
{
  "error": "Invalid theme. Choose adventure, mystery, exploration, survival. Difficulty must be an integer from 1 to 5.",
  "fields": {
    "theme": "Invalid theme. Choose adventure, mystery, exploration, survival.",
    "difficulty": "Difficulty must be an integer from 1 to 5."
  }
}
```

```json
{
  "error": "Both theme and difficulty are required.",
  "fields": {
    "theme": "Theme is required.",
    "difficulty": "Difficulty is required."
  }
}
```

Missing fields, nulls, malformed JSON and non-object bodies return HTTP 400. JSON bodies over 4 KiB return HTTP 413. Rejected requests leave the deck and history untouched.

### GET /last-quests

```bash
curl -i http://127.0.0.1:8000/last-quests
```

HTTP 200 returns `[]` on a fresh server. After only the successful example above, it returns a JSON array of strings.

```json
[
  "In Ravenport, a priceless mirror is gone and every suspect remembers buying it. You must untangle the conflicting memories before the morning trial. Take on these level 2 challenges: examine the wax seal on the gate, then reveal the thief in the mirror’s reflection."
]
```

After six successes the first is evicted. The newest five remain, newest first. Use `GET /last-quests?details=1` for the same entries as structured objects.

## Design and trade-offs

| File | Responsibility |
| --- | --- |
| [app.py](app.py) | Local entry point. Flask serves the UI and API on the same origin. |
| [worlds.py](startrail/worlds.py) | Four sets of authored premises, locations, constraints and objectives. |
| [generator.py](startrail/generator.py) | Input checks, shuffled decks, level rules and the plain-text description. |
| [narrator.py](startrail/narrator.py) | Optional model request, output checks and fallback. |
| [web.py](startrail/web.py) | HTTP responses, request limits and in-memory history. |
| [studio.js](startrail/static/studio.js) | Form state, preview, bookmarks, export and interactive API requests. |

**Variety.** Each theme and level gets its own shuffled deck of 5 locations × 4 premises × 4 approaches. Each combination appears once per 80 draws from that deck. A new shuffle or process restart can repeat earlier combinations. Titles may recur even when the descriptions differ. A small lock protects draws from concurrent requests. The deck is created only when a pair is first used.

**Difficulty.** Each level selects a constraint that affects play. Levels 1 and 2 have two objectives with different assistance or restrictions. Levels 3–5 insert one to three distinct obstacles between the opening action and finale. The editor awards 150 XP per level. The adventure mission always includes the dragon, and the description formatter includes the selected level.

**State.** A locked `deque(maxlen=5)` keeps successful results in completion order with constant-time insertion and eviction. Requests to the optional model happen outside the lock. History is shared within one server process and clears on restart. Multiple workers would have separate histories. Bookmarks stay in browser local storage. This is a local design tool with no accounts or cross-device sync.

**Safety.** The UI renders returned text with textContent. The server limits request size and accepts predefined themes. A same-origin content policy keeps scripts and artwork local. The Flask development server binds to loopback. Use a production WSGI server and revisit history isolation before hosting for multiple users.

## Optional local narration

If Ollama is already running locally and you have a model installed, set `OLLAMA_MODEL` to its installed name when starting Flask. For example, with an installed `llama3.2:3b` model on macOS or Linux, run `OLLAMA_MODEL=llama3.2:3b python app.py`.

The server sends only the generated scene to `127.0.0.1:11434/api/generate`. A usable sentence is appended to the story and the response reports `source: "ollama"`. A six-second socket timeout, unavailable model or rejected output leaves the procedural brief intact. These checks limit format and size. A writer should still review the sentence for narrative consistency. Unset the variable for the default offline mode.

## Tests

With the virtual environment active, run the standard library test suite from the project root.

```bash
python -m unittest discover -v
```

The tests exercise all 20 theme and level pairs across full decks, both required phrases, strict field validation, malformed requests, concurrent draws, exact eviction order, local assets and mocked model responses. No live model is needed.

The optional browser smoke test starts a temporary loopback server and exercises the desktop and mobile layouts, generation, bookmarking, JSON downloads and API presets.

```bash
python -m pip install playwright
python -m playwright install chromium
python -m checks.browser_smoke
```

See [Quest checks](https://github.com/Navaneeth-007/startrail-quest-crafter/actions/workflows/tests.yml) for automated checks on each push.

## AI usage

- **OpenAI ChatGPT and Codex** assisted with requirements analysis, the generation algorithm, story text, Flask endpoints, HTML/CSS/JavaScript, tests, documentation and the GitHub workflow. Codex generated and edited substantial portions of the implementation.
- **OpenAI Image Generation** created the original fantasy landscape and theme illustrations. These were cropped and compressed to local WebP assets.
- **Verification and revisions** included running the Python tests, inspecting success and error payloads and checking JavaScript syntax. The implementation was revised to avoid a duplicated time constraint, keep previews out of server history, distinguish sample and generated results, and synchronize the controls when opening a quest.
- **Runtime AI** is optional. The model integration was tested with simulated successes, malformed replies and timeouts. The default path uses the procedural generator and makes no model call.
