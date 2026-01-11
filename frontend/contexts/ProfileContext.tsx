import React, { createContext, useContext, useState, useEffect } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { confessionService } from '../services/api';

interface ProfileData {
  pseudonym: string;
  avatar: string;
  university_id: string;
  university_name: string;
  university_name_en: string;
}

interface ProfileContextType {
  profile: ProfileData | null;
  loading: boolean;
  isFirstLaunch: boolean;
  setProfile: (profile: ProfileData) => Promise<void>;
  clearProfile: () => Promise<void>;
}

const ProfileContext = createContext<ProfileContextType | undefined>(undefined);

export function ProfileProvider({ children }: { children: React.ReactNode }) {
  const [profile, setProfileState] = useState<ProfileData | null>(null);
  const [loading, setLoading] = useState(true);
  const [isFirstLaunch, setIsFirstLaunch] = useState(true);

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const savedProfile = await AsyncStorage.getItem('user_profile');
      if (savedProfile) {
        setProfileState(JSON.parse(savedProfile));
        setIsFirstLaunch(false);
      }
    } catch (error) {
      console.error('Error loading profile:', error);
    } finally {
      setLoading(false);
    }
  };

  const setProfile = async (newProfile: ProfileData) => {
    try {
      await AsyncStorage.setItem('user_profile', JSON.stringify(newProfile));
      setProfileState(newProfile);
      setIsFirstLaunch(false);
    } catch (error) {
      console.error('Error saving profile:', error);
    }
  };

  const clearProfile = async () => {
    try {
      await AsyncStorage.removeItem('user_profile');
      setProfileState(null);
      setIsFirstLaunch(true);
    } catch (error) {
      console.error('Error clearing profile:', error);
    }
  };

  return (
    <ProfileContext.Provider value={{ profile, loading, isFirstLaunch, setProfile, clearProfile }}>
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
