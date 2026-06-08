import json
from pathlib import Path
from typing import Any, Dict


class E2BSandbox:
    def __init__(self, state_file: str = "e2b_sandbox_state.json") -> None:
        self.state_path = Path(state_file)
        self.state: Dict[str, Any] = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        if not self.state_path.exists():
            return {"namespace": {}, "history": []}
        try:
            with self.state_path.open("r", encoding="utf-8") as handle:
                return json.load(handle)
        except Exception:
            return {"namespace": {}, "history": []}

    def _save_state(self) -> None:
        with self.state_path.open("w", encoding="utf-8") as handle:
            json.dump(self.state, handle, indent=2)

    def run(self, code: str) -> Dict[str, Any]:
        safe_globals = {
            "__builtins__": {
                "len": len,
                "min": min,
                "max": max,
                "sum": sum,
                "sorted": sorted,
                "list": list,
                "dict": dict,
                "float": float,
                "int": int,
                "str": str,
                "bool": bool,
                "print": print,
            }
        }
        local_namespace = self.state.get("namespace", {})
        try:
            exec(code, safe_globals, local_namespace)
            result = {"namespace": local_namespace, "status": "success"}
        except Exception as exc:
            result = {"error": str(exc), "status": "failure"}
        self.state["namespace"] = local_namespace
        self.state.setdefault("history", []).append({"code": code, "result": result})
        self._save_state()
        return result
