# 🌐 Sentient Türkiye Web Sitesi - Netlify Deploy Rehberi

## 1. Netlify Hesabı Oluştur
- https://netlify.app/ adresine git
- "Sign up" tıkla
- GitHub ile giriş yap (önerilen)

## 2. GitHub Repository Hazırla
```bash
# Eğer henüz git repository yoksa:
git init
git add .
git commit -m "Initial commit"

# GitHub'da yeni repository oluştur:
# https://github.com/new
# Repository adı: sentient-turkiye (veya istediğiniz ad)

# Repository'yi bağla:
git remote add origin https://github.com/KULLANICI_ADI/sentient-turkiye.git
git branch -M main
git push -u origin main
```

## 3. Netlify'da Deploy Et
1. Netlify dashboard'da **"Add new site"** tıkla
2. **"Import an existing project"** seç
3. **GitHub** ile bağla
4. Repository'nizi seçin
5. Deploy ayarları:
   - **Build command**: `pip install -r requirements.txt && python sentient_web_app.py`
   - **Publish directory**: `.` (nokta)
   - **Base directory**: boş bırak

## 4. Build Settings (Önemli!)
Netlify'da Settings > Build & deploy > Build settings:
```
Build command: pip install -r requirements.txt && python sentient_web_app.py
Publish directory: .
Base directory: (boş)
```

## 5. Environment Variables (Gerekirse)
Netlify'da Settings > Environment variables:
```
PYTHON_VERSION=3.11
FLASK_ENV=production
```

## 6. Custom Domain (İsteğe bağlı)
- Domain management > Add custom domain
- Kendi domain'inizi ekleyin
- DNS ayarlarını yapın

## ✅ Sonuç
Web siteniz şu adreste yayında olacak:
https://SENTIENT-TURKIYE.netlify.app

## 🔧 Troubleshooting
- **Build logs**: Site overview > Deploy log
- **Functions**: Netlify Functions kullanabilirsiniz
- **Forms**: Netlify Forms ile iletişim formu ekleyebilirsiniz

## 💡 Netlify Avantajları
- ✅ Ücretsiz
- ✅ Otomatik SSL
- ✅ CDN (hızlı yükleme)
- ✅ Form handling
- ✅ Functions (API)
- ✅ Branch deploys
- ✅ Instant rollbacks
