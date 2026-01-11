import React, { createContext, useContext, useState, useEffect } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface ProfileData {
  pseudonym: string;
  avatar: string;
}

interface ProfileContextType {
  profile: ProfileData | null;
  loading: boolean;
  setProfile: (profile: ProfileData) => Promise<void>;
  clearProfile: () => Promise<void>;
}

const ProfileContext = createContext<ProfileContextType | undefined>(undefined);

export function ProfileProvider({ children }: { children: React.ReactNode }) {
  const [profile, setProfileState] = useState<ProfileData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const savedProfile = await AsyncStorage.getItem('user_profile');
      if (savedProfile) {
        setProfileState(JSON.parse(savedProfile));
      } else {
        // Auto-generate profile on first launch
        await generateProfile();
      }
    } catch (error) {
      console.error('Error loading profile:', error);
      await generateProfile();
    } finally {
      setLoading(false);
    }
  };

  const generateProfile = async () => {
    // Generate pseudonym and avatar locally
    const adjectives = [
      'Gizemli', 'Sessiz', 'Cesur', 'Sakin', 'Hızlı', 'Akıllı', 'Şanslı', 'Neşeli',
      'Mystery', 'Silent', 'Brave', 'Calm', 'Swift', 'Smart', 'Lucky', 'Happy'
    ];
    const nouns = [
      'Panda', 'Phoenix', 'Dragon', 'Tiger', 'Owl', 'Fox', 'Wolf', 'Eagle'
    ];
    const avatars = [
      '🐼', '🦊', '🐺', '🦁', '🐯', '🐨', '🐻', '🦉', '🦅', '🐧',
      '🦋', '🐝', '🐞', '🦄', '🐉', '🦖', '🌸', '🌺', '🌻', '🌹',
      '⭐', '💫', '✨', '🌙', '☀️', '🌈', '🔥', '💎', '👑', '🎭'
    ];

    const adj = adjectives[Math.floor(Math.random() * adjectives.length)];
    const noun = nouns[Math.floor(Math.random() * nouns.length)];
    const number = Math.floor(Math.random() * 999) + 1;
    const avatar = avatars[Math.floor(Math.random() * avatars.length)];

    const newProfile = {
      pseudonym: `${adj} ${noun} ${number}`,
      avatar: avatar
    };

    await setProfile(newProfile);
  };

  const setProfile = async (newProfile: ProfileData) => {
    try {
      await AsyncStorage.setItem('user_profile', JSON.stringify(newProfile));
      setProfileState(newProfile);
    } catch (error) {
      console.error('Error saving profile:', error);
    }
  };

  const clearProfile = async () => {
    try {
      await AsyncStorage.removeItem('user_profile');
      setProfileState(null);
    } catch (error) {
      console.error('Error clearing profile:', error);
    }
  };

  return (
    <ProfileContext.Provider value={{ profile, loading, setProfile, clearProfile }}>
      {children}
    </ProfileContext.Provider>
  );
}

export function useProfile() {
  const context = useContext(ProfileContext);
  if (!context) {
    throw new Error('useProfile must be used within ProfileProvider');
  }
  return context;
}
