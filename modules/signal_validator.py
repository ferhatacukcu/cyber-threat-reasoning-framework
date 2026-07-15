# modules/signal_validator.py - Context-aware validation
import re
import os
import json

class SignalValidator:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        
        # False positive kuralları
        self.false_positive_rules = {
            "SQ_QUOTE": [
                # JWT token - KESİN ÇÖZÜM
                (r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', "JWT token"),
                # SSRF metadata
                (r'169\.254\.169\.254', "SSRF metadata"),
                # Log4j
                (r'\$\{jndi:', "Log4j"),
                # XSS
                (r'<script>|javascript:', "XSS"),
                # URL içinde tek tırnak (false positive)
                (r'https?://[^\s]*\'[^\s]*', "URL with quote"),
            ]
        }
        
        # Özel context kuralları - tam eşleşme
        self.context_rules = {
            "SQ_QUOTE": {
                "jwt": r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',
                "ssrf": r'169\.254\.169\.254',
                "log4j": r'\$\{jndi:',
                "xss": r'<script>|javascript:'
            }
        }
    
    def validate_signal(self, signal_id, text):
        """Sinyal doğrulama - context-aware"""
        
        # SQ_QUOTE için özel kontrol
        if signal_id == "SQ_QUOTE":
            # JWT token kontrolü - ÖNCELİKLİ
            if re.search(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', text, re.IGNORECASE):
                return {"valid": False, "reason": "FP: JWT token context - SQ_QUOTE false positive"}
            
            # SSRF metadata kontrolü
            if re.search(r'169\.254\.169\.254', text):
                return {"valid": False, "reason": "FP: SSRF metadata context - SQ_QUOTE false positive"}
            
            # Log4j kontrolü
            if re.search(r'\$\{jndi:', text):
                return {"valid": False, "reason": "FP: Log4j context - SQ_QUOTE false positive"}
            
            # XSS kontrolü
            if re.search(r'<script>|javascript:', text, re.IGNORECASE):
                return {"valid": False, "reason": "FP: XSS context - SQ_QUOTE false positive"}
        
        # TRUST_BOUNDARY için özel kontrol
        if signal_id == "TRUST_BOUNDARY":
            # JWT token varsa TRUST_BOUNDARY geçerli
            if re.search(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', text):
                return {"valid": True, "reason": "JWT token detected - TRUST_BOUNDARY valid"}
        
        return {"valid": True, "reason": "OK"}
