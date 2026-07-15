# modules/signals/ssrf/metadata.py - SSRF Plugin
from modules.signal_plugin import SignalPlugin, Evidence
import re

class SSRFMetadataPlugin(SignalPlugin):
    id = "METADATA_ENDPOINT"
    name = "SSRF Metadata Endpoint"
    category = "ssrf"
    weight = 0.9
    priority = 75
    
    patterns = [
        (r"169\.254\.169\.254", "aws_metadata"),
        (r"metadata\.google\.internal", "gcp_metadata"),
        (r"169\.254\.169\.254/latest/meta-data", "aws_metadata_path"),
        (r"127\.0\.0\.1", "localhost"),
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
