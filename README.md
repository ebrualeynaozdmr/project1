# 💼 AI Destekli CV Tarama ve Otomasyon Sistemi

Bu uygulama, adayların yüklenen özgeçmişlerini (**CV**) yapay zeka aracılığıyla **İş Tanımı** ile eşleştirerek en uygun adayları seçer ve dilerseniz onlara otomatik **Mülakat Davet** e-postası atar.

## 🚀 Özellikler

* **Yapay Zeka Destekli CV Eşleştirme:** Google Gemini API (gemini-2.5-flash) ile aday CV'lerini ve iş gereksinimlerini profesyonelce analiz eder.
* **Otomatik Model Geçişi (Fallback):** Model aşırı yoğun olduğunda veya kotalarla karşılaşıldığında otomatik olarak `gemini-2.5-flash-lite` ve `gemini-flash-latest` modellerine geçiş yapar.
* **Otomatik E-posta Bildirimi:** Uygun bulunan adaylara entegre SMTP üzerinden otomatik mülakat davet maili gönderir.
* **Veritabanı Kaydı:** Taranan tüm CV sonuçlarını (İsim, E-posta, Uygunluk Durumu ve Detaylı Gerekçesi) yerel bir SQLite veritabanına kaydeder ve geçmişi listeler.
* **Güvenli Giriş Sistemi:** Uygulama yönetici kullanıcı adı ve şifresiyle güvenli giriş yapılabilen şık bir arayüze sahiptir.

---

## 🛠️ Kurulum ve Çalıştırma

### 1. Depoyu Klonlayın
```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Sanal Ortam (Virtual Environment) Oluşturun ve Aktifleştirin
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### 4. Çevresel Değişkenleri Ayarlayın (.env)
Proje kök dizininde `.env` adında bir dosya oluşturun ve aşağıdaki şablonu doldurun:

```env
GEMINI_API_KEY="Sizin_Gemini_API_Anahtariniz"
SMTP_EMAIL="gonderici_mail@gmail.com"
SMTP_PASSWORD="uygulama_sifreniz" # Gmail için Uygulama Şifresi (App Password)
ADMIN_USERNAME="admin"
ADMIN_PASSWORD="guclu_bir_sifre"
```

### 5. Uygulamayı Başlatın
```bash
streamlit run app.py
```

Uygulama tarayıcınızda otomatik olarak açılacaktır (varsayılan: `http://localhost:8501`).

---

## 🔒 Güvenlik Notu
`.env` (API anahtarları ve şifreler) ve `candidates.db` (aday bilgileri veritabanı) dosyaları hassas bilgiler içerdiği için `.gitignore` dosyasına eklenerek deponun dışarısında tutulmuştur. Bu dosyaları asla GitHub gibi platformlarda açık paylaşmayınız.
