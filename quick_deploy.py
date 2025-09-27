#!/usr/bin/env python3
"""
Sentient Türkiye Web Sitesi - Hızlı Deploy Script
Bu script web sitenizi herkese açık hale getirmek için gerekli adımları gösterir.
"""

import os
import subprocess
import sys

def check_requirements():
    """Gerekli dosyaların varlığını kontrol et"""
    required_files = [
        'sentient_web_app.py',
        'templates/sentient/index.html',
        'requirements.txt'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Eksik dosyalar:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ Tüm gerekli dosyalar mevcut!")
    return True

def create_requirements():
    """Requirements.txt dosyası oluştur"""
    if not os.path.exists('requirements.txt'):
        print("📝 requirements.txt dosyası oluşturuluyor...")
        requirements = [
            "Flask==2.3.3",
            "gunicorn==21.2.0",
            "python-dotenv==1.0.0"
        ]
        
        with open('requirements.txt', 'w') as f:
            for req in requirements:
                f.write(f"{req}\n")
        
        print("✅ requirements.txt oluşturuldu!")
    else:
        print("✅ requirements.txt zaten mevcut!")

def create_procfile():
    """Procfile oluştur (Heroku için)"""
    if not os.path.exists('Procfile'):
        print("📝 Procfile oluşturuluyor...")
        with open('Procfile', 'w') as f:
            f.write("web: gunicorn sentient_web_app:app --bind 0.0.0.0:$PORT")
        print("✅ Procfile oluşturuldu!")
    else:
        print("✅ Procfile zaten mevcut!")

def show_deployment_options():
    """Deployment seçeneklerini göster"""
    print("\n" + "="*60)
    print("🚀 SENTIENT TÜRKİYE WEB SİTESİ - DEPLOYMENT SEÇENEKLERİ")
    print("="*60)
    
    print("\n1️⃣ RAILWAY (Önerilen - En Kolay)")
    print("   🌐 https://railway.app")
    print("   ✅ Ücretsiz")
    print("   ✅ Otomatik deploy")
    print("   ✅ Custom domain")
    
    print("\n2️⃣ RENDER (Popüler)")
    print("   🌐 https://render.com")
    print("   ✅ Ücretsiz")
    print("   ✅ GitHub entegrasyonu")
    print("   ✅ SSL sertifikası")
    
    print("\n3️⃣ HEROKU (Klasik)")
    print("   🌐 https://heroku.com")
    print("   ⚠️ Ücretli (ücretsiz plan kaldırıldı)")
    print("   ✅ Güvenilir")
    
    print("\n4️⃣ VERCEL (Frontend)")
    print("   🌐 https://vercel.com")
    print("   ✅ Ücretsiz")
    print("   ✅ Hızlı")
    
    print("\n" + "="*60)
    print("📋 DEPLOYMENT ADIMLARI")
    print("="*60)
    
    print("\n1. GitHub'a yükle:")
    print("   git add .")
    print("   git commit -m 'Ready for deployment'")
    print("   git push origin main")
    
    print("\n2. Hosting platformunda:")
    print("   - Repository'yi bağla")
    print("   - Otomatik deploy'u bekle")
    print("   - URL'i al")
    
    print("\n3. Custom domain (isteğe bağlı):")
    print("   - Kendi domain'inizi ekleyin")
    print("   - DNS ayarlarını yapın")

def main():
    print("🌟 Sentient Türkiye Web Sitesi - Deployment Hazırlığı")
    print("-" * 50)
    
    # Dosya kontrolü
    if not check_requirements():
        print("\n❌ Lütfen eksik dosyaları oluşturun!")
        return
    
    # Gerekli dosyaları oluştur
    create_requirements()
    create_procfile()
    
    # Deployment seçeneklerini göster
    show_deployment_options()
    
    print("\n🎉 Hazır! Web sitenizi deploy edebilirsiniz!")
    print("\n💡 En kolay yöntem: Railway.app kullanın!")

if __name__ == "__main__":
    main()
