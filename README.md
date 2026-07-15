# 🔐 Cyber Threat Reasoning Framework

**Sinyal Tabanlı Siber Güvenlik Veri Kümesi Çerçevesi - Açıklanabilir Saldırı Muhakeme Sistemi**

---

## 📖 Hakkında

Bu proje, siber güvenlik saldırılarını tespit eden, sınıflandıran ve **açıklanabilir muhakeme grafiği (reasoning graph)** oluşturan bir çerçevedir. Sadece saldırı tespiti değil, **neden-sonuç ilişkileri**, **saldırı zincirleri** ve **kök neden (root cause)** analizi yapar.

### 🎯 Amaç

- Gerçek dünya saldırı senaryolarını analiz etmek
- Saldırılar arası ilişkileri ve zincirleri modellemek
- Açıklanabilir (explainable) muhakeme grafiği üretmek
- LLM ve makine öğrenmesi eğitimi için zengin veri kümesi oluşturmak

---

## 🏗️ Mimari

Ham Metin
↓
Sinyal Çıkarımı (10+ Eklenti)
↓
Bağlam Analizi (Context Analysis)
↓
Gözlem Çıkarımı (36+ Gözlem)
↓
Hipotez Üretimi (12+ Hipotez)
↓
Mekanizma Eşleştirme (8+ Mekanizma)
↓
Saldırı Sınıflandırması (Çoklu Etiket)
↓
Grafik Oluşturucu (91+ Düğüm, 120+ Kenar)
↓
Doğrulayıcı (Çalışma Zamanı Kanıtları)
↓
Yapay Zeka Değerlendirmesi (Danışmanlık)
↓
Çıktı (JSONL Veri Kümesi)

text

### Katmanlar

| Katman | Açıklama | Örnek |
|--------|----------|-------|
| **Sinyal** | Regex tabanlı sinyal çıkarımı | `SQ_QUOTE`, `JNDI_LOOKUP` |
| **Gözlem** | Gözlem katmanı | `Veritabanı Hatası`, `Zaman Gecikmesi` |
| **Hipotez** | Hipotez üretimi | `Sorgu Kırılması`, `JNDI Arama` |
| **Mekanizma** | Saldırı mekanizması | `Ayrıştırıcı Manipülasyonu` |
| **Saldırı** | Saldırı sınıflandırması | `SQLi`, `SSRF`, `Log4j` |
| **Kök Neden** | Kök neden analizi | `Girdi Doğrulama Eksikliği` |
| **Etki** | Saldırı etkisi | `Veritabanı Okuma`, `Uzaktan Kod Çalıştırma` |

---

## 🚀 Özellikler

### ✅ Çoklu Saldırı Tespiti
Aynı metin içinde birden fazla saldırıyı tespit eder.
SQLi, Blind_SQLi, SSRF, Log4j, Komut Enjeksiyonu, Kimlik Atlatma, XSS, DOM_XSS, Dizin Geçişi

text

### ✅ Açıklanabilir Grafik
91 düğüm, 121 kenar ile saldırı zincirini görselleştirir.

### ✅ Çalışma Zamanı Kanıtları
Çalışma zamanı kanıtlarını ağırlıklandırır.

### ✅ Kök Neden Analizi
Saldırının nedenini belirler.
girdi_doğrulama_eksikliği → SQLi
jndi_enjeksiyonu → Log4j
zayıf_kimlik_doğrulama → Kimlik_Atlatma

text

### ✅ Saldırı Akışı (Kill Chain)
8 aşamalı saldırı zinciri:
Keşif → İlk Erişim → Çalıştırma → Yetki Yükseltme → Kimlik Bilgisi Erişimi → Yanal Hareket → Kalıcılık → Veri Sızdırma

text

### ✅ Yapay Zeka Değerlendirmesi
Yapay zeka ile son kontrol (silmeyen, sadece danışmanlık yapan AI).

---

## 📦 Kurulum

### 1. Depoyu Klonla
```bash
git clone https://github.com/ferhatacukcu/cyber-threat-reasoning-framework.git
cd cyber-threat-reasoning-framework
2. Gereksinimleri Yükle
bash
pip install -r requirements.txt
3. Ollama'yı Kur ve Modeli İndir
bash
ollama pull llama3.2
4. Test Et
bash
python test_system_health.py
5. Çalıştır
bash
python process_all.py
📊 Çıktı Örneği
json
{
  "attack_classes": ["SQLi", "Blind_SQLi", "SSRF", "Log4j"],
  "primary_attack": "SQLi",
  "primary_confidence": 0.995,
  "graph": {
    "nodes": 91,
    "edges": 121,
    "observations": 36,
    "hypotheses": 12,
    "mechanisms": 8,
    "root_causes": 7
  },
  "quality_score": 84,
  "quality_class": "excellent",
  "reasoning_score": 100
}
🤝 Katkıda Bulunma
Katkılarınızı bekliyoruz! Aşağıdaki alanlarda yardımcı olabilirsiniz:

Yeni Sinyal Eklentileri ekleme

Yeni Saldırı Türleri ekleme

Ontoloji geliştirme

Grafik iyileştirmeleri

Dokümantasyon geliştirme

Test yazma

Nasıl Katkıda Bulunurum?
Depoyu forklayın

Branch oluşturun (git checkout -b feature/amazing-feature)

Commit yapın (git commit -m 'Harika özellik eklendi')

Push yapın (git push origin feature/amazing-feature)

Pull Request açın

📝 Lisans
TİCARİ KULLANIM KESİNLİKLE YASAKTIR!

Bu proje yalnızca akademik, eğitim ve araştırma amaçlıdır. Detaylar için LICENSE dosyasına bakın.

👨‍💻 Geliştirici
Ferhat Açıkçü

⭐ Destek
Projeyi beğendiyseniz yıldız vermeyi unutmayın! ⭐

🔗 Bağlantılar
Dokümantasyon

Örnekler

Test Raporları

Bu proje, siber güvenlik alanında açıklanabilir yapay zeka (XAI) ve muhakeme sistemleri için geliştirilmiştir.
