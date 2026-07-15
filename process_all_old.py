#!/usr/bin/env python3
# process_all.py - Ana pipeline (UTF-8 loglama desteği)

import sys
import json
import os

# UTF-8 loglama ayarı
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, 'modules')
from pipeline_rag_v2 import RAGPipelineV2
from reasoning_scorer import attach_score
from dynamic_data_manager import DynamicDataManager
from error_collector import ErrorCollector

def process_all():
    dm = DynamicDataManager()
    dm.backup_dataset()
    
    p = RAGPipelineV2(min_quality_threshold=50, use_model=True)
    results = []
    
    txt_files = [f for f in os.listdir('raw') if f.endswith('.txt')]
    
    if not txt_files:
        print("raw klasorunde .txt dosyasi bulunamadi!")
        return
    
    print(f"\n{'='*60}")
    print(f"PIPELINE (NATIVE API + GRAPH + RAG) - {len(txt_files)} dosya")
    print(f"{'='*60}\n")
    
    for i, file in enumerate(txt_files, 1):
        try:
            print(f"\n--- [{i}/{len(txt_files)}] {file} ---")
            with open(f'raw/{file}', 'r', encoding='utf-8') as f:
                text = f.read().strip()
            
            if not text:
                print(f"  [SKIP] Dosya bos")
                continue
            
            entry = p.process_text(text, source_type="auto")
            entry['source_file'] = file
            results.append(entry)
        except Exception as e:
            print(f"  [ERROR] {file} islenirken hata: {e}")
            try:
                ErrorCollector().add_error("process_error", file, "", "", str(e))
            except:
                pass
            continue
    
    # JSONL çıktısı
    output_path = 'processed/dataset_v2.jsonl'
    with open(output_path, 'w', encoding='utf-8') as f:
        for entry in results:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    print(f"\n{'='*60}")
    print(f"ISLEM TAMAMLANDI")
    print(f"Toplam kayit: {len(results)}")
    print(f"Cikti dosyasi: {output_path}")
    print(f"{'='*60}")
    
    # Score'lu versiyon
    scored_results = []
    for entry in results:
        scored = attach_score(entry)
        scored_results.append(scored)
    
    scored_path = 'processed/scored_dataset_v2.jsonl'
    with open(scored_path, 'w', encoding='utf-8') as f:
        for entry in scored_results:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    # RAG raporu
    rag_stats = p.rag.get_stats()
    rag_learned = p.rag.get_learned_patterns()
    
    rag_report = {
        "timestamp": __import__('datetime').datetime.now().isoformat(),
        "stats": rag_stats,
        "learned_patterns": rag_learned,
        "total_processed": len(results)
    }
    
    rag_report_path = 'processed/rag_report_v2.json'
    with open(rag_report_path, 'w', encoding='utf-8') as f:
        json.dump(rag_report, f, ensure_ascii=False, indent=2)
    
    print(f"\n[RAG] Hafiza raporu: {rag_report_path}")
    print(f"  - Geçici hafiza: {rag_stats['temporary_size']}")
    print(f"  - Kalici hafiza: {rag_stats['permanent_size']}")
    print(f"  - Ogrenilen pattern: {rag_stats['learned_count']}")
    
    # İstatistikler
    stats = {"low": 0, "medium": 0, "high": 0, "research_grade": 0}
    source_stats = {}
    epistemic_stats = {}
    
    for entry in results:
        qc = entry.get("quality_class", "low") if "quality_class" in entry else "low"
        stats[qc] = stats.get(qc, 0) + 1
        
        source = entry.get("reasoning_source", "other")
        source_stats[source] = source_stats.get(source, 0) + 1
        
        eps = entry.get("epistemic_state", "unknown")
        epistemic_stats[eps] = epistemic_stats.get(eps, 0) + 1
    
    print("\n" + "="*50)
    print("REASONING SCORING RAPORU")
    print("="*50)
    print(f"Toplam: {len(results)} kayit")
    print("Kalite siniflari:")
    for k, v in stats.items():
        bar_len = int(v / max(1, len(results)) * 30)
        bar = "#" * bar_len
        print(f"  {k:15} {v:3} kayit [{bar}]")
    
    print(f"\nKARAR MEKANIZMASI DAGILIMI:")
    for k, v in source_stats.items():
        print(f"  {k:25} {v:3} kayit (%{v/len(results)*100:.1f})")
    
    print(f"\nEPISTEMIC STATE DAGILIMI:")
    for k, v in epistemic_stats.items():
        print(f"  {k:15} {v:3} kayit (%{v/len(results)*100:.1f})")
    
    print("\n[MERGE] Veriler birleştiriliyor...")
    merged_path = dm.merge_datasets(output_path)
    print(f"  Birleştirilmiş veri: {merged_path}")

if __name__ == "__main__":
    process_all()
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
