# Contributing

Thanks for improving the AI-Powered Travel Planner Assistant. Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Setup

Use Python 3.11 or 3.12, fork the repository, clone your fork, and follow the [README quick start](README.md). The application is Streamlit; there is no Flask server or JavaScript build step.

Create a branch:
```sh
git checkout -b fix/my-change
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Demo mode does not require a Gemini key. For credentialed tests, configure a local .env or Streamlit secrets; never commit real credentials, personal trip details, or provider response logs.

## Submit changes

- Include a clear description and reproducible bug/feature test.
- Preserve offline demo mode and validate any changes to the agent response format.
- Run the tests, then open a pull request targeting main.
- For issues, include OS, Python version, reproduction steps, and sanitized errors.
- Do not claim that generated travel suggestions are verified inventory, fares, or bookings.

Contributions are licensed under the MIT license.
