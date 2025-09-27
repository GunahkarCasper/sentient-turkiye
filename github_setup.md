# 📚 GitHub'a Yükleme Rehberi - Sentient Türkiye

## 🚀 Adım 1: GitHub Hesabı Oluştur
1. **https://github.com** adresine git
2. **"Sign up"** tıkla
3. **Kullanıcı adı, email, şifre** gir
4. **Email doğrulaması** yap

## 📁 Adım 2: Yeni Repository Oluştur
1. GitHub'da **"New repository"** (yeşil buton) tıkla
2. Repository ayarları:
   - **Repository name**: `sentient-turkiye`
   - **Description**: `Sentient Türkiye Topluluk Web Sitesi`
   - **Public** seç (ücretsiz)
   - **Add a README file** işaretle
   - **Add .gitignore**: Python seç
3. **"Create repository"** tıkla

## 💻 Adım 3: Bilgisayarınızda Hazırlık
Terminal/Command Prompt'ta şu komutları çalıştır:

```bash
# Proje klasörüne git
cd C:\Users\PC\Desktop\recallvanguart

# Git'i başlat (eğer yapılmamışsa)
git init

# Tüm dosyaları ekle
git add .

# İlk commit yap
git commit -m "Sentient Türkiye web sitesi - ilk yükleme"

# GitHub repository'sini bağla
git remote add origin https://github.com/KULLANICI_ADINIZ/sentient-turkiye.git

# Ana branch'i ayarla
git branch -M main

# GitHub'a yükle
git push -u origin main
```

## 🔧 Adım 4: Kullanıcı Adınızı Değiştirin
Yukarıdaki komutlarda `KULLANICI_ADINIZ` yerine GitHub'daki gerçek kullanıcı adınızı yazın.

Örnek:
```bash
git remote add origin https://github.com/ahmet123/sentient-turkiye.git
```

## ✅ Adım 5: Kontrol Et
1. GitHub'da repository'nizi açın
2. Tüm dosyaların yüklendiğini kontrol edin:
   - `sentient_web_app.py`
   - `templates/` klasörü
   - `requirements.txt`
   - Diğer dosyalar

## 🎯 Adım 6: Netlify'a Bağla
1. **https://netlify.app/** git
2. **"Add new site" → "Import an existing project"**
3. **GitHub** seç
4. **sentient-turkiye** repository'sini seç
5. **Deploy!**

## 🆘 Sorun Giderme
### Eğer git komutları çalışmazsa:
```bash
# Git kurulu mu kontrol et
git --version

# Kurulu değilse: https://git-scm.com/downloads
```

### Eğer "repository already exists" hatası alırsanız:
```bash
# Önce mevcut remote'u sil
git remote remove origin

# Sonra yeni remote ekle
git remote add origin https://github.com/KULLANICI_ADINIZ/sentient-turkiye.git
```

## 💡 İpuçları
- ✅ Her değişiklikten sonra: `git add .`, `git commit -m "açıklama"`, `git push`
- ✅ GitHub Desktop uygulaması da kullanabilirsiniz (daha kolay)
- ✅ Repository'niz public olmalı (Netlify için)
