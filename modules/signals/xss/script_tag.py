# modules/signals/xss/script_tag.py - XSS Script Tag Plugin
from modules.signal_plugin import SignalPlugin, Evidence
import re

class XSSScriptTagPlugin(SignalPlugin):
    id = "XS_TAG"
    name = "XSS Script Tag"
    category = "xss"
    weight = 0.9
    priority = 85
    
    patterns = [
        (r"<script[^>]*>.*?</script>", "script_tag"),
        (r"<[a-z]+[^>]*onerror\s*=\s*['\"]?alert", "event_handler"),
        (r"<[a-z]+[^>]*onload\s*=\s*['\"]?alert", "event_handler"),
        (r"<iframe[^>]*src\s*=\s*['\"]?javascript:", "iframe_xss"),
        (r"<svg[^>]*onload\s*=\s*['\"]?alert", "svg_xss"),
    ]
    
    def extract(self, text: str):
        evidences = []
        for pattern, reason in self.patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE | re.DOTALL):
                evidences.append(
                    Evidence(
                        signal_id=self.id,
                        value=match.group(0)[:100],
                        span=match.span(),
                        reason=reason,
                        confidence=self.weight
                    )
                )
        return evidences
