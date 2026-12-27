# Offline demo mode

Install the dependencies and launch the app as described in [README.md](README.md). No API key is required. When no valid key and no explicit mode are configured, demo mode is selected automatically.

To force demo mode, copy `.env.example` to `.env` and set `DEMO_MODE=true`, or set `DEMO_MODE = true` in Streamlit secrets. Streamlit secrets override OS environment variables and the local .env file.

1. Open http://localhost:8501.
2. Click **Fill with Sample Data (Paris)**.
3. Click **Plan My Trip**.
4. Inspect the five-day itinerary, recommendations and exports.
5. Try your own destination or **Clear Form**.

The demo uses keyword extraction and illustrative local templates, not live travel data, verified businesses, or real Gemini calls. It is intended for evaluating the interface and workflow.

Run the offline regression suite with `python -m unittest discover -s tests -v`. To enable real Gemini-generated suggestions, follow the AI mode instructions in [README.md](README.md).
