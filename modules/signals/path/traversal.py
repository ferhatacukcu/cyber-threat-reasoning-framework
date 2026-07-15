# modules/signals/path/traversal.py - Path Traversal Plugin
from modules.signal_plugin import SignalPlugin, Evidence
import re

class PathTraversalPlugin(SignalPlugin):
    id = "PT_DOTDOT"
    name = "Path Traversal"
    category = "path_traversal"
    weight = 0.9
    priority = 80
    
    patterns = [
        (r"\.\./\.\./", "double_dot_slash"),
        (r"\.\.\\\.\.\\", "double_dot_backslash"),
        (r"/etc/passwd", "etc_passwd"),
        (r"/etc/shadow", "etc_shadow"),
        (r"/windows/system32", "windows_system32"),
        (r"\.\./\.\./\.\./", "triple_dot"),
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
