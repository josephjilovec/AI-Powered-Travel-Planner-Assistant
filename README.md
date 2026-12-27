# AI-Powered Travel Planner Assistant

A Streamlit application that coordinates three agents to turn your destination, travel dates, budget, interests, dietary needs and accessibility requirements into personalized travel ideas and a day-by-day itinerary.

- **Preference agent:** extracts structured preferences from free text and merges them with your selections.
- **Recommendation agent:** suggests attractions, accommodation types/areas, dining and transportation.
- **Itinerary agent:** produces a complete, consecutively numbered schedule with dates, activities and notes.
- **Offline demo:** runs without external API credentials.
- **Exports:** download the itinerary as Markdown or the full structured trip as JSON.

The demo uses illustrative templates. AI mode generates suggestions with Google Gemini, not live searches or confirmed reservations. It does **not** retrieve current flight/hotel inventory or verify prices, opening hours, dietary certification, accessibility or travel requirements. Check official providers before booking.

## Quick start (no API key required)

Install [Python 3.11 or 3.12](https://www.python.org/downloads/) and optionally [Git](https://git-scm.com/downloads).

Clone the repository or use **Code → Download ZIP** on GitHub and extract the project.

```sh
git clone https://github.com/josephjilovec/AI-Powered-Travel-Planner-Assistant.git
cd AI-Powered-Travel-Planner-Assistant
python -m venv .venv
```

Activate the environment:

| Windows PowerShell | macOS / Linux |
| --- | --- |
| `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` wherever the commands below use `python`. On macOS/Linux use `python3` to create your environment if necessary.

```sh
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Open [http://localhost:8501](http://localhost:8501). No key is required: the app automatically enables demo mode when no API key or explicit mode is configured. Click **Fill with Sample Data (Paris)**, then **Plan My Trip**. You should see five complete days, relevant preferences, recommendations, and export buttons. **Clear Form** resets both inputs and the current plan.

Stop the server with Ctrl+C. If the port is busy, use `python -m streamlit run streamlit_app.py --server.port 8502`.

## Enable AI mode (optional)

1. Obtain your own Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey). API access, quotas and charges depend on your project.
2. Copy `.env.example` to `.env` in the project root and edit it:

```dotenv
DEMO_MODE=false
GEMINI_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

3. Restart the application using the same Streamlit command. The banner should show AI mode. Set `DEMO_MODE=true` to return to the offline demo.

Alternatively, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, set `DEMO_MODE = false` and add `GEMINI_API_KEY = "your_actual_key_here"`. Both actual secrets files are ignored by Git. Never commit or share keys.

Configuration precedence is Streamlit secrets, then OS environment variables, then `.env`. Explicit `DEMO_MODE=false` with a missing or placeholder key shows a configuration error instead of silently switching modes.

| Setting | Default | Description |
| --- | --- | --- |
| `DEMO_MODE` | auto | True = offline sample data; false = Gemini mode; omitted = auto |
| `GEMINI_API_KEY` | none | Required for AI mode |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Configurable supported text model; see [Google model catalog](https://ai.google.dev/gemini-api/docs/models) |
| `MAX_RETRIES` | 3 | Total attempts for transient errors, 1–5 |
| `TIMEOUT` | 60 | Per-request timeout in seconds, 5–180 |

The app uses the supported [Google Gen AI SDK](https://ai.google.dev/gemini-api/docs/migrate) and validated structured responses. Each AI trip normally makes three model calls. If Gemini returns invalid or incomplete output, the app reports the problem rather than fabricating additional days. Rate limits or authentication errors are also reported without exposing provider response bodies.

## Plan a trip

Enter a destination and optionally departure city, start date, total budget in USD, and preferences. The duration limit is 30 days per plan to keep response size and cost practical; split longer journeys into multiple plans. The free-text preference box is optional. You can combine it with structured choices.

On completion, open **View Itinerary** to revisit the current session's trip. Download the Markdown itinerary or JSON plan for long-term storage. In AI mode, all output is advisory and unverified; review travel information, allergies, dietary certification, mobility requirements and booking conditions with relevant providers.

## Privacy

The app does not persist trip input to a database or shared result cache. Trip data lives in the current Streamlit session, and exports are user-initiated. In AI mode, the provided trip details are sent to Google Gemini; Google and the hosting platform have their own policies. Do not provide sensitive information beyond what is necessary for your plan.

## Deploy to Streamlit Community Cloud

See [DEPLOYMENT.md](DEPLOYMENT.md) for deployment instructions and configuration. Use `streamlit_app.py` as the main file, choose Python 3.12, and set `DEMO_MODE = true` in app secrets for a public demonstration without API usage. If enabling live AI on a public site, monitor quotas and billing, and consider access controls; any visitor can trigger requests on the configured project's key.

## Development and tests

From the repository root, after installing requirements:

```sh
python -m unittest discover -s tests -v
python -m pip check
```

The tests run without real API credentials. They exercise configuration precedence, preference merging, validation, dated itineraries, exports, malformed AI results, retries, all three SDK requests using a mock HTTP transport, and the actual Streamlit form, navigation and reset. GitHub Actions runs the suite on Windows, macOS and Linux with Python 3.11 and 3.12. For a credentialed smoke test, enable AI mode and plan a short trip using your own key; check the API quota dashboard and inspect all recommendations.

## Project structure

```text
streamlit_app.py         Streamlit entry point
config.py                configuration and credentials
src/orchestrator.py      three-agent coordination
src/agents/              preference, recommendation and itinerary agents
utils/                   API adapter, validators, structured results, demo and export
components/              Streamlit UI
tests/                   offline regression and app tests
.streamlit/              deployment configuration and secrets template
```

Older implementation summaries in the repository describe historical versions; this README, [DEMO_MODE.md](DEMO_MODE.md), and [DEPLOYMENT.md](DEPLOYMENT.md) describe the current application.

## License

MIT. See [LICENSE](LICENSE) and [CONTRIBUTING.md](CONTRIBUTING.md).
