"""An unreachable model is not a failed attempt by Wesley."""

from unittest.mock import patch

import pytest

from holodeck import simulator
from holodeck.simulator import HolodeckSimulator, ModelUnavailableError


@pytest.fixture
def no_model(tmp_path, monkeypatch):
    monkeypatch.setattr(simulator, "FAILURE_DIR", tmp_path)
    monkeypatch.setattr(simulator, "WEAKNESS_MAP_PATH", tmp_path / "weakness_map.json")
    with patch("holodeck.simulator.call_ollama",
               return_value=("(Error: API=refused, CLI=not found)", 3)):
        yield tmp_path


def test_run_single_raises_and_logs_nothing(no_model):
    with pytest.raises(ModelUnavailableError):
        HolodeckSimulator().run_single("engine_diagnosis")
    assert list(no_model.iterdir()) == []


def test_session_stops_with_no_results(no_model):
    assert HolodeckSimulator().run_session(tasks=3) == []
    assert not list(no_model.glob("*.jsonl"))


def test_cli_exits_2_when_model_unreachable(no_model, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["holodeck", "--tasks", "2"])
    with pytest.raises(SystemExit) as exc:
        simulator.main()
    assert exc.value.code == 2
    assert "--dry-run" in capsys.readouterr().out
