import React, { useEffect } from 'react';
import { View, ActivityIndicator, StyleSheet } from 'react-native';
import { useRouter } from 'expo-router';
import { useProfile } from '../contexts/ProfileContext';

export default function Index() {
  const { profile, loading } = useProfile();
  const router = useRouter();

  useEffect(() => {
    if (!loading && profile) {
      // Profile auto-generated, go straight to app
      router.replace('/(tabs)');
    }
  }, [loading, profile]);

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
