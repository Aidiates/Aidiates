import React, { createContext, useContext, useState, useEffect } from 'react';
import { Platform, NativeModules } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

type Language = 'en' | 'tr';

interface Translations {
  [key: string]: {
    en: string;
    tr: string;
  };
}

const translations: Translations = {
  appName: { en: 'Confess', tr: 'İtiraf Et' },
  feed: { en: 'Feed', tr: 'Akış' },
  confess: { en: 'Confess', tr: 'İtiraf Et' },
  report: { en: 'Report', tr: 'Şikayet' },
  
  // Feed filters
  turkey: { en: 'Turkey', tr: 'Türkiye' },
  global: { en: 'Global', tr: 'Global' },
  universities: { en: 'Universities', tr: 'Üniversiteler' },
  selectUniversity: { en: 'Select University', tr: 'Üniversite Seç' },
  allUniversities: { en: 'All Universities', tr: 'Tüm Üniversiteler' },
  
  // Confession
  shareConfession: { en: 'Share Your Confession', tr: 'İtirafını Paylaş' },
  anonymous: { en: 'Completely Anonymous', tr: 'Tamamen Anonim' },
  confessionPlaceholder: { en: 'What\'s on your mind?', tr: 'Aklında ne var?' },
  postConfession: { en: 'Post Confession', tr: 'İtirafı Paylaş' },
  posting: { en: 'Posting...', tr: 'Paylaşılıyor...' },
  confessionInfo: { en: 'Your confession is completely anonymous. No one will know it\'s you.', tr: 'İtirafın tamamen anonimdir. Kimse senin olduğunu bilemez.' },
  selectUniversityOptional: { en: 'Select University (Optional)', tr: 'Üniversite Seç (Opsiyonel)' },
  skipUniversity: { en: 'Skip', tr: 'Geç' },
  
  // Report
  reportConfession: { en: 'Report a Confession', tr: 'İtiraf Şikayet Et' },
  reportSubtitle: { en: 'Help us keep the community safe', tr: 'Topluluğu güvende tutmamıza yardımcı ol' },
  confessionId: { en: 'Confession ID', tr: 'İtiraf ID' },
  enterConfessionId: { en: 'Enter confession ID...', tr: 'İtiraf ID girin...' },
  reason: { en: 'Reason', tr: 'Sebep' },
  reasonPlaceholder: { en: 'Why are you reporting this?', tr: 'Neden şikayet ediyorsun?' },
  submitReport: { en: 'Submit Report', tr: 'Şikayeti Gönder' },
  submitting: { en: 'Submitting...', tr: 'Gönderiliyor...' },
  reportInfo: { en: 'Reports are reviewed by our team. False reports may result in restrictions.', tr: 'Şikayetler ekibimiz tarafından incelenir. Yanlış şikayetler kısıtlamalara yol açabilir.' },
  
  // Common
  noConfessions: { en: 'No confessions yet', tr: 'Henüz itiraf yok' },
  error: { en: 'Error', tr: 'Hata' },
  success: { en: 'Success', tr: 'Başarılı' },
  notice: { en: 'Notice', tr: 'Bildirim' },
  emptyConfession: { en: 'Please write something', tr: 'Lütfen bir şeyler yaz' },
  confessionPosted: { en: 'Your confession has been posted!', tr: 'İtirafın paylaşıldı!' },
  submitError: { en: 'Failed to post confession', tr: 'İtiraf paylaşılamadı' },
  fillAllFields: { en: 'Please fill all fields', tr: 'Lütfen tüm alanları doldurun' },
  reportSubmitted: { en: 'Report submitted successfully', tr: 'Şikayet başarıyla gönderildi' },
  reportError: { en: 'Failed to submit report', tr: 'Şikayet gönderilemedi' },
  
  // Comments
  comments: { en: 'Comments', tr: 'Yorumlar' },
  noComments: { en: 'No comments yet', tr: 'Henüz yorum yok' },
  addComment: { en: 'Add a comment...', tr: 'Yorum ekle...' },
  postComment: { en: 'Post', tr: 'Gönder' },
  commentPosted: { en: 'Comment posted!', tr: 'Yorum gönderildi!' },
  commentError: { en: 'Failed to post comment', tr: 'Yorum gönderilemedi' },
  
  // Time
  justNow: { en: 'Just now', tr: 'Az önce' },
  minutesAgo: { en: 'min ago', tr: 'dk önce' },
  hoursAgo: { en: 'h ago', tr: 'sa önce' },
  daysAgo: { en: 'd ago', tr: 'g önce' },
};

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  toggleLanguage: () => void;
  t: (key: string) => string;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [language, setLanguageState] = useState<Language>('tr');

  useEffect(() => {
    loadLanguage();
  }, []);

  const loadLanguage = async () => {
    try {
      const saved = await AsyncStorage.getItem('language');
      if (saved) {
        setLanguageState(saved as Language);
      } else {
        const deviceLanguage = getDeviceLanguage();
        setLanguageState(deviceLanguage);
      }
    } catch (error) {
      console.error('Error loading language:', error);
    }
  };

  const getDeviceLanguage = (): Language => {
    let locale = 'tr';
    
    if (Platform.OS === 'ios') {
      locale = NativeModules.SettingsManager?.settings?.AppleLocale ||
               NativeModules.SettingsManager?.settings?.AppleLanguages?.[0] || 'tr';
    } else if (Platform.OS === 'android') {
      locale = NativeModules.I18nManager?.localeIdentifier || 'tr';
    }

    const langCode = locale.split('_')[0].toLowerCase();
    return langCode === 'tr' ? 'tr' : 'en';
  };

  const setLanguage = async (lang: Language) => {
    try {
      await AsyncStorage.setItem('language', lang);
      setLanguageState(lang);
    } catch (error) {
      console.error('Error saving language:', error);
    }
  };

  const toggleLanguage = () => {
    setLanguage(language === 'en' ? 'tr' : 'en');
  };

  const t = (key: string): string => {
    return translations[key]?.[language] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, toggleLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within LanguageProvider');
  }
  return context;
}
