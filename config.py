"""Resolve Streamlit secrets, environment variables, and a local .env file."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from dotenv import dotenv_values
import streamlit as st

DEFAULT_MODEL = "gemini-3.5-flash-lite"
PLACEHOLDERS = {"", "demo", "placeholder", "your_api_key_here", "your_gemini_api_key"}


class Config:
    """Immutable-by-convention settings; never log the API key or input."""

    def __init__(self, *, secrets=None, environ=None, dotenv_path=None) -> None:
        env = os.environ if environ is None else environ
        if secrets is None:
            try:
                secrets = dict(st.secrets)
            except FileNotFoundError:
                secrets = {}
        path = Path(dotenv_path) if dotenv_path is not None else Path(__file__).with_name(".env")
        local = dotenv_values(path) if path.is_file() else {}

        def setting(name, default=None):
            for source in (secrets, env, local):
                if name in source and source[name] is not None:
                    return source[name]
            return default

        raw_key = str(setting("GEMINI_API_KEY", "")).strip()
        self._api_key = None if raw_key.casefold() in PLACEHOLDERS else raw_key
        flag = setting("DEMO_MODE")
        if flag is None:
            self._demo_mode = not bool(self._api_key)
        elif isinstance(flag, bool):
            self._demo_mode = flag
        elif str(flag).strip().casefold() in {"true", "1", "yes", "on"}:
            self._demo_mode = True
        elif str(flag).strip().casefold() in {"false", "0", "no", "off"}:
            self._demo_mode = False
        else:
            raise ValueError("DEMO_MODE must be true or false.")

        self._model_name = str(setting("GEMINI_MODEL", DEFAULT_MODEL)).strip()
        if not self._model_name:
            raise ValueError("GEMINI_MODEL must not be empty.")
        self._max_retries = self._integer(setting("MAX_RETRIES", 3), "MAX_RETRIES", 1, 5)
        self._timeout = self._integer(setting("TIMEOUT", 60), "TIMEOUT", 5, 180)

    @staticmethod
    def _integer(value, name, lower, upper):
        try:
            if isinstance(value, bool) or isinstance(value, float):
                raise ValueError
            number = int(value)
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be an integer.") from None
        if not lower <= number <= upper:
            raise ValueError(f"{name} must be between {lower} and {upper}.")
        return number

    @property
    def api_key(self) -> Optional[str]:
        return self._api_key

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    def max_retries(self) -> int:
        return self._max_retries

    @property
    def timeout(self) -> int:
        return self._timeout

    @property
    def demo_mode(self) -> bool:
        return self._demo_mode

    def validate(self) -> bool:
        if not self.demo_mode and not self.api_key:
            raise ValueError("Live AI mode requires GEMINI_API_KEY. Set DEMO_MODE=true to use the offline demonstration.")
        return True


def get_config() -> Config:
    """Read settings afresh without mutable shared demo-state across sessions."""
    return Config()
