import pickle
from pathlib import Path
from typing import Any, Dict

STATE_FILE = Path("agent_state.pkl")


def load_agent_state() -> Dict[str, Any]:
    if not STATE_FILE.exists():
        return {}
    try:
        with STATE_FILE.open("rb") as handle:
            return pickle.load(handle)
    except Exception:
        return {}


def save_agent_state(state: Dict[str, Any]) -> None:
    with STATE_FILE.open("wb") as handle:
        pickle.dump(state, handle)
