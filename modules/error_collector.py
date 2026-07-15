import json
import os
import hashlib
from datetime import datetime

class ErrorCollector:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        self.error_log_path = os.path.join(log_dir, "error_log.json")
        self.errors = []
        
        # Log klasörünü oluştur
        os.makedirs(log_dir, exist_ok=True)
        self.load()
    
    def load(self):
        if os.path.exists(self.error_log_path):
            with open(self.error_log_path, "r", encoding="utf-8") as f:
                self.errors = json.load(f)
    
    def save(self):
        with open(self.error_log_path, "w", encoding="utf-8") as f:
            json.dump(self.errors, f, indent=2, ensure_ascii=False)
    
    def add_error(self, signal_id, text, expected, actual, reason=""):
        # Aynı hata zaten var mı kontrol et
        for existing in self.errors:
            if (existing["signal_id"] == signal_id and 
                existing["expected"] == expected and 
                existing["reason"] == reason):
                return existing["id"]
        
        error_id = hashlib.md5(f"{signal_id}{text}{datetime.now()}".encode()).hexdigest()[:8]
        
        error_entry = {
            "id": error_id,
            "signal_id": signal_id,
            "text": text[:200],
            "expected": expected,
            "actual": actual,
            "reason": reason,
            "timestamp": datetime.now().isoformat(),
            "status": "pending"
        }
        self.errors.append(error_entry)
        self.save()
        return error_id
    
    def get_error_rate(self, signal_id=None):
        if signal_id:
            relevant = [e for e in self.errors if e["signal_id"] == signal_id]
        else:
            relevant = self.errors
        if not relevant:
            return 0.0
        reviewed = [e for e in relevant if e["status"] == "reviewed"]
        return len(reviewed) / len(relevant) if relevant else 0.0
    
    def get_high_error_signals(self, threshold=0.3):
        signal_stats = {}
        for e in self.errors:
            signal_stats[e["signal_id"]] = signal_stats.get(e["signal_id"], 0) + 1
        high_error = []
        for signal_id, count in signal_stats.items():
            rate = self.get_error_rate(signal_id)
            if rate > threshold:
                high_error.append({"signal_id": signal_id, "error_rate": rate, "count": count})
        return sorted(high_error, key=lambda x: x["error_rate"], reverse=True)
    
    def get_pending_errors(self):
        seen = set()
        unique_errors = []
        for e in self.errors:
            if e["status"] == "pending":
                key = (e["signal_id"], e["reason"])
                if key not in seen:
                    seen.add(key)
                    unique_errors.append(e)
        return unique_errors
    
    def get_warnings(self):
        return [e for e in self.errors if e.get("severity") == "warning"]
    
    def mark_reviewed(self, error_id, fix_applied=False):
        for e in self.errors:
            if e["id"] == error_id:
                e["status"] = "reviewed"
                e["fix_applied"] = fix_applied
                self.save()
                return True
        return False
    
    def generate_report(self):
        report = {
            "total_errors": len(self.errors),
            "pending": len(self.get_pending_errors()),
            "high_error_signals": self.get_high_error_signals(threshold=0.3),
            "signal_error_counts": {}
        }
        for e in self.errors:
            sig = e["signal_id"]
            report["signal_error_counts"][sig] = report["signal_error_counts"].get(sig, 0) + 1
        return report

if __name__ == "__main__":
    collector = ErrorCollector()
    report = collector.generate_report()
    print(json.dumps(report, indent=2, ensure_ascii=False))
