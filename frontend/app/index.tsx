import React, { useEffect } from 'react';
import { View, ActivityIndicator, StyleSheet } from 'react-native';
import { useRouter } from 'expo-router';
import { useProfile } from '../contexts/ProfileContext';

export default function Index() {
  const { profile, loading, isFirstLaunch } = useProfile();
  const router = useRouter();

  useEffect(() => {
    if (!loading) {
      if (isFirstLaunch || !profile) {
        // First launch - go to onboarding
        router.replace('/(onboarding)/university-selection');
      } else {
        // Has profile - go to main app
        router.replace('/(tabs)');
      }
    }
  }, [loading, isFirstLaunch, profile]);

  return (
    <View style={styles.container}>
      <ActivityIndicator size="large" color="#FF6B9D" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0c0c0c',
    justifyContent: 'center',
    alignItems: 'center',
  },
});
