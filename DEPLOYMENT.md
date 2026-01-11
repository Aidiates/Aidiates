# İTİRAF ET - PRODUCTION DEPLOYMENT KILAVUZU

## 🚀 PRODUCTION PIPELINE TAMAMEN HAZIR

### ✅ Kurulumlar Tamamlandı

1. **EAS Build Yapılandırması** ✅
   - Development, Preview, Production profilleri
   - Otomatik version increment
   - APK + AAB build desteği

2. **Sentry Entegrasyonu** ✅
   - Crash & error tracking
   - Sourcemap upload otomasyonu
   - Production & preview ortam ayrımı

3. **OTA Updates** ✅
   - Expo Updates entegrasyonu
   - Production & preview channel'ları
   - Otomatik güncelleme kontrolü

4. **CI/CD Pipeline** ✅
   - GitHub Actions workflow
   - Otomatik build tetikleme
   - OTA update deployment

---

## 📦 BUILD KOMUTLARI

### Manuel Build (Tek Seferlik)

```bash
cd /app/frontend

# Preview APK (internal testing)
EXPO_TOKEN=MrlgDbU3KOFUDnQpP9vmemNRrA1yUVCWHVZRno4S \
eas build --platform android --profile preview

# Production APK (sideload)
EXPO_TOKEN=MrlgDbU3KOFUDnQpP9vmemNRrA1yUVCWHVZRno4S \
eas build --platform android --profile production-apk

# Production AAB (Play Store)
EXPO_TOKEN=MrlgDbU3KOFUDnQpP9vmemNRrA1yUVCWHVZRno4S \
eas build --platform android --profile production
```

### Otomatik Build (GitHub Actions)

```bash
# main branch'e push → Preview build
git push origin main

# production branch'e push → Production build
git push origin production

# Tag ile production build
git tag -a v1.0.0 -m "Release 1.0.0"
git push --tags
```

---

## 🔄 OTA GÜNCELLEME (Zero Downtime)

### Code-only değişiklikler için (Native build gerektirmez)

```bash
cd /app/frontend

# Preview environment'a güncelleme
EXPO_TOKEN=MrlgDbU3KOFUDnQpP9vmemNRrA1yUVCWHVZRno4S \
eas update --branch preview --message "Hotfix: Bug düzeltmesi"

# Production'a güncelleme
EXPO_TOKEN=MrlgDbU3KOFUDnQpP9vmemNRrA1yUVCWHVZRno4S \
eas update --branch production --message "Feature: Yeni özellik"
```

**OTA Çalışma Prensibi:**
- Kullanıcılar uygulamayı açtığında otomatik güncelleme kontrolü
- Güncelleme varsa arka planda indirilir
- Sonraki açılışta yeni versiyon aktif olur
- Native kod değişikliği yoksa build gerekmez

---

## 📱 INTERNAL TEST DAĞITIMI

### Google Play Internal Testing

1. **İlk Production AAB Build**:
```bash
EXPO_TOKEN=MrlgDbU3KOFUDnQpP9vmemNRrA1yUVCWHVZRno4S \
eas build --platform android --profile production
```

2. **Play Console'a Upload**:
```bash
# Otomatik submit (service account gerekli)
EXPO_TOKEN=MrlgDbU3KOFUDnQpP9vmemNRrA1yUVCWHVZRno4S \
eas submit --platform android --profile production --track internal
```

3. **Manuel Upload**:
   - https://play.google.com/console adresine git
   - Testing → Internal testing
   - AAB'yi yükle
   - Test grubunu oluştur
   - Test linkini paylaş

---

## 🔍 SENTRY SETUP (Crash Tracking)

### 1. Sentry Projesi Oluştur

```bash
# Sentry.io'ya git: https://sentry.io
# Yeni proje oluştur
# Organization: itiraf-et
# Project: itiraf-mobile
# Platform: React Native
```

### 2. DSN'i app.json'a Ekle

`/app/frontend/app.json`:
```json
"extra": {
  "sentryDsn": "https://YOUR_DSN@sentry.io/PROJECT_ID"
}
```

### 3. Build & Deploy

OTA update yap veya yeni build al - Sentry otomatik aktif olacak.

---

## 🎯 VERSION MANAGEMENT

### Semantic Versioning

