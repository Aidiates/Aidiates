# 🎭 Confessly - Anonymous University Confession App

**Version:** 1.0.0 Production  
**Package:** com.confessly.app  
**Platform:** Android (iOS coming soon)

## 📱 Overview

Confessly is a viral anonymous confession platform designed for Turkish universities. Post confessions, react with emojis, comment anonymously, and explore what your university community is really thinking.

### ✨ Key Features

- **🎭 Anonymous Personas**: Auto-generated pseudonyms + emoji avatars
- **🏫 University Segmentation**: Filter by University / Turkey / Global
- **⚡ Fast Posting**: 2-tap confession creation
- **😍 5 Reactions**: Shocked, Laugh, Heart, Shush, Sad
- **💬 Comments**: Full threaded discussions
- **🌍 Bilingual**: Turkish (default) + English toggle
- **🚫 No Login**: Zero identity friction, device-based profiles
- **📊 Trending Algorithm**: Smart feed mixing trending + fresh + random
- **🛡️ Soft Rate Limiting**: Abuse prevention without blocking users
- **📱 Production Ready**: APK + AAB builds for distribution

---

## 🚀 Quick Start

### Test the App Now

**Mobile Testing (Recommended):**
1. Install Expo Go app from Play Store
2. Scan QR code from Expo dev server
3. Experience the full native app

**Web Preview:**
- Visit: http://localhost:3000
- Note: Mobile features work best on actual devices

---

## 📦 Building for Production

### APK Build (Internal Testing)
```bash
cd /app/frontend
npx eas-cli build --platform android --profile preview --local
```

### AAB Build (Play Store)
```bash
cd /app/frontend
npx eas-cli build --platform android --profile production --local
```

Build output will be in `/app/frontend/` directory.

---

## 📡 API Endpoints

**Base URL:** `http://localhost:8001/api`

### Core Endpoints
- `GET /universities` - List all universities
- `POST /profile` - Create/get user profile  
- `GET /confessions?filter=university&university_id=xxx` - Get feed
- `POST /confession` - Create confession
- `POST /reaction` - Add emoji reaction
- `GET /confession/{id}/comments` - Get comments
- `POST /confession/{id}/comment` - Add comment
- `POST /report` - Report confession

---

## 🎨 Features Implemented

### ✅ Core Features (100%)
- [x] Onboarding with university selection
- [x] Pseudonym + avatar generation
- [x] 3-tab feed (University/Turkey/Global)
- [x] Confession posting with rate limiting
- [x] 5 emoji reactions
- [x] Comments system (oldest→newest)
- [x] Reporting system
- [x] Turkish + English localization
- [x] Dark mode UI
- [x] Infinite scroll
- [x] Pull to refresh
- [x] Trending algorithm

### 🎯 Production Ready
- [x] EAS Build configured
- [x] app.json production settings
- [x] Package: com.confessly.app
- [x] Zero unnecessary permissions
- [x] Optimized bundle size
- [x] Error handling
- [x] Empty states
- [x] Loading states

---

## 🧪 Testing Status

**Backend:** ✅ All APIs functional  
**Frontend:** ✅ All screens working  
**Comments:** ✅ Fully integrated  
**Builds:** ⚠️  Ready to build (requires EAS account)

---

## 📂 Key Files

```
/app/backend/server.py          - FastAPI server
/app/frontend/app.json          - Production config
/app/frontend/eas.json          - Build profiles
/app/frontend/app/(tabs)/       - Main screens
/app/frontend/components/       - Reusable components
/app/frontend/contexts/         - State management
```

---

## 🎭 How Confessly Works

1. **First Launch**: Select university → Get pseudonym + avatar
2. **Browse**: See confessions from University/Turkey/Global
3. **Post**: 2-tap anonymous confession (max 500 chars)
4. **React**: 5 emoji reactions per confession
5. **Comment**: Tap confession → Full discussion thread
6. **Moderate**: Report inappropriate content

---

## 🔧 Configuration

**MongoDB:** Already configured  
**API URL:** Set in frontend/.env  
**Build Settings:** Configured in app.json & eas.json  

---

## 📱 Distribution

### Internal Testing (APK)
- Build APK using EAS preview profile
- Share directly with testers
- No Play Store approval needed

### Play Store (AAB)
- Build AAB using EAS production profile
- Submit to Google Play Console
- Requires developer account ($25 one-time)

---

## 🚀 Launch Checklist

- [x] All features implemented
- [x] Backend APIs tested
- [x] Frontend UI polished
- [x] Comments working
- [x] Production config set
- [ ] Build APK
- [ ] Test on real devices
- [ ] Build AAB
- [ ] Submit to Play Store

---

**🎉 Confessly is ready for production deployment!**

**Next Steps:**
1. Build APK for internal testing
2. Test on multiple Android devices
3. Build AAB for Play Store submission
4. Launch to universities!
