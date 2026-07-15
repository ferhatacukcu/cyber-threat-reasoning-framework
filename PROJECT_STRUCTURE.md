# Cyber Dataset Project - Proje Yapısı ve Tanımları

## 📁 Klasör Yapısı

cyber_dataset_projesi/
├── data/ # Kütüphane ve konfigürasyon dosyaları (JSON)
│ ├── flow_templates.json # Flow trace şablonları (teknik İngilizce)
│ ├── hypothesis_templates.json # Hipotez şablonları (Türkçe)
│ ├── schema.json # JSON doğrulama şeması
│ ├── signal_graph.json # Sinyal ilişkileri ontolojisi
│ ├── signal_library.json # Sinyal kütüphanesi (ID İngilizce, desc Türkçe)
│ ├── validator_config.json # Validator kuralları
│ └── variations.json # Soft randomness varyasyonları
│
├── logs/ # Log dosyaları
│ ├── api_metrics.json # API performans metrikleri
│ └── rag_memory_v2.json # RAG hafıza (öğrenilen patternler)
│
├── modules/ # Python modülleri
│ ├── dynamic_data_manager.py # Veri yönetimi (backup/merge)
│ ├── epistemic_entropy.py # Entropy tabanlı epistemik hesaplama
│ ├── epistemic_layer.py # Epistemik durum belirleme (eski)
│ ├── error_collector.py # Hata toplama ve raporlama
│ ├── hypothesis_tree.py # Graph-based hipotez ağacı
│ ├── mechanism_classifier.py # Reasoning type sınıflandırma
│ ├── ollama_client.py # Ollama Native API istemci
│ ├── pipeline.py # Ana pipeline (çekirdek)
│ ├── pipeline_rag_v2.py # RAG entegre pipeline (V2)
│ ├── rag_memory_v2.py # Quality-based RAG hafıza
│ ├── reasoning_scorer.py # Reasoning kalite skorlama
│ ├── signal_extractor.py # Sinyal çıkarımı (regex)
│ └── signal_validator.py # Sinyal doğrulama (false positive)
│
├── processed/ # Çıktı dosyaları
│ ├── dataset_v2.jsonl # Ana veri seti (JSONL)
│ ├── merged_dataset.jsonl # Birleştirilmiş veri seti
│ ├── rag_report_v2.json # RAG hafıza raporu
│ ├── scored_dataset_v2.jsonl # Skorlu veri seti
│ └── backup/ # Veri yedekleri (otomatik)
│
├── raw/ # Ham veri giriş dosyaları
│ └── *.txt # Kullanıcının ham metin dosyaları
│
├── raw_done/ # İşlenmiş ham dosyalar (otomatik taşınır)
│
├── modules/ # (yukarıda listelendi)
├── data/ # (yukarıda listelendi)
├── logs/ # (yukarıda listelendi)
│
├── ollama_api.py # Ollama Native API
├── process_all.py # Ana pipeline çalıştırıcı
├── project_health_check.py # Proje sağlık kontrolü
├── ollama_config.yaml # (opsiyonel) Ollama config
└── README.md # Proje dokümantasyonu

---

## 📝 Dosya Görev Tanımları

### 📂 data/ (Kütüphane Dosyaları)

| Dosya | Görev | Dil |
|-------|-------|-----|
| `signal_library.json` | Sinyal tanımları ve regex pattern'leri | ID: İngilizce, Açıklama: Türkçe |
| `flow_templates.json` | Reasoning type → flow trace eşlemesi | Teknik İngilizce |
| `hypothesis_templates.json` | Hipotez şablonları ve varyasyonlar | Türkçe |
| `signal_graph.json` | Sinyaller arası neden-sonuç ilişkileri | İngilizce/Türkçe |
| `validator_config.json` | Validator kuralları (yasak kelimeler, eşikler) | Türkçe/İngilizce |
| `schema.json` | JSON doğrulama şeması | İngilizce |
| `variations.json` | Soft randomness varyasyon havuzu | Türkçe |

---

### 📂 modules/ (Python Modülleri)

| Dosya | Görev |
|-------|-------|
| `ollama_client.py` | Ollama Native API ile iletişim |
| `signal_extractor.py` | Regex ile sinyal çıkarımı |
| `signal_validator.py` | False positive sinyal temizleme |
| `mechanism_classifier.py` | Reasoning type sınıflandırma (model + fallback) |
| `pipeline.py` | Ana pipeline (çekirdek akış) |
| `pipeline_rag_v2.py` | RAG entegre pipeline (V2) |
| `hypothesis_tree.py` | Graph-based hipotez ağacı üretimi |
| `epistemic_entropy.py` | Entropy tabanlı epistemic hesaplama |
| `validator.py` | 4 katmanlı doğrulama |
| `reasoning_scorer.py` | Reasoning kalite skorlama |
| `error_collector.py` | Hata toplama ve raporlama |
| `rag_memory_v2.py` | Quality-based RAG hafıza |
| `dynamic_data_manager.py` | Veri yedekleme ve birleştirme |

---

### 📂 processed/ (Çıktı Dosyaları)

| Dosya | Görev |
|-------|-------|
| `dataset_v2.jsonl` | Ana veri seti (JSONL formatında) |
| `scored_dataset_v2.jsonl` | Skorlu veri seti |
| `merged_dataset.jsonl` | Birleştirilmiş veri seti |
| `rag_report_v2.json` | RAG hafıza raporu |
| `backup/` | Otomatik veri yedekleri |

---

### 📄 Ana Dosyalar (Root)

| Dosya | Görev |
|-------|-------|
| `process_all.py` | Ana pipeline çalıştırıcı (toplu işleme) |
| `ollama_api.py` | Ollama Native API |
| `project_health_check.py` | Proje sağlık kontrolü |
| `ollama_config.yaml` | (Opsiyonel) Ollama konfigürasyonu |
| `README.md` | Proje dokümantasyonu |

---

## 🔄 İş Akışı

raw/*.txt
↓
process_all.py
↓
pipeline_rag_v2.py
↓
signal_extractor → signal_validator → mechanism_classifier
↓
flow_templates.json → hypothesis_tree → epistemic_entropy
↓
validator → rag_memory_v2
↓
processed/dataset_v2.jsonl

---

## 🎯 Son Durum

- ✅ Tüm modüller çalışıyor
- ✅ Tüm kütüphane dosyaları geçerli
- ✅ Pipeline başarılı çalışıyor
- ✅ Veri seti üretiliyor
- ✅ RAG hafızası öğreniyor
- ✅ Sağlık kontrolü geçiyor

**Proje tamam!** 🚀
