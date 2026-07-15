#!/usr/bin/env python3
# project_architect.py - Detayli Mimari Analiz Araci (v2) - Unicode ve relative_to hatasi duzeltildi

import ast
import os
import sys
import json
import importlib
import importlib.util
from pathlib import Path
from collections import defaultdict, Counter
from typing import Set, Dict, List, Tuple, Optional

class ProjectArchitect:
    def __init__(self, root_dir="."):
        self.root_dir = Path(root_dir).resolve()
        self.report = {
            "summary": {},
            "modules": [],
            "orphan_files": [],
            "large_files": [],
            "import_graph": {},
            "circular_dependencies": [],
            "layers": {},
            "stats": {
                "total_files": 0,
                "total_lines": 0,
                "total_classes": 0,
                "total_functions": 0,
                "avg_lines_per_file": 0
            },
            "issues": []
        }
        self.used_files = set()
        self.all_py_files = []
        self.import_graph = defaultdict(set)
        self.reverse_import_graph = defaultdict(set)
        self.module_cache = {}
        self.dynamic_imports = []

    def collect_py_files(self):
        """Tum Python dosyalarini topla (proje klasoru icinde)"""
        for py_file in self.root_dir.rglob("*.py"):
            if "venv" in str(py_file) or "__pycache__" in str(py_file):
                continue
            # modules/ altindaki dosyalari da dahil et
            self.all_py_files.append(py_file)
        self.report["stats"]["total_files"] = len(self.all_py_files)

    def parse_file(self, filepath: Path) -> Dict:
        """Bir dosyayi AST ile parse et"""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            self.report["issues"].append(f"READ ERROR {filepath}: {e}")
            return {"imports": [], "classes": [], "functions": [], "lines": 0, "errors": [str(e)]}

        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            self.report["issues"].append(f"SYNTAX ERROR {filepath}: {e}")
            return {"imports": [], "classes": [], "functions": [], "lines": len(content.splitlines()), "errors": [str(e)]}

        imports = []
        classes = []
        functions = []
        dynamic_imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module if node.module else ""
                for alias in node.names:
                    full_name = f"{module}.{alias.name}" if module else alias.name
                    imports.append(full_name)
            if isinstance(node, ast.ClassDef):
                classes.append(node.name)
            if isinstance(node, ast.FunctionDef):
                functions.append(node.name)
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute):
                    if node.func.attr == "import_module" and isinstance(node.func.value, ast.Name) and node.func.value.id == "importlib":
                        if node.args:
                            arg = node.args[0]
                            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                                dynamic_imports.append(arg.value)
                elif isinstance(node.func, ast.Name) and node.func.id == "__import__":
                    if node.args:
                        arg = node.args[0]
                        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                            dynamic_imports.append(arg.value)

        lines = len(content.splitlines())
        return {
            "imports": imports,
            "dynamic_imports": dynamic_imports,
            "classes": classes,
            "functions": functions,
            "lines": lines,
            "errors": []
        }

    def resolve_import_path(self, import_name: str) -> Optional[Path]:
        """Import adini dosya yoluna cevir (sadece proje icindeki dosyalar)"""
        # Once modulu import etmeyi dene (proje ici icin)
        try:
            spec = importlib.util.find_spec(import_name)
            if spec and spec.origin:
                origin_path = Path(spec.origin)
                # Sadece proje klasoru altindaki dosyalari kabul et
                try:
                    origin_path.relative_to(self.root_dir)
                    return origin_path
                except ValueError:
                    # Harici modul (json, os, vb.) -> ignore
                    pass
        except (ImportError, AttributeError, ValueError):
            pass

        # Fallback: manuel cozumleme (sadece proje icinde)
        parts = import_name.split('.')
        for i in range(len(parts), 0, -1):
            candidate = self.root_dir / Path(*parts[:i]).with_suffix('.py')
            if candidate.exists():
                try:
                    candidate.relative_to(self.root_dir)
                    return candidate
                except ValueError:
                    pass
            init_file = self.root_dir / Path(*parts[:i]) / '__init__.py'
            if init_file.exists():
                try:
                    init_file.relative_to(self.root_dir)
                    return init_file
                except ValueError:
                    pass
        return None

    def analyze_all(self):
        """Tum dosyalari analiz et"""
        self.collect_py_files()

        for py_file in self.all_py_files:
            rel_path = py_file.relative_to(self.root_dir)
            data = self.parse_file(py_file)

            module_info = {
                "file": str(rel_path),
                "lines": data["lines"],
                "classes": data["classes"],
                "functions": data["functions"],
                "imports": data["imports"],
                "dynamic_imports": data["dynamic_imports"],
                "errors": data["errors"]
            }
            self.report["modules"].append(module_info)

            self.report["stats"]["total_lines"] += data["lines"]
            self.report["stats"]["total_classes"] += len(data["classes"])
            self.report["stats"]["total_functions"] += len(data["functions"])

            # Import graph olustur
            source = str(rel_path)
            for imp in data["imports"]:
                resolved = self.resolve_import_path(imp)
                if resolved:
                    try:
                        target = str(resolved.relative_to(self.root_dir))
                        self.import_graph[source].add(target)
                        self.reverse_import_graph[target].add(source)
                        self.used_files.add(target)
                    except ValueError:
                        # Harici modul
                        self.import_graph[source].add(f"[external] {imp}")
                else:
                    self.import_graph[source].add(f"[external] {imp}")

            # Dinamik importlar
            for dyn_imp in data["dynamic_imports"]:
                resolved = self.resolve_import_path(dyn_imp)
                if resolved:
                    try:
                        target = str(resolved.relative_to(self.root_dir))
                        self.import_graph[source].add(target)
                        self.reverse_import_graph[target].add(source)
                        self.used_files.add(target)
                        self.dynamic_imports.append((source, dyn_imp))
                    except ValueError:
                        pass

        # Kullanilmayan dosyalari tespit et
        all_files = {str(f.relative_to(self.root_dir)) for f in self.all_py_files}
        entry_points = {"process_all.py", "ollama_api.py", "project_health_check.py", "project_architect.py"}
        for ep in entry_points:
            if ep in all_files:
                self.used_files.add(ep)

        orphans = all_files - self.used_files
        orphans = {f for f in orphans if not f.startswith("__") and not f.endswith("test.py")}
        self.report["orphan_files"] = sorted(orphans)

        self.report["large_files"] = [
            {"file": m["file"], "lines": m["lines"]}
            for m in self.report["modules"]
            if m["lines"] > 300
        ]

        self.find_circular_dependencies()
        self.analyze_layers()

        total_files = self.report["stats"]["total_files"]
        total_lines = self.report["stats"]["total_lines"]
        self.report["stats"]["avg_lines_per_file"] = round(total_lines / total_files, 1) if total_files else 0

    def find_circular_dependencies(self):
        """Dongusel bagimliliklari bul"""
        graph = {k: list(v) for k, v in self.import_graph.items()}
        visited = set()
        rec_stack = set()
        cycles = []

        def dfs(node, path):
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if dfs(neighbor, path):
                        return True
                elif neighbor in rec_stack:
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    cycles.append(cycle)
                    return True
            rec_stack.remove(node)
            path.pop()
            return False

        for node in list(graph.keys()):
            if node not in visited:
                dfs(node, [])
        self.report["circular_dependencies"] = cycles[:10]

    def analyze_layers(self):
        """Katmanli dependency agaci cikar"""
        layers = {
            "entry": ["process_all.py", "ollama_api.py"],
            "pipeline": ["pipeline.py", "pipeline_rag_v2.py"],
            "core": [
                "mechanism_classifier.py",
                "signal_extractor.py",
                "signal_validator.py",
                "validator.py",
                "hypothesis_tree.py",
                "epistemic_entropy.py",
                "rag_memory_v2.py",
                "error_collector.py",
                "source_classifier.py"
            ],
            "data": ["dataclass_models.py"],
            "utils": ["ollama_client.py"],
            "scripts": ["project_health_check.py", "project_architect.py", "split_long_files.py"]
        }

        layer_deps = defaultdict(set)
        for module in self.report["modules"]:
            fname = module["file"]
            source_layer = None
            for layer, files in layers.items():
                if any(fname.endswith(f) for f in files):
                    source_layer = layer
                    break
            if source_layer:
                for imp in module["imports"]:
                    imp_file = self.resolve_import_path(imp)
                    if imp_file:
                        try:
                            imp_name = str(imp_file.relative_to(self.root_dir))
                            target_layer = None
                            for layer, files in layers.items():
                                if any(imp_name.endswith(f) for f in files):
                                    target_layer = layer
                                    break
                            if target_layer and target_layer != source_layer:
                                layer_deps[source_layer].add(target_layer)
                        except ValueError:
                            pass

        self.report["layers"] = {k: sorted(v) for k, v in layer_deps.items()}

    def generate_report(self):
        """Rapor olustur (ASCII karakterlerle)"""
        s = self.report
        print("\n" + "="*70)
        print("PROJE MIMARI ANALIZ RAPORU")
        print("="*70)

        print(f"\nGENEL ISTATISTIKLER")
        print(f"  Toplam dosya: {s['stats']['total_files']}")
        print(f"  Toplam satir: {s['stats']['total_lines']}")
        print(f"  Toplam class: {s['stats']['total_classes']}")
        print(f"  Toplam fonksiyon: {s['stats']['total_functions']}")
        print(f"  Ortalama satir/dosya: {s['stats']['avg_lines_per_file']}")

        print(f"\nBUYUK DOSYALAR (>300 satir)")
        if s["large_files"]:
            for f in s["large_files"]:
                print(f"  WARNING {f['file']}: {f['lines']} satir")
        else:
            print("  OK: Buyuk dosya yok")

        print(f"\nKULLANILMAYAN DOSYALAR (orphan)")
        if s["orphan_files"]:
            for f in s["orphan_files"]:
                print(f"  WARNING {f}")
        else:
            print("  OK: Tum dosyalar kullaniliyor")

        print(f"\nDONGUSEL BAGIMLILIKLAR")
        if s["circular_dependencies"]:
            for cycle in s["circular_dependencies"]:
                print(f"  CYCLE: {' -> '.join(cycle)}")
        else:
            print("  OK: Dongusel bagimlilik yok")

        print(f"\nKATMAN BAGIMLILIKLARI")
        for layer, deps in s["layers"].items():
            if deps:
                print(f"  {layer} -> {', '.join(deps)}")

        print(f"\nHATALAR ({len(s['issues'])})")
        if s["issues"]:
            for issue in s["issues"][:10]:
                print(f"  ERROR {issue}")
        else:
            print("  OK: Hata yok")

        json_path = self.root_dir / "architect_report.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(s, f, indent=2, ensure_ascii=False)
        print(f"\nDetayli rapor: {json_path}")

if __name__ == "__main__":
    analyzer = ProjectArchitect(".")
    analyzer.analyze_all()
    analyzer.generate_report()
