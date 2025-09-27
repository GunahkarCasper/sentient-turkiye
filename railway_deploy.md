# 🚀 Sentient Türkiye Web Sitesi - Railway Deploy Rehberi

## 1. Railway Hesabı Oluştur
- https://railway.app adresine git
- GitHub ile giriş yap

## 2. Projeyi GitHub'a Yükle
```bash
# Git repository oluştur
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADI/sentient-turkiye.git
git push -u origin main
```

## 3. Railway'de Deploy Et
- Railway dashboard'da "New Project" tıkla
- "Deploy from GitHub repo" seç
- Repository'yi seç
- Otomatik deploy başlar

## 4. Environment Variables (Gerekirse)
Railway dashboard'da Settings > Variables:
```
FLASK_ENV=production
PORT=8000
```

## 5. Custom Domain (İsteğe bağlı)
- Railway dashboard'da Settings > Domains
- Kendi domain'inizi ekleyin

## ✅ Sonuç
Web siteniz şu adreste yayında olacak:
https://SENTIENT-TURKIYE.railway.app

## 🔧 Troubleshooting
- Logs: Railway dashboard > Deployments > View logs
- Restart: Settings > Restart deployment
- Environment: Settings > Variables
