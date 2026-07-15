# modules/signals/command/pipe.py - Command Injection Plugin
from modules.signal_plugin import SignalPlugin, Evidence
import re

class CommandPipePlugin(SignalPlugin):
    id = "CI_PIPE"
    name = "Command Injection Pipe"
    category = "command_injection"
    weight = 0.9
    priority = 95
    
    patterns = [
        (r"\|\s*(whoami|id|cat|echo|ls|dir)", "pipe_command"),
        (r";\s*(whoami|id|cat|echo|ls|dir)", "semicolon_command"),
        (r"&&\s*(whoami|id|cat|echo)", "and_command"),
        (r"\|\|\s*(whoami|id)", "or_command"),
        (r"`.*`", "backtick_command"),
        (r"\$\(.*\)", "subshell_command"),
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
