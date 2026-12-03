"""Regression: the project was migrated from Groq to Google Gemini.

No application, config or documentation file may still refer to Groq
(for example the old GROQ_KEY variable or the groq package). The tests/
folder is skipped because some tests check that the old name is absent.
"""

from pathlib import Path

import pytest

from fitness_coach.i18n import TEXTS

ROOT = Path(__file__).resolve().parent.parent
CHECKED_SUFFIXES = {".py", ".md", ".txt", ".toml", ".yml", ".yaml", ".example", ".ini", ".cfg"}
SKIPPED_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "tests"}


def project_files():
    for path in ROOT.rglob("*"):
        if any(part in SKIPPED_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.is_file() and (path.suffix in CHECKED_SUFFIXES or path.name == ".env.example"):
            yield path


def test_no_groq_references_in_project_files():
    offenders = [
        str(path.relative_to(ROOT))
        for path in project_files()
        if "groq" in path.read_text(encoding="utf-8", errors="ignore").lower()
    ]
    assert offenders == []


def test_requirements_use_gemini_sdk():
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "google-genai" in requirements


def test_env_example_uses_gemini_variables():
    env_example = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "GEMINI_API_KEY=" in env_example
    assert "TG_TOKEN=" in env_example


@pytest.mark.parametrize("language", list(TEXTS))
def test_missing_key_text_names_gemini(language):
    assert "GEMINI_API_KEY" in TEXTS[language]["missing_key"]


def test_bot_refuses_to_start_without_gemini_key(monkeypatch):
    pytest.importorskip("aiogram")
    pytest.importorskip("dotenv")
    import asyncio

    import main

    monkeypatch.setattr(main, "load_dotenv", lambda *a, **k: False)
    monkeypatch.setenv("TG_TOKEN", "123:fake-token-for-tests")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(SystemExit) as info:
        asyncio.run(main.main())
    assert "GEMINI_API_KEY" in str(info.value)
