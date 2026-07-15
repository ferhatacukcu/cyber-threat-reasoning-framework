#!/usr/bin/env python3
# live_system.py - Live Sistem + AI Son Kontrol

import sys
import json
import os
import time
from datetime import datetime
from queue import Queue
from threading import Thread

sys.path.insert(0, 'modules')

from modules.pipeline_plugin import PluginPipeline
from modules.ai_final_validator import AIFinalValidator

class LiveSystem:
    def __init__(self):
        self.pipeline = PluginPipeline()
        self.ai_validator = AIFinalValidator(use_ai=True)
        self.queue = Queue()
        self.results = []
        self.is_running = False
    
    def process_text(self, text: str, source_file: str = None) -> dict:
        """Tek metin işle"""
        print(f"\n[LIVE] İşleniyor: {text[:50]}...")
        
        # 1. Pipeline'dan geçir
        entry = self.pipeline.process_text(text, "auto")
        
        if not entry:
            print("[LIVE] Hata: Pipeline başarısız")
            return {}
        
        # 2. AI Son Kontrol
        print("\n[AI] Son kontrol başlıyor...")
        entry = self.ai_validator.validate(entry)
        
        # 3. Metadataları ekle
        entry["processed_at"] = datetime.now().isoformat()
        entry["source_file"] = source_file or "live_input"
        entry["live_processed"] = True
        
        return entry
    
    def process_queue(self):
        """Queue'daki işleri işle"""
        while self.is_running:
            try:
                item = self.queue.get(timeout=1)
                if item is None:  # Stop signal
                    break
                
                text = item.get("text")
                source_file = item.get("source_file")
                
                result = self.process_text(text, source_file)
                self.results.append(result)
                
                # Progress log
                print(f"\n[LIVE] Kuyruk: {self.queue.qsize()} kaldı")
                print(f"[LIVE] Toplam: {len(self.results)} tamamlandı")
                
            except Exception as e:
                print(f"[LIVE] Kuyruk hatası: {e}")
    
    def start(self):
        """Live sistemi başlat"""
        self.is_running = True
        print("\n" + "="*60)
        print("LIVE SİSTEM BAŞLATILDI")
        print("="*60)
        print("AI Son Kontrol: AKTİF")
        print("Kuyruk: HAZIR")
        print("="*60)
        
        # Queue işlemcisini başlat
        self.worker = Thread(target=self.process_queue, daemon=True)
        self.worker.start()
    
    def add_to_queue(self, text: str, source_file: str = None):
        """Queue'ya metin ekle"""
        self.queue.put({
            "text": text,
            "source_file": source_file or f"queue_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        })
        print(f"[LIVE] Kuyruğa eklendi: {text[:30]}...")
    
    def stop(self):
        """Live sistemi durdur"""
        self.is_running = False
        self.queue.put(None)
        self.worker.join()
        
        # Sonuçları kaydet
        output_path = f"processed/live_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        with open(output_path, 'w', encoding='utf-8') as f:
            for entry in self.results:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        
        print(f"\n[LIVE] Sistem durduruldu")
        print(f"[LIVE] Sonuçlar: {output_path}")
        print(f"[LIVE] Toplam işlenen: {len(self.results)}")

# CLI Arayüzü
if __name__ == "__main__":
    live = LiveSystem()
    live.start()
    
    print("\nLIVE SİSTEM KOMUTLARI:")
    print("  process <text>   - Metin işle")
    print("  file <path>      - Dosya işle")
    print("  status           - Durum göster")
    print("  stop             - Durdur")
    print("="*60)
    
    while True:
        try:
            cmd = input("\n> ").strip()
            
            if cmd.startswith("process "):
                text = cmd[8:]
                live.add_to_queue(text)
                
            elif cmd.startswith("file "):
                path = cmd[5:]
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        text = f.read()
                    live.add_to_queue(text, os.path.basename(path))
                except Exception as e:
                    print(f"Hata: {e}")
            
            elif cmd == "status":
                print(f"\n[STATUS]")
                print(f"  Kuyruk: {live.queue.qsize()}")
                print(f"  İşlenen: {len(live.results)}")
                print(f"  Çalışıyor: {live.is_running}")
                if live.results:
                    last = live.results[-1]
                    print(f"  Son işlem: {last.get('primary_attack', '?')}")
            
            elif cmd == "stop":
                live.stop()
                break
            
            else:
                print("Bilinmeyen komut. 'process <text>', 'file <path>', 'status', 'stop'")
                
        except KeyboardInterrupt:
            print("\n")
            live.stop()
            break
        except Exception as e:
            print(f"Hata: {e}")
