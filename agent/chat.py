import os
import requests
from typing import Any, Dict, List


def _build_knowledge_text(state: Any) -> str:
    if state is None:
        return ""
    text_fragments = []
    if getattr(state, "dataset_path", None):
        text_fragments.append(f"Dataset path: {state.dataset_path}")
    if getattr(state, "summary", None):
        text_fragments.append(f"Summary: {state.summary}")
    if getattr(state, "correlation", None):
        text_fragments.append(f"Correlation keys: {list(state.correlation.keys())}")
    return "\n".join(text_fragments)


class ChatAgent:
    def __init__(self) -> None:
        self.api_key = os.getenv("GROQ_API_KEY")
        # self.project = os.getenv("GROQ_PROJECT")
        # self.engine = os.getenv("GROQ_ENGINE", "text-bison")

    def answer_question(self, question: str, state: Any) -> str:
        if self.api_key and self.project:
            try:
                return self._query_groq_cloud(question, state)
            except Exception:
                pass
        return self._fallback_answer(question, state)

    def _query_groq_cloud(self, question: str, state: Any) -> str:
        base_url = f"https://api.groq.cloud/v1/projects/{self.project}/engines/{self.engine}/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        prompt = f"You are a business intelligence assistant. Use the dataset knowledge to answer the question.\n\nDataset knowledge:\n{_build_knowledge_text(state)}\n\nQuestion: {question}\nAnswer:"
        payload = {
            "prompt": prompt,
            "max_tokens": 300,
            "temperature": 0.3,
        }
        response = requests.post(base_url, headers=headers, json=payload, timeout=20)
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict):
            if "completion" in data:
                return data["completion"]
            if "choices" in data and len(data["choices"]) > 0:
                return data["choices"][0].get("text", "")
        return "Groq Cloud returned an unexpected response format."

    def _fallback_answer(self, question: str, state: Any) -> str:
        if state is None:
            return "Please load a dataset first so I can answer your business strategy questions."
        summary = getattr(state, "summary", {}) or {}
        rows = summary.get("rows")
        cols = summary.get("columns")
        keys = summary.get("top_values", {}).keys()
        return (
            f"This environment is not configured for Groq Cloud. "
            f"Loaded dataset has {rows or 'unknown'} rows and {cols or 'unknown'} columns. "
            f"Key categorical columns include {', '.join(keys) if keys else 'none detected'}. "
            f"Ask a follow-up business question for insight from the current dataset." 
        )
