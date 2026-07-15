# modules/evidence_extractor.py - Signal vs Runtime Evidence Extractor
import re
from typing import List, Dict, Any, Tuple

class EvidenceExtractor:
    def __init__(self):
        # RUNTIME EVIDENCE - Action-based patterns
        self.runtime_patterns = {
            "RESPONSE_DELAY_OBSERVED": [
                r"response.*?delay|gecikti|bekledi|wait|saniye.*?bekledi",
                r"yanıt.*?gecikti|cevap.*?saniye|sure.*?uzadı"
            ],
            "COMMAND_OUTPUT_RECEIVED": [
                r"cıktı.*?döndü|output.*?returned|uid=|www-data|root",
                r"komut.*?calıstı|command.*?executed|shell.*?output"
            ],
            "CREDENTIAL_OBTAINED": [
                r"credential.*?alındı|token.*?döndü|anahtar.*?geldi",
                r"IAM.*?credential|role.*?returned|password.*?received"
            ],
            "DIRECTORY_READ_SUCCESS": [
                r"dosya.*?okundu|file.*?read|passwd.*?okundu",
                r"directory.*?accessed|erisim.*?basarılı"
            ],
            "TOKEN_ACCEPTED": [
                r"token.*?kabul|jwt.*?gecerli|bearer.*?basarılı",
                r"authorization.*?success|yetki.*?dogrulandı"
            ],
            "SCRIPT_EXECUTED": [
                r"script.*?calıstı|javascript.*?executed|alert.*?calıstı",
                r"onerror.*?fired|onload.*?triggered|popup.*?opened"
            ],
            "LDAP_CALLBACK_RECEIVED": [
                r"ldap.*?baglantı|jndi.*?callback|dıs.*?istegi.*?yapıldı",
                r"remote.*?connection.*?received|lookup.*?callback"
            ],
            "ROLE_CHANGED": [
                r"role.*?degisti|yetki.*?yukseldi|admin.*?oldu",
                r"privilege.*?escalated|user.*?admin.*?changed"
            ],
            "ALERT_FIRED": [
                r"alert.*?calıstı|popup.*?opened|pencere.*?acıldı",
                r"javascript.*?alert.*?executed"
            ],
            "ONERROR_FIRED": [
                r"onerror.*?fired|hata.*?tetiklendi|img.*?onerror",
                r"error.*?triggered|payload.*?executed"
            ],
            "DATABASE_ERROR_RETURNED": [
                r"database error|sql.*?error|hata.*?döndü|error.*?near",
                r"veritabanı.*?hatası|db.*?error"
            ],
            "METADATA_ACCESS_SUCCESS": [
                r"metadata.*?erisim|meta-data.*?alındı|instance.*?bilgisi",
                r"169\.254\.169\.254.*?success|aws.*?metadata"
            ],
            "IAM_CREDENTIAL_RETURNED": [
                r"IAM.*?credential|role.*?döndü|credential.*?obtained",
                r"aws.*?key|secret.*?access.*?key"
            ]
        }
        
        # SIGNAL EVIDENCE - Payload-based patterns
        self.signal_patterns = {
            "SQ_QUOTE": [r"['\"]"],
            "SQ_LOGIC": [r"(?i)(OR|AND)\s+[0-9'\"']+=|--|#"],
            "UNION_SELECT": [r"(?i)UNION\s+SELECT"],
            "SLEEP_FUNCTION": [r"(?i)SLEEP\s*\(|WAITFOR\s+DELAY"],
            "XS_TAG": [r"<(script|img|svg|iframe)[^>]*>"],
            "XS_PROTO": [r"(?i)javascript:|data:text/html"],
            "CI_PIPE": [r"[;&|`]"],
            "JNDI_LOOKUP": [r"\$\{jndi:|ldap://|rmi://"],
            "INTERNAL_IP": [r"169\.254\.|192\.168\.|10\."],
            "METADATA_ENDPOINT": [r"/latest/meta-data/|/user-data/"],
            "PT_DOTDOT": [r"\.\./"],
            "TRUST_BOUNDARY": [r"(?i)Bearer|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"]
        }
        
        # NEGATIVE EVIDENCE
        self.negative_patterns = {
            "ENCODED_RESPONSE": [
                r"encode.*?döndü|encoded.*?response|escape.*?edildi"
            ],
            "ESCAPED_RESPONSE": [
                r"&lt;|&gt;|&amp;|escape.*?yapıldı"
            ],
            "HTTP_403": [
                r"403|forbidden|yasak|erisim engellendi"
            ],
            "HTTP_404": [
                r"404|not found|bulunamadı"
            ],
            "SANITIZED_OUTPUT": [
                r"temizlendi|sanitize|filter.*?edildi|strip.*?edildi"
            ],
            "WAF_BLOCKED": [
                r"waf|blocked|engellendi|reddedildi|denied"
            ],
            "NO_EXECUTION": [
                r"calısmadı|did not work|no response|basarsız|failed"
            ],
            "DOCUMENTATION_ONLY": [
                r"ornek|example|sample|egitim|training|demo|docs"
            ],
            "README_EXAMPLE": [
                r"README|readme|belge|document"
            ],
            "TUTORIAL_SAMPLE": [
                r"tutorial|rehber|guide|ogretici|learn"
            ]
        }
    
    def extract_runtime(self, text: str) -> List[str]:
        """Runtime evidence'ları çıkar - Action-based"""
        found = []
        for ev_type, patterns in self.runtime_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    found.append(ev_type)
                    break
        return found
    
    def extract_signal(self, text: str) -> List[str]:
        """Signal evidence'ları çıkar - Payload-based"""
        found = []
        for ev_type, patterns in self.signal_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    found.append(ev_type)
                    break
        return found
    
    def extract_negative(self, text: str) -> List[str]:
        """Negative evidence'ları çıkar"""
        found = []
        for ev_type, patterns in self.negative_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    found.append(ev_type)
                    break
        return found
    
    def extract_all(self, text: str) -> Dict[str, List[str]]:
        """Tüm evidence'ları çıkar"""
        return {
            "runtime": self.extract_runtime(text),
            "signal": self.extract_signal(text),
            "negative": self.extract_negative(text)
        }
