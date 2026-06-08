from dataclasses import dataclass, field
from typing import Any, Dict, List

from .data_ingest import load_data
from .preprocessing import clean_data, preprocess_data
from .eda import build_chart_htmls, generate_correlations, generate_summary
from .persistence import load_agent_state, save_agent_state
from .chat import ChatAgent
from .e2b_sandbox import E2BSandbox


@dataclass
class AgentState:
    dataset_path: str = ""
    dataset: Any = None
    clean_df: Any = None
    preprocessed_df: Any = None
    summary: Dict[str, Any] = field(default_factory=dict)
    correlation: Dict[str, Any] = field(default_factory=dict)
    charts: List[str] = field(default_factory=list)
    current_phase: str = "phase1"
    chat_history: List[Dict[str, str]] = field(default_factory=list)
    last_question: str = ""
    last_answer: str = ""


class DataAnalystAgent:
    def __init__(self) -> None:
        self.chat_agent = ChatAgent()
        self.sandbox = E2BSandbox()
        self.agent_state = self._load_state()

    def _load_state(self) -> AgentState:
        raw_state = load_agent_state()
        return AgentState(**raw_state) if raw_state else AgentState()

    def _save_state(self) -> None:
        save_agent_state({
            "dataset_path": self.agent_state.dataset_path,
            "summary": self.agent_state.summary,
            "correlation": self.agent_state.correlation,
            "current_phase": self.agent_state.current_phase,
            "last_question": self.agent_state.last_question,
            "last_answer": self.agent_state.last_answer,
        })

    def process_dataset(self, dataset_path: str) -> AgentState:
        self.agent_state.dataset_path = dataset_path
        self.agent_state.current_phase = "phase1"
        self.agent_state.dataset = load_data(dataset_path)
        self.agent_state.clean_df = clean_data(self.agent_state.dataset)
        self.agent_state.preprocessed_df = preprocess_data(self.agent_state.clean_df)

        source = self.agent_state.preprocessed_df if self.agent_state.preprocessed_df is not None else self.agent_state.clean_df
        self.agent_state.summary = generate_summary(source)
        self.agent_state.correlation = generate_correlations(source)
        self.agent_state.charts = build_chart_htmls(source)

        self._save_state()
        return self.agent_state

    def transition_to_chat(self) -> AgentState:
        self.agent_state.current_phase = "phase2"
        self._save_state()
        return self.agent_state

    def answer_question(self, question: str) -> str:
        self.agent_state.last_question = question
        answer = self.chat_agent.answer_question(question, self.agent_state)
        self.agent_state.last_answer = answer
        self.agent_state.chat_history.append({"question": question, "answer": answer})
        self._save_state()
        return answer

    def run_sandbox_code(self, code: str) -> Dict[str, Any]:
        return self.sandbox.run(code)
