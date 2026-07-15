# dynamic_data_manager.py - Dinamik veri yönetimi (eski veriler kaybolmaz)

import json
import os
import shutil
from datetime import datetime

class DynamicDataManager:
    def __init__(self, data_dir="data", processed_dir="processed"):
        self.data_dir = data_dir
        self.processed_dir = processed_dir
        self.version_file = os.path.join(processed_dir, "dataset_versions.json")
        self.load_versions()
    
    def load_versions(self):
        if os.path.exists(self.version_file):
            with open(self.version_file, "r", encoding="utf-8") as f:
                self.versions = json.load(f)
        else:
            self.versions = {"current_version": 1, "versions": []}
    
    def save_versions(self):
        os.makedirs(self.processed_dir, exist_ok=True)
        with open(self.version_file, "w", encoding="utf-8") as f:
            json.dump(self.versions, f, indent=2, ensure_ascii=False)
    
    def backup_dataset(self, dataset_path="processed/dataset.jsonl"):
        if os.path.exists(dataset_path):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"processed/backup/dataset_{timestamp}.jsonl"
            os.makedirs("processed/backup", exist_ok=True)
            shutil.copy(dataset_path, backup_path)
            
            self.versions["versions"].append({
                "version": len(self.versions["versions"]) + 1,
                "timestamp": timestamp,
                "backup_path": backup_path,
                "size_kb": os.path.getsize(dataset_path) / 1024
            })
            self.save_versions()
            return backup_path
        return None
    
    def merge_datasets(self, new_dataset_path="processed/dataset.jsonl", old_dataset_path=None):
        all_entries = []
        seen_hashes = set()
        
        if old_dataset_path and os.path.exists(old_dataset_path):
            with open(old_dataset_path, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        h = entry.get("hash")
                        if h and h not in seen_hashes:
                            seen_hashes.add(h)
                            all_entries.append(entry)
                    except:
                        pass
        
        if os.path.exists(new_dataset_path):
            with open(new_dataset_path, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        h = entry.get("hash")
                        if h and h not in seen_hashes:
                            seen_hashes.add(h)
                            all_entries.append(entry)
                    except:
                        pass
        
        merged_path = "processed/merged_dataset.jsonl"
        with open(merged_path, "w", encoding="utf-8") as f:
            for entry in all_entries:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        
        print(f"[MERGED] {len(all_entries)} kayit, {merged_path}")
        return merged_path

if __name__ == "__main__":
    dm = DynamicDataManager()
    dm.backup_dataset()
    print("Version info:", dm.versions)
