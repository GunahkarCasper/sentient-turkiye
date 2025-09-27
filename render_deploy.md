# 🌐 Sentient Türkiye Web Sitesi - Render Deploy Rehberi

## 1. Render Hesabı Oluştur
- https://render.com adresine git
- GitHub ile giriş yap

## 2. GitHub Repository Hazırla
```bash
# Requirements.txt dosyası oluştur (eğer yoksa)
pip freeze > requirements.txt

# Git commit
git add .
git commit -m "Ready for deployment"
git push origin main
```

## 3. Render'da Web Service Oluştur
1. Dashboard'da "New +" tıkla
2. "Web Service" seç
3. GitHub repository'yi bağla
4. Ayarlar:
   - **Name**: sentient-turkiye
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python sentient_web_app.py`
   - **Auto-Deploy**: Yes

## 4. Environment Variables
Render dashboard'da Environment sekmesinde:
```
PYTHON_VERSION=3.11.0
FLASK_ENV=production
```

## 5. Custom Domain (İsteğe bağlı)
- Settings > Custom Domains
- Kendi domain'inizi ekleyin

## ✅ Sonuç
Web siteniz şu adreste yayında olacak:
https://sentient-turkiye.onrender.com

## 💡 Avantajlar
- ✅ Ücretsiz
- ✅ Otomatik SSL
- ✅ GitHub entegrasyonu
- ✅ Kolay kurulum
- ✅ 24/7 çalışır
