#!/usr/bin/env python3
# process_all.py - Ana Pipeline (AI Son Kontrol + Live Sistem Entegre)

import sys
import json
import os
import time
from datetime import datetime

# UTF-8 loglama ayarı
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, 'modules')

from modules.pipeline_plugin import PluginPipeline
from modules.ai_final_validator import AIFinalValidator
from modules.reasoning_scorer import attach_score
from modules.dynamic_data_manager import DynamicDataManager
from modules.error_collector import ErrorCollector

class ProcessAllWithAI:
    def __init__(self, use_ai=True, live_mode=False):
        self.use_ai = use_ai
        self.live_mode = live_mode
        self.pipeline = PluginPipeline(data_dir="data")
        self.ai_validator = AIFinalValidator(use_ai=use_ai)
        self.dm = DynamicDataManager()
        self.results = []
        self.processed_files = []
        self.errors = []
        
        print(f"\n{'='*60}")
        print(f"PROCESS ALL WITH AI")
        print(f"{'='*60}")
        print(f"AI Son Kontrol: {'AKTIF' if use_ai else 'PASIF'}")
        print(f"Live Mode: {'AKTIF' if live_mode else 'PASIF'}")
        print(f"{'='*60}")
    
    def process_file(self, file_path: str, file_name: str) -> dict:
        """Tek dosya işle"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read().strip()
            
            if not text:
                print(f"  [SKIP] Dosya bos")
                return None
            
            # 1. Pipeline'dan geçir
            entry = self.pipeline.process_text(text, source_type="auto")
            
            if not entry:
                print(f"  [ERROR] Pipeline basarisiz")
                return None
            
            # 2. AI Son Kontrol
            if self.use_ai:
                print(f"\n  [AI] Son kontrol basliyor...")
                entry = self.ai_validator.validate(entry)
            
            # 3. Metadatalar
            entry['source_file'] = file_name
            entry['processed_at'] = datetime.now().isoformat()
            entry['process_version'] = '2.0-ai'
            entry['ai_used'] = self.use_ai
            
            # 4. Score ekle
            try:
                entry = attach_score(entry)
            except:
                entry['reasoning_score'] = 50
                entry['quality_class'] = 'medium'
            
            return entry
            
        except Exception as e:
            print(f"  [ERROR] {file_name}: {e}")
            self.errors.append({"file": file_name, "error": str(e)})
            return None
    
    def process_all(self):
        """Tüm dosyaları işle"""
        # Backup
        self.dm.backup_dataset()
        
        # Dosyaları bul
        txt_files = [f for f in os.listdir('raw') if f.endswith('.txt')]
        
        if not txt_files:
            print("raw klasorunde .txt dosyasi bulunamadi!")
            return
        
        print(f"\n[INFO] {len(txt_files)} dosya bulundu")
        print(f"[INFO] {'AI kontrollü' if self.use_ai else 'AI kontrolleri pasif'}\n")
        
        # Her dosyayı işle
        for i, file in enumerate(txt_files, 1):
            print(f"\n--- [{i}/{len(txt_files)}] {file} ---")
            
            file_path = os.path.join('raw', file)
            entry = self.process_file(file_path, file)
            
            if entry:
                self.results.append(entry)
                self.processed_files.append(file)
                print(f"  [OK] {file} basariyla islendi")
                print(f"  [INFO] Primary: {entry.get('primary_attack', 'Unknown')}")
                print(f"  [INFO] Classes: {entry.get('attack_classes', [])}")
                if self.use_ai and entry.get('ai_validated'):
                    print(f"  [AI] Dogrulandi, guven: {entry.get('ai_confidence', 0):.2f}")
            
            # Live mode - her dosya sonrası progress
            if self.live_mode:
                self._show_progress(i, len(txt_files))
        
        # Sonuçları kaydet
        self._save_results()
        self._generate_report()
    
    def _show_progress(self, current, total):
        """Progress göster"""
        pct = (current / total) * 100
        bar_len = 30
        filled = int(bar_len * current / total)
        bar = '█' * filled + '░' * (bar_len - filled)
        print(f"\n  [PROGRESS] [{bar}] %{pct:.1f} ({current}/{total})")
    
    def _save_results(self):
        """Sonuçları JSONL olarak kaydet"""
        # Ana çıktı
        output_path = 'processed/dataset_ai.jsonl'
        with open(output_path, 'w', encoding='utf-8') as f:
            for entry in self.results:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        
        print(f"\n[SAVE] Ana çıktı: {output_path}")
        print(f"  Toplam kayit: {len(self.results)}")
        
        # Scored versiyon
        scored_path = 'processed/dataset_ai_scored.jsonl'
        with open(scored_path, 'w', encoding='utf-8') as f:
            for entry in self.results:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        
        print(f"[SAVE] Skorlu çıktı: {scored_path}")
        
        # AI raporu (varsa)
        if self.use_ai:
            ai_report = {
                "timestamp": datetime.now().isoformat(),
                "total_processed": len(self.results),
                "ai_validated": sum(1 for e in self.results if e.get('ai_validated')),
                "ai_changes": [
                    {
                        "file": e.get('source_file'),
                        "changes": e.get('ai_changes', [])
                    }
                    for e in self.results if e.get('ai_changes')
                ],
                "errors": self.errors
            }
            
            ai_report_path = 'processed/ai_report.json'
            with open(ai_report_path, 'w', encoding='utf-8') as f:
                json.dump(ai_report, f, ensure_ascii=False, indent=2)
            
            print(f"[SAVE] AI Raporu: {ai_report_path}")
            print(f"  AI ile dogrulanan: {ai_report['ai_validated']}")
            print(f"  AI degisiklik: {len(ai_report['ai_changes'])}")
    
    def _generate_report(self):
        """İstatistik raporu"""
        print("\n" + "="*50)
        print("ISLEM RAPORU")
        print("="*50)
        print(f"Toplam: {len(self.results)} kayit")
        print(f"Hata: {len(self.errors)}")
        
        if self.results:
            # Attack dağılımı
            attack_stats = {}
            for entry in self.results:
                for cls in entry.get('attack_classes', []):
                    attack_stats[cls] = attack_stats.get(cls, 0) + 1
            
            print("\nATTACK CLASS DAGILIMI:")
            for cls, count in sorted(attack_stats.items(), key=lambda x: -x[1]):
                bar = '█' * count
                print(f"  {cls:20} {count:2} {bar}")
            
            # Primary dağılımı
            primary_stats = {}
            for entry in self.results:
                primary = entry.get('primary_attack', 'Unknown')
                primary_stats[primary] = primary_stats.get(primary, 0) + 1
            
            print("\nPRIMARY ATTACK DAGILIMI:")
            for cls, count in sorted(primary_stats.items(), key=lambda x: -x[1]):
                bar = '█' * count
                print(f"  {cls:20} {count:2} {bar}")
            
            # AI istatistikleri
            if self.use_ai:
                ai_validated = sum(1 for e in self.results if e.get('ai_validated'))
                ai_changed = sum(1 for e in self.results if e.get('ai_changes'))
                avg_confidence = sum(e.get('ai_confidence', 0) for e in self.results) / len(self.results) if self.results else 0
                
                print("\nAI ISTATISTIKLERI:")
                print(f"  Dogrulanan: {ai_validated}/{len(self.results)} (%{ai_validated/len(self.results)*100:.1f})")
                print(f"  Degisen: {ai_changed}/{len(self.results)} (%{ai_changed/len(self.results)*100:.1f})")
                print(f"  Ortalama guven: {avg_confidence:.2f}")
        
        print("\n" + "="*50)
        
        # Merge
        if self.results:
            print("\n[MERGE] Veriler birleştiriliyor...")
            merged_path = self.dm.merge_datasets('processed/dataset_ai.jsonl')
            print(f"  Birleştirilmiş veri: {merged_path}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Process All with AI')
    parser.add_argument('--no-ai', action='store_true', help='AI son kontrolu devre disi birak')
    parser.add_argument('--live', action='store_true', help='Live mod (progress goster)')
    parser.add_argument('--file', type=str, help='Tek dosya isle')
    
    args = parser.parse_args()
    
    processor = ProcessAllWithAI(
        use_ai=not args.no_ai,
        live_mode=args.live
    )
    
    if args.file:
        # Tek dosya işle
        entry = processor.process_file(args.file, os.path.basename(args.file))
        if entry:
            print("\n" + "="*50)
            print("TEK DOSYA SONUCU")
            print("="*50)
            print(f"Primary: {entry.get('primary_attack', 'Unknown')}")
            print(f"Classes: {entry.get('attack_classes', [])}")
            print(f"AI Validated: {entry.get('ai_validated', False)}")
            if entry.get('ai_changes'):
                print(f"AI Changes: {entry['ai_changes']}")
            print("="*50)
    else:
        # Tüm dosyaları işle
        processor.process_all()

if __name__ == "__main__":
    main()
