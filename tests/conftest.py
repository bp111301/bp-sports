"""UI tests use explicit fixtures rather than contacting live score providers."""
import importlib.util
import pytest


@pytest.fixture(autouse=True)
def offline_default_live_scores(monkeypatch):
    # Pure persistence/correction jobs intentionally omit dashboard dependencies.
    # Their assertions still run; only the unrelated live-score fixture is absent.
    if importlib.util.find_spec('pandas') is not None:
        monkeypatch.setattr('live_scores.read_json',lambda url: {'events':[]})
