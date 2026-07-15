# modules/evidence_typer.py - Evidence Typing
import re
from typing import List, Dict, Any

class EvidenceTyper:
    def __init__(self):
        self.type_patterns = {
            "EXECUTION_CONFIRMED": [
                r"(?i)(executed|çalıştı|çalıştırıldı|ran|executed|worked|oldu|çalıştı)",
                r"(?i)(output|çıktı|döndü|returned|geldi|response|success)"
            ],
            "COMMAND_OUTPUT": [
                r"(?i)(uid=|gid=|www-data|root|admin|output|çıktı)",
                r"(?i)(command|komut|shell|exec|execute|çalıştır)"
            ],
            "TIME_DELAY": [
                r"(?i)(sleep|delay|bekle|wait|saniye|second|time|süre)",
                r"(?i)(slow|yavaş|gecikme|latency|gecikti)"
            ],
            "RESPONSE_CHANGE": [
                r"(?i)(farklı|different|changed|değişti|değişiklik|değişim)",
                r"(?i)(length|uzunluk|size|boyut|response|yanıt)"
            ],
            "RESPONSE_DIFFERENCE": [
                r"(?i)(farklı|different|changed|değişti|değişiklik)",
                r"(?i)(response|yanıt|cevap|dönüş|length|uzunluk)"
            ],
            "FILE_ACCESS": [
                r"(?i)(/etc/passwd|/etc/shadow|boot.ini|/var/log|/proc)",
                r"(?i)(file|dosya|read|okuma|access|erişim|okundu)"
            ],
            "METADATA_ACCESS": [
                r"(?i)(169\.254\.169\.254|metadata|meta-data|instance)",
                r"(?i)(/latest/meta-data/|/user-data/|credential)"
            ],
            "CREDENTIAL_RETURNED": [
                r"(?i)(credential|token|key|secret|password|şifre|anahtar)",
                r"(?i)(IAM|AWS|role|yetki|authorization|credential)"
            ],
            "ROLE_CHANGE": [
                r"(?i)(role|yetki|admin|user|privilege|yetkilendirme)",
                r"(?i)(changed|değiştir|değişti|bypass|atlandı|yükselt)"
            ],
            "UNAUTHORIZED_ACCESS": [
                r"(?i)(unauthorized|yetkisiz|access|erişim|bypass|atlandı)",
                r"(?i)(admin|panel|dashboard|yönetim|giriş)"
            ],
            "LDAP_CONNECTION": [
                r"(?i)(ldap://|jndi|lookup|directory|dizin|remote)",
                r"(?i)(remote|dış|external|connection|bağlantı|request)"
            ],
            "LOCATION_HASH_SOURCE": [
                r"(?i)(location\.hash|#|fragment|hash|url)",
                r"(?i)(source|kaynak|input|giriş|location)"
            ],
            "INNERHTML_SINK": [
                r"(?i)(innerHTML|innerHtml|outerHTML|html|dom)",
                r"(?i)(sink|write|yazma|render|göster|elem)"
            ],
            "EXPRESSION_EXECUTION": [
                r"(?i)(\{\{.*\}\}|\$\{.*\}|@\w+\.\w+)",
                r"(?i)(template|şablon|expression|ifade|eval)"
            ],
            "CODE_OUTPUT": [
                r"(?i)(output|çıktı|result|sonuç|response)",
                r"(?i)(eval|execute|çalıştır|run|çalıştı)"
            ],
            # Negative evidence
            "ENCODED_RESPONSE": [
                r"(?i)(encode|encoded|escape|escaped|sanitize|sanitized)",
                r"(?i)(html_escape|url_encode|json_encode)"
            ],
            "NO_EXECUTION": [
                r"(?i)(no execution|çalışmadı|did not work|no response)",
                r"(?i)(failed|başarısız|error|hata|invalid)"
            ],
            "WAF_BLOCK": [
                r"(?i)(waf|block|blocked|engellendi|denied|reddedildi)",
                r"(?i)(403|forbidden|yasak|access denied)"
            ],
            "SANITIZED_OUTPUT": [
                r"(?i)(sanitize|sanitized|temizle|temizlen|filter|filtered)",
                r"(?i)(strip|remove|kaldır|sil|clean)"
            ],
            "HTML_ESCAPED": [
                r"(?i)(html escape|html_escape|escape|escaped)",
                r"(?i)(&lt;|&gt;|&amp;|&#x)"
            ],
            "INPUT_VALIDATION": [
                r"(?i)(validate|validation|validated|doğrula|doğrulandı)",
                r"(?i)(check|kontrol|verified|onaylandı)"
            ],
            "ACCESS_DENIED": [
                r"(?i)(access denied|erişim engellendi|yetkisiz)",
                r"(?i)(403|401|forbidden|red)"
            ],
            "NETWORK_TIMEOUT": [
                r"(?i)(timeout|zaman aşımı|gecikme|latency)",
                r"(?i)(connection timeout|bağlantı zaman aşımı)"
            ],
            "STATIC_RESPONSE": [
                r"(?i)(static|sabit|değişmez|aynı|same)",
                r"(?i)(no change|değişiklik yok)"
            ],
            "NO_REFLECTION": [
                r"(?i)(no reflection|yansıma yok|reflected)",
                r"(?i)(output not shown|gösterilmedi)"
            ],
            "AUTH_VALIDATED": [
                r"(?i)(auth validated|auth verified|imza doğrulandı)",
                r"(?i)(signature valid|token valid|geçerli token)"
            ]
        }
    
    def type_evidence(self, text: str) -> List[str]:
        """Text'ten evidence type'ları çıkar"""
        found_types = []
        for ev_type, patterns in self.type_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    found_types.append(ev_type)
                    break
        return found_types
