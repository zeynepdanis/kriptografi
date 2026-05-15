# Kriptografi Simülasyon Aracı 🏛️

**Bursa Uludağ Üniversitesi - Fen Bilimleri Enstitüsü**
**Bilgisayar Mühendisliği Bölümü**
*BM5114 Kriptografi Dersi Projesi*

**Hazırlayanlar:**
* 502531010 Zeynep DANIŞ
* 502505021 Berker ERYILMAZ

---

## Proje Hakkında
Bu proje, **AES-128 (Advanced Encryption Standard)** şifreleme algoritması ile **ECDSA (Elliptic Curve Digital Signature Algorithm)** P-256 dijital imza algoritmalarının arka plan çalışma mekanizmalarını akademik bir düzeyde adım adım (step-by-step) görselleştirerek sunmayı amaçlayan tam teşekküllü (Full-Stack) bir web uygulamasıdır.

Projeye ait arayüz, her iki algoritmanın da karmaşık matematiksel ve kriptografik süreçlerini arka plandan okuyup görselleştirilmiş renkli paneller ve ızgaralar halinde (Matrix / Log blokları) kullanıcıya anlık olarak sunmaktadır.

---

## Özellikler

### 🛡️ AES-128 Şifreleme ve Şifre Çözme
* **Düz Metin İşlemleri:** Metinler ve anahtarlar sisteme girilir, UTF-8 kodlaması ve PKCS#7 formatıyla bloklara ayrılır.
* **Adım Adım İzleme:** *SubBytes, ShiftRows, MixColumns, AddRoundKey* gibi şifreleme turları renkli 4x4 matrisler ile ekrana yansıtılır.
* **Geri Döndürülebilirlik:** Şifrelenmiş HEX verisi aynı anahtarla çözülebilir ve süreç tersine görselleştirilebilir.

### 🔑 ECDSA P-256 Dijital İmza (secp256r1)
* **Anahtar Üretimi:** Kriptografik açıdan güvenli (urandom tabanlı) P-256 eliptik eğrisi üzerinden Özel Anahtar (d) ve Açık Anahtar (Q.x, Q.y) üretimi yapılır.
* **İmzalama Süreci:** Mesajların SHA-256 özeti çıkarılır ve kriptografik (r, s) bileşenleri oluşturulur.
* **Doğrulama Sistemi:** Gönderilen imza, mesaj ve açık anahtar matematiği kullanılarak onaylanır (Geçerli/Geçersiz tespiti).
* **Akıllı Log Görselleştirici:** Terminal düzeyindeki eğitimsel Python çıktıları analiz edilerek şık, okuması kolay UI panellerine ayrıştırılır.

---

## Kullanılan Teknolojiler
* **Backend:** Python 3, Flask, Flask-CORS. Kriptografi algoritmalarının tamamı (`aes.py` ve `ecdsa.py` üzerinden) hiçbir hazır kütüphane kullanılmadan **sıfırdan (from scratch)** yazılmıştır.
* **Frontend:** React, Vite, CSS Grid.
* **Deployment (Yayınlama):** Gunicorn ile tekil servis (Web Service) mimarisi.

---

## Kurulum ve Çalıştırma (Yerel Geliştirme)

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyin:

**1. Projeyi Klonlayın**
```bash
git clone https://github.com/zeynepdanis/kriptografi.git
cd kriptografi
```

**2. Backend'i (Python API) Başlatın**
```bash
# Gerekli bağımlılıkları yükleyin
pip install -r requirements.txt

# Uygulamayı çalıştırın
python app.py
```
*API http://127.0.0.1:5000 adresinde çalışmaya başlayacaktır.*

**3. Frontend'i (React Arayüzünü) Başlatın**
Yeni bir terminal sekmesi açarak:
```bash
cd frontend
npm install
npm run dev
```
*Uygulama arayüzüne http://localhost:5173/ adresinden erişebilirsiniz.*

---

## Ücretsiz Yayınlama (Deployment)

Projenin kök dizininde bulunan `build.sh` ve `requirements.txt` ile sistem **Render.com** ve benzeri PaaS sağlayıcılarında tek tıkla çalışmaya hazırdır:

* **Build Command:** `./build.sh`
* **Start Command:** `gunicorn app:app`

*(Uygulama React derlemelerini `frontend/dist` üzerinden kendi içerisinde host edecek şekilde ayarlanmıştır.)*