```bash
# Patch (1.0.0 → 1.0.1) - Bug fixes
npm version patch

# Minor (1.0.0 → 1.1.0) - Yeni özellikler
npm version minor

# Major (1.0.0 → 2.0.0) - Breaking changes
npm version major
```

### EAS Auto Increment

Production build'de version otomatik artar (eas.json'da ayarlandı):
```json
"autoIncrement": true
```

---

## 🚦 DEPLOYMENT WORKFLOW

### 1. Feature Development

```bash
# Feature branch oluştur
git checkout -b feature/yeni-ozellik

# Kod yaz
# ...

# Commit & push
git add .
git commit -m "feat: Yeni özellik eklendi"
git push origin feature/yeni-ozellik

# Pull request aç
```

### 2. Preview Testing

```bash
# main'e merge et
git checkout main
git merge feature/yeni-ozellik
git push origin main

# GitHub Actions otomatik preview build başlatır
# Ya da OTA update yapar
```

### 3. Production Release

```bash
# production branch'e merge
git checkout production
git merge main
git push origin production

# Ya da tag ile
git tag -a v1.1.0 -m "Release 1.1.0"
git push --tags

# Otomatik production build başlar
```

---

## 📊 BUILD DURUMU TAKİBİ

### EAS Dashboard
https://expo.dev/accounts/atesburda/projects/itiraf/builds

### Build Statusları
- **Queued**: Sırada bekliyor
- **Building**: Build ediliyor (10-15 dakika)
- **Finished**: Başarılı - APK/AAB hazır
- **Failed**: Hata - Logları incele

### Build Artifacts İndirme
- Dashboard'dan "Download" tıkla
- APK → Direkt cihazlara yükle
- AAB → Play Console'a upload et

---

## 🔧 TROUBLESHOOTİNG

### Build Fails

```bash
# Build loglarını incele
eas build:list
eas build:view [BUILD_ID]

# Cache temizle
eas build --clear-cache
```

### OTA Update Çalışmıyor

```bash
# Update status kontrol
eas update:list --branch production

# Manuel update kontrolü app'te
# Ayarlar → Check for updates
```

### Sentry Events Görünmüyor

```bash
# DSN doğru mu kontrol et
cat app.json | grep sentryDsn

# Test hatası gönder (development'ta)
throw new Error("Sentry test");
```

---

## ✅ PRODUCTION CHECKLIST

### Build Öncesi
- [ ] Version numarası güncellenmiş
- [ ] Sentry DSN doğru
- [ ] Backend API URL production
- [ ] Debug modlar kapatılmış
- [ ] Konsol logları temizlenmiş

### Build Sonrası
- [ ] APK/AAB indirilmiş
- [ ] Internal test grubuna dağıtılmış
- [ ] Tüm özellikler test edilmiş
- [ ] Crash yokmuş Sentry'de kontrol edilmiş
- [ ] OTA update test edilmiş

### Production'a Çıkmadan
- [ ] Play Store listing hazır
- [ ] Screenshots hazır
- [ ] Privacy policy yayınlanmış
- [ ] Final test tamamlanmış
- [ ] Rollback planı hazır

---

## 🎉 İLK PRODUCTION BUILD

### Adım Adım

1. **Keystore Oluştur** (İlk sefer):
   - https://expo.dev/accounts/atesburda/projects/itiraf/builds
   - "Create a build" → Android → production
   - Keystore otomatik oluşturulacak

2. **Build Başlat**:
```bash
cd /app/frontend
EXPO_TOKEN=MrlgDbU3KOFUDnQpP9vmemNRrA1yUVCWHVZRno4S \
eas build --platform android --profile production
```

3. **15-20 Dakika Bekle**

4. **AAB İndir**

5. **Play Console'a Upload**:
   - https://play.google.com/console
   - Testing → Internal testing
   - AAB upload et

6. **Test Grubunu Oluştur**

7. **Test Linkini Paylaş** 🎉

---

## 📞 DESTEK

**Expo Dashboard**: https://expo.dev/accounts/atesburda/projects/itiraf
**Sentry Dashboard**: https://sentry.io/organizations/itiraf-et
**Play Console**: https://play.google.com/console

**Dokümantasyon**:
- EAS Build: https://docs.expo.dev/build/introduction/
- EAS Update: https://docs.expo.dev/eas-update/introduction/
- EAS Submit: https://docs.expo.dev/submit/introduction/

---

**🚀 Production pipeline tam hazır! Feature eklerken sadece kod yaz, build otomatik!**
