# modules/signals/sql/quote.py - SQL Quote Plugin
from modules.signal_plugin import SignalPlugin, Evidence
import re

class SQLQuotePlugin(SignalPlugin):
    id = "SQ_QUOTE_STATIC"
    name = "SQL String Quote (Static)"
    category = "sql_injection"
    weight = 0.85
    priority = 90
    
    def __init__(self, data_dir: str = "data"):
        super().__init__(data_dir)
        self.patterns = [
            (r"['\"]\s*(OR|AND)\s+['\"]", "logical_operator"),
            (r"['\"]\s*--", "comment_terminator"),
            (r"['\"]\s*;", "statement_terminator"),
        ]
    
    def extract(self, text: str):
        evidences = []
        for pattern, reason in self.patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                evidences.append(
                    Evidence(
                        signal_id=self.id,
                        value=match.group(0),
                        span=match.span(),
                        reason=reason,
                        confidence=self.weight
                    )
                )
        return evidences
