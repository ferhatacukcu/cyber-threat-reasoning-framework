# source_classifier.py - Metnin kaynak türünü belirle (Log vs Döküman)

import re

class SourceClassifier:
    def __init__(self):
        # Döküman (eğitim, makale, writeup) anahtar kelimeleri
        self.doc_keywords = [
            "açıklama", "bölüm", "laboratuvar", "öğrenin", "eğitim",
            "nedir", "nasıl", "örnek", "kullanım", "rehber",
            "PortSwigger", "Web Security Academy", "Burp Suite",
            "öğreneceksiniz", "anlatıyor", "amacıyla", "ders"
        ]
        # Log (saldırı, log, rapor) anahtar kelimeleri
        self.log_keywords = [
            "HTTP", "GET", "POST", "request", "response", "status",
            "IP", "port", "connection", "socket", "error",
            "202", "404", "500", "200", "302",
            "hata", "başarısız", "engellendi", "izin verildi"
        ]
    
    def classify(self, text):
        """Metnin kaynak türünü belirle"""
        text_lower = text.lower()
        
        doc_score = sum(1 for k in self.doc_keywords if k in text_lower)
        log_score = sum(1 for k in self.log_keywords if k in text_lower)
        
        # Uzun metinlerde eğitim dokümanı olma ihtimali yüksek
        if len(text) > 500:
            doc_score += 1
        
        if doc_score > log_score and doc_score > 2:
            return "documentation"
        elif log_score > doc_score and log_score > 2:
            return "log"
        else:
            return "unknown"

if __name__ == "__main__":
    classifier = SourceClassifier()
    
    # Test: eğitim metni
    doc_text = "SQL enjeksiyonu nedir? Bu bölümde öğreneceksiniz..."
    print(f"Doc: {classifier.classify(doc_text)}")
    
    # Test: log metni
    log_text = "GET /login HTTP/1.1 404 Not Found"
    print(f"Log: {classifier.classify(log_text)}")
