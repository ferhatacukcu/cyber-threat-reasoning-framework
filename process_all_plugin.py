#!/usr/bin/env python3
# process_all_plugin.py - Plugin Pipeline ile toplu işlem

import sys
import json
import os

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, 'modules')
from modules.pipeline_plugin import PluginPipeline
from modules.reasoning_scorer import attach_score
from modules.dynamic_data_manager import DynamicDataManager

def process_all():
    dm = DynamicDataManager()
    dm.backup_dataset()
    
    p = PluginPipeline()
    results = []
    
    txt_files = [f for f in os.listdir('raw') if f.endswith('.txt')]
    
    if not txt_files:
        print("raw klasorunde .txt dosyasi bulunamadi!")
        return
    
    print(f"\n{'='*60}")
    print(f"PLUGIN PIPELINE - {len(txt_files)} dosya")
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
            continue
    
    # JSONL çıktısı
    output_path = 'processed/dataset_plugin.jsonl'
    with open(output_path, 'w', encoding='utf-8') as f:
        for entry in results:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    print(f"\n{'='*60}")
    print(f"ISLEM TAMAMLANDI")
    print(f"Toplam kayit: {len(results)}")
    print(f"Cikti dosyasi: {output_path}")
    print(f"{'='*60}")

if __name__ == "__main__":
    process_all()
