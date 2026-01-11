# 📦 Confessly Build Guide

## Prerequisites

1. **Expo Account**
   - Sign up at https://expo.dev
   - Free account works fine for builds

2. **EAS CLI** (Already installed in package.json)
   ```bash
   cd /app/frontend
   npx eas-cli --version
   ```

3. **Login to EAS**
   ```bash
   npx eas-cli login
   # Enter your Expo username/email and password
   ```

---

## Build Process

### Option 1: APK Build (Recommended for Testing)

**Purpose:** Sideload to devices, share with testers, no Play Store needed

```bash
cd /app/frontend

# Initialize EAS project (first time only)
npx eas-cli build:configure

# Build APK
npx eas-cli build --platform android --profile preview

# The build will run on Expo's servers (15-20 mins)
# You'll get a download link when complete
```

**What you get:**
- `.apk` file (~50-70 MB)
- Direct install on any Android device
- No Play Store approval needed
- Perfect for internal testing

---

### Option 2: AAB Build (For Play Store)

**Purpose:** Official Google Play Store submission

```bash
cd /app/frontend

# Build AAB
npx eas-cli build --platform android --profile production

# The build will run on Expo's servers (15-20 mins)
# You'll get a download link when complete
```

**What you get:**
- `.aab` file (~30-40 MB)
- Upload to Google Play Console
- Requires Play Store developer account ($25)
- Optimized for distribution

---

## Local Build (Alternative)

If you want to build locally without uploading to Expo servers:

```bash
cd /app/frontend

# Install Android SDK and set ANDROID_HOME
export ANDROID_HOME=$HOME/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/emulator
export PATH=$PATH:$ANDROID_HOME/tools
export PATH=$PATH:$ANDROID_HOME/tools/bin
export PATH=$PATH:$ANDROID_HOME/platform-tools

# Build locally
npx eas-cli build --platform android --profile preview --local

# Output: android-build.apk in current directory
```

---

## Build Profiles Explained

### `eas.json` Configuration

```json
{
  "build": {
    "preview": {
      "distribution": "internal",
      "android": {
        "buildType": "apk"  ← APK for testing
      }
    },
    "production": {
      "android": {
        "buildType": "app-bundle"  ← AAB for Play Store
      }
    }
  }
}
```

---

## Testing the Build

### Install APK on Android Device

**Method 1: USB Cable**
```bash
# Enable USB debugging on your device
adb install confessly-preview.apk
```

**Method 2: Direct Download**
1. Upload APK to Google Drive / Dropbox
2. Download on Android device
3. Enable "Install from Unknown Sources"
4. Tap APK to install

**Method 3: QR Code**
- Generate QR code from APK download link
- Scan with device camera
- Install directly

---

## Build Troubleshooting

### Issue: "No EAS project ID"
**Solution:**
```bash
cd /app/frontend
npx eas-cli init
# Follow prompts to create new project
```

### Issue: "Build failed - Gradle error"
**Solution:**
- Check `android` section in app.json
- Verify package name: `com.confessly.app`
- Ensure version codes are integers

### Issue: "Keystore error"
**Solution:**
- EAS automatically manages keystores
- For first build, it creates a new keystore
- Keep keystore safe for future updates

### Issue: "Build takes too long"
**Solution:**
- Normal build time: 15-20 minutes
- If >30 mins, check Expo status page
- Can cancel and retry: `eas build --clear-cache`

---

## Play Store Submission

### Prerequisites
1. **Google Play Developer Account** ($25 one-time fee)
2. **AAB Build** from production profile
3. **Store Assets:**
   - App icon (512x512 PNG)
   - Feature graphic (1024x500 PNG)
   - Screenshots (at least 2)
   - Privacy policy URL
   - App description (TR + EN)

### Steps
1. Go to https://play.google.com/console
2. Create new app
3. Upload AAB file
4. Fill out store listing
5. Complete content rating questionnaire
6. Set pricing (Free)
7. Select countries (Turkey + International)
8. Submit for review (2-7 days)

---

## Version Management

### Updating the App

**For Patch Updates (1.0.0 → 1.0.1):**
```json
// app.json
{
  "version": "1.0.1",
  "android": {
    "versionCode": 2  // Increment by 1
  }
}
```

**For Minor Updates (1.0.0 → 1.1.0):**
```json
{
  "version": "1.1.0",
  "android": {
    "versionCode": 3  // Increment by 1
  }
}
```

**Then rebuild:**
```bash
npx eas-cli build --platform android --profile production
```

---

## Distribution Checklist

### Before Building
- [ ] All features tested on dev server
- [ ] Backend API accessible from external network
- [ ] EXPO_PUBLIC_BACKEND_URL set to production URL
- [ ] Version number updated in app.json
- [ ] versionCode incremented (for updates)
- [ ] App icon and splash screen finalized

### After Building
- [ ] APK installed and tested on real device
- [ ] All screens navigate correctly
- [ ] API calls work on mobile network (not just WiFi)
- [ ] Onboarding flow completes
- [ ] Posting, reactions, comments work
- [ ] Language toggle works
- [ ] App doesn't crash on back button
- [ ] Performance is smooth

### For Play Store
- [ ] AAB build complete
- [ ] Store listing ready (title, description, screenshots)
- [ ] Privacy policy published
- [ ] Content rating completed
- [ ] App tested on multiple devices
- [ ] Ready for 2-7 day review period

---

## Build Output

### Successful Build
```
✔ Build complete!

📱 Install and run the app
  https://expo.dev/artifacts/eas/...

📦 Download the build
  https://expo.dev/accounts/.../builds/...
```

### Build Artifacts
- **APK**: Ready to install
- **AAB**: Ready for Play Store
- **Build ID**: For tracking
- **Build logs**: For debugging

---

## Cost Breakdown

| Item | Cost | When |
|------|------|------|
| Expo Account | Free | Always |
| EAS Builds | Free (limited) | First builds |
| EAS Builds (paid) | $29/month | For unlimited builds |
| Play Store Account | $25 | One-time, for store submission |

**For MVP:** Free tier is sufficient for initial builds.

---

## Quick Reference

```bash
# Login
npx eas-cli login

# Build APK (testing)
npx eas-cli build --platform android --profile preview

# Build AAB (Play Store)
npx eas-cli build --platform android --profile production

# Check build status
npx eas-cli build:list

# View build logs
npx eas-cli build:view [BUILD_ID]

# Download build
npx eas-cli build:download [BUILD_ID]
```

---

## Next Steps

1. **Build APK** using preview profile
2. **Test on devices** (minimum 3 different Android versions)
3. **Fix any bugs** found during testing
4. **Build AAB** using production profile
5. **Submit to Play Store** with store listing
6. **Launch!** 🚀

---

## Support

**Build Issues:**
- Check Expo docs: https://docs.expo.dev/build/introduction/
- Expo forums: https://forums.expo.dev
- Discord: https://chat.expo.dev

**App Issues:**
- Review logs in `/var/log/supervisor/`
- Check API connectivity
- Verify MongoDB is accessible

---

**🎉 Ready to build and ship Confessly!**
