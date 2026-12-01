import pytest
from pydantic import ValidationError

from portfolio_iq.settings import Settings


def test_default_log_level(monkeypatch):
    monkeypatch.delenv("PIQ_LOG_LEVEL", raising=False)

    assert Settings(_env_file=None).log_level == "INFO"


def test_environment_overrides_dotenv(monkeypatch, tmp_path):
    monkeypatch.delenv("PIQ_LOG_LEVEL", raising=False)
    dotenv = tmp_path / ".env"
    dotenv.write_text("PIQ_LOG_LEVEL=WARNING\n", encoding="utf-8")

    assert Settings(_env_file=dotenv).log_level == "WARNING"

    monkeypatch.setenv("PIQ_LOG_LEVEL", "ERROR")
    assert Settings(_env_file=dotenv).log_level == "ERROR"


def test_invalid_log_level_is_rejected(monkeypatch):
    monkeypatch.setenv("PIQ_LOG_LEVEL", "INVALID")

    with pytest.raises(ValidationError, match="log_level"):
        Settings(_env_file=None)
