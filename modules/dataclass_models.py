# modules/dataclass_models.py - Veri Modelleri

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

@dataclass
class Signal:
    id: str
    weight: float
    mechanism: str
    description: str
    evidence: Optional[str] = None
    strength: float = 0.5

@dataclass
class EpistemicScores:
    signal_entropy: float
    conflict_entropy: float
    mechanism_uncertainty: float
    combined_entropy: float

@dataclass
class ReasoningEntry:
    context: str
    input: str
    signals: List[Signal]
    flow_trace: List[str]
    reasoning_type: str
    epistemic_state: str
    epistemic_scores: EpistemicScores
    hypothesis_tree: Dict[str, Any] = field(default_factory=dict)
    reasoning_graph: Dict[str, Any] = field(default_factory=dict)
    confidence: str = "medium"
    source_type: str = "unknown"
    graph_confidence: float = 0.0
    hash: str = ""
    prev_hash: Optional[str] = None
    source_file: str = ""
    reasoning_score: float = 0.0
    quality_class: str = "medium"

    def to_dict(self):
        import json
        return json.loads(json.dumps(self, default=lambda o: o.__dict__, ensure_ascii=False))
