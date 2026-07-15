# modules/signals/jwt/none_alg.py - JWT None Algorithm Plugin
from modules.signal_plugin import SignalPlugin, Evidence
import re

class JWTNoneAlgPlugin(SignalPlugin):
    id = "JWT_NONE"
    name = "JWT None Algorithm"
    category = "auth_bypass"
    weight = 0.85
    priority = 75
    
    def extract(self, text: str):
        evidences = []
        jwt_pattern = r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+'
        
        for match in re.finditer(jwt_pattern, text):
            token = match.group(0)
            if 'none' in token.lower() or 'alg' in token.lower():
                evidences.append(
                    Evidence(
                        signal_id=self.id,
                        value=token[:50],
                        span=match.span(),
                        reason="none_algorithm",
                        confidence=0.85
                    )
                )
        return evidences
