#!/usr/bin/env python3
# project_health_check.py - Proje Yapı ve Modül Sağlık Kontrolü (emojisiz)

import os
import sys
import json
import importlib
from pathlib import Path

class CyberDatasetHealthCheck:
    def __init__(self):
        self.root_dir = Path.cwd()
        self.errors = []
        self.warnings = []
        self.success = []
        self.checks_passed = 0
        self.checks_failed = 0

    def log_success(self, msg):
        self.success.append(msg)
        self.checks_passed += 1
        print(f"  [OK] {msg}")

    def log_error(self, msg):
        self.errors.append(msg)
        self.checks_failed += 1
        print(f"  [ERR] {msg}")

    def log_warning(self, msg):
        self.warnings.append(msg)
        print(f"  [WARN] {msg}")

    def print_header(self, title):
        print(f"\n{'='*70}")
        print(f"[CHECK] {title}")
        print(f"{'='*70}")

    def check_directories(self):
        self.print_header("KLASOR YAPISI KONTROLU")
        required_dirs = ["data", "logs", "modules", "raw", "processed", "raw_done"]
        for d in required_dirs:
            if os.path.isdir(d):
                self.log_success(f"{d}/ klasoru mevcut")
            else:
                self.log_error(f"{d}/ klasoru EKSIK!")

    def check_library_files(self):
        self.print_header("KUTUPHANE DOSYALARI KONTROLU (data/)")
        required_files = [
            "flow_templates.json",
            "signal_library.json",
            "hypothesis_templates.json",
            "signal_graph.json",
            "validator_config.json",
            "schema.json",
            "variations.json"
        ]
        data_dir = self.root_dir / "data"
        if not data_dir.exists():
            self.log_error("data/ klasoru bulunamadi")
            return

        for f in required_files:
            file_path = data_dir / f
            if file_path.exists():
                try:
                    with open(file_path, "r", encoding="utf-8") as fp:
                        json.load(fp)
                    self.log_success(f"{f} mevcut ve gecerli JSON")
                except json.JSONDecodeError as e:
                    self.log_error(f"{f} BOZUK JSON! - {e}")
                except Exception as e:
                    self.log_error(f"{f} okunami - {e}")
            else:
                self.log_error(f"{f} EKSIK!")

    def check_module_files(self):
        self.print_header("MODUL DOSYALARI KONTROLU (modules/)")
        required_modules = [
            "ollama_client.py",
            "pipeline.py",
            "pipeline_rag_v2.py",
            "rag_memory_v2.py",
            "hypothesis_tree.py",
            "epistemic_entropy.py",
            "validator.py",
            "mechanism_classifier.py",
            "signal_extractor.py",
            "signal_validator.py",
            "reasoning_scorer.py",
            "error_collector.py",
            "dynamic_data_manager.py"
        ]
        modules_dir = self.root_dir / "modules"
        if not modules_dir.exists():
            self.log_error("modules/ klasoru bulunamadi")
            return

        for m in required_modules:
            file_path = modules_dir / m
            if file_path.exists():
                self.log_success(f"{m} mevcut")
            else:
                self.log_error(f"{m} EKSIK!")

    def check_pipeline_files(self):
        self.print_header("PIPELINE ANA DOSYALARI")
        required_files = ["process_all.py", "ollama_api.py"]
        for f in required_files:
            if os.path.isfile(f):
                self.log_success(f"{f} mevcut")
            else:
                self.log_error(f"{f} EKSIK!")

    def check_key_imports(self):
        self.print_header("MODUL IMPORT KONTROLU")
        modules_to_check = [
            ("ollama_client", "OllamaClient"),
            ("pipeline", "Pipeline"),
            ("pipeline_rag_v2", "RAGPipelineV2"),
            ("rag_memory_v2", "RAGMemoryV2"),
            ("hypothesis_tree", "HypothesisTree"),
            ("epistemic_entropy", "EpistemicEntropy"),
            ("validator", "Validator"),
            ("mechanism_classifier", "MechanismClassifier"),
            ("signal_extractor", "SignalExtractor"),
            ("signal_validator", "SignalValidator"),
            ("reasoning_scorer", "attach_score"),
            ("error_collector", "ErrorCollector"),
            ("dynamic_data_manager", "DynamicDataManager")
        ]
        sys.path.insert(0, str(self.root_dir / "modules"))
        for module_name, class_name in modules_to_check:
            try:
                module = importlib.import_module(module_name)
                if hasattr(module, class_name):
                    self.log_success(f"{module_name}.{class_name} import edilebiliyor")
                else:
                    self.log_warning(f"{module_name}.{class_name} bulunamadi")
            except ModuleNotFoundError as e:
                self.log_error(f"{module_name} import EDILEMEDI! - {e}")
            except Exception as e:
                self.log_error(f"{module_name} import hatasi - {e}")

    def check_data_integrity(self):
        self.print_header("VERI BUTUNLUGU KONTROLU")
        dataset_path = self.root_dir / "processed" / "dataset_v2.jsonl"
        if dataset_path.exists():
            try:
                with open(dataset_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                if lines:
                    self.log_success(f"dataset_v2.jsonl mevcut ve {len(lines)} satir")
                else:
                    self.log_warning("dataset_v2.jsonl BOS!")
            except Exception as e:
                self.log_error(f"dataset_v2.jsonl okunami - {e}")
        else:
            self.log_warning("dataset_v2.jsonl henuz olusturulmamis (normal)")

    def check_config_files(self):
        self.print_header("CONFIG DOSYALARI")
        if os.path.isfile("ollama_config.yaml"):
            self.log_success("ollama_config.yaml mevcut")
        else:
            self.log_warning("ollama_config.yaml yok (opsiyonel)")

    def generate_report(self):
        self.print_header("RAPOR OZETI")
        total = self.checks_passed + self.checks_failed
        print(f"[OK] Basarili Kontroller: {self.checks_passed}")
        print(f"[ERR] Basarisiz Kontroller: {self.checks_failed}")
        print(f"[WARN] Uyarilar: {len(self.warnings)}")
        
        if self.errors:
            print("\n[ERR] HATA LISTESI (ACIL COZULMEZSE SISTEM CALISMAZ):")
            for e in self.errors:
                print(f"  - {e}")
        else:
            print("\n[OK] SISTEM TAMAM! HATA YOK!")

        if self.warnings:
            print("\n[WARN] UYARI LISTESI (ONEMLI DEGIL AMA BAKILMALI):")
            for w in self.warnings:
                print(f"  - {w}")

    def run(self):
        self.print_header("CYBER DATASET PROJECT HEALTH CHECK")
        self.check_directories()
        self.check_library_files()
        self.check_module_files()
        self.check_pipeline_files()
        self.check_key_imports()
        self.check_data_integrity()
        self.check_config_files()
        self.generate_report()

if __name__ == "__main__":
    checker = CyberDatasetHealthCheck()
    checker.run()
