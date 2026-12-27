# Deploying the Travel Planner

The app is a single Streamlit Python service; no separate frontend or database is required.

## Local

Follow the installation instructions in [README.md](README.md). Use `python -m streamlit run streamlit_app.py`. The default browser URL is http://localhost:8501.

## Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub.
2. Create a new app, select `josephjilovec/AI-Powered-Travel-Planner-Assistant`, branch `main`, and main file `streamlit_app.py`.
3. Choose Python 3.12 in the advanced settings and deploy.
4. To use the offline demo, enter the following in **Settings → Secrets**:

```toml
DEMO_MODE = true
```

For a credentialed AI deployment, use your own Google AI Studio API key:

```toml
DEMO_MODE = false
GEMINI_API_KEY = "your_actual_key_here"
GEMINI_MODEL = "gemini-3.5-flash-lite"
MAX_RETRIES = 3
TIMEOUT = 60
```

Save the secrets and restart/reboot the app if needed. Never place the actual key in public source control. A public AI deployment allows visitors to make requests billed to your configured project. Use access controls or quotas and monitor spend; demo mode is recommended for an unrestricted portfolio demo.

## Verify

- Check the app loads and shows its mode banner.
- Submit the sample trip; verify all five days and export buttons.
- Try the navigation and Clear Form.
- In AI mode, perform a short test with an authorized key, verify quota and inspect the AI suggestions.
- Run the offline test suite locally (see README) before deploying a new branch.

The app does not provide live booking or inventory integrations. Independently verify any travel suggestions before booking.

## Troubleshooting

Read the Streamlit logs for startup or dependency issues. If using live AI, check the model name, Google project permissions and quotas. A missing credential in explicit AI mode produces a configuration error. Incorrect or incomplete model responses are surfaced as errors, not padded with empty itinerary days.
