import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  FlatList,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { useLanguage } from '../../contexts/LanguageContext';
import { useProfile } from '../../contexts/ProfileContext';
import { confessionService } from '../../services/api';

interface University {
  id: string;
  name: string;
  name_en: string;
  city: string;
}

export default function UniversitySelectionScreen() {
  const { t, language } = useLanguage();
  const { setProfile } = useProfile();
  const router = useRouter();
  const [universities, setUniversities] = useState<University[]>([]);
  const [filteredUniversities, setFilteredUniversities] = useState<University[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    loadUniversities();
  }, []);

  useEffect(() => {
    filterUniversities();
  }, [searchQuery, universities]);

  const loadUniversities = async () => {
    try {
      const data = await confessionService.getUniversities();
      setUniversities(data);
      setFilteredUniversities(data);
    } catch (error) {
      console.error('Error loading universities:', error);
    } finally {
      setLoading(false);
    }
  };

  const filterUniversities = () => {
    if (!searchQuery.trim()) {
      setFilteredUniversities(universities);
      return;
    }

    const query = searchQuery.toLowerCase();
    const filtered = universities.filter(
      (uni) =>
        uni.name.toLowerCase().includes(query) ||
        uni.name_en.toLowerCase().includes(query) ||
        uni.city.toLowerCase().includes(query)
    );
    setFilteredUniversities(filtered);
  };

  const handleSelectUniversity = async (university: University) => {
    setCreating(true);
    try {
      // Create profile with selected university
      const profile = await confessionService.createProfile(
        university.id,
        language
      );

      // Save profile with university details
      await setProfile({
        ...profile,
        university_name: university.name,
        university_name_en: university.name_en,
      });

      // Navigate to main app
      router.replace('/(tabs)');
    } catch (error) {
      console.error('Error creating profile:', error);
      setCreating(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#FF6B9D" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Ionicons name="school" size={64} color="#FF6B9D" />
        <Text style={styles.title}>{t('selectUniversity')}</Text>
        <Text style={styles.subtitle}>{t('universitySubtitle')}</Text>
      </View>

      {/* Search */}
      <View style={styles.searchContainer}>
        <Ionicons name="search" size={20} color="#999" style={styles.searchIcon} />
        <TextInput
          style={styles.searchInput}
          placeholder={t('searchUniversity')}
          placeholderTextColor="#666"
          value={searchQuery}
          onChangeText={setSearchQuery}
        />
      </View>

      {/* University List */}
      <FlatList
        data={filteredUniversities}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <TouchableOpacity
            style={styles.universityItem}
            onPress={() => handleSelectUniversity(item)}
            disabled={creating}
          >
            <View style={styles.universityInfo}>
              <Text style={styles.universityName}>
                {language === 'tr' ? item.name : item.name_en}
              </Text>
              <Text style={styles.universityCity}>{item.city}</Text>
            </View>
            <Ionicons name="chevron-forward" size={24} color="#666" />
          </TouchableOpacity>
        )}
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Text style={styles.emptyText}>{t('noUniversitiesFound')}</Text>
          </View>
        }
      />

      {creating && (
        <View style={styles.creatingOverlay}>
          <ActivityIndicator size="large" color="#FF6B9D" />
          <Text style={styles.creatingText}>{t('creatingProfile')}</Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0c0c0c',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#0c0c0c',
  },
  header: {
    alignItems: 'center',
    paddingTop: 60,
    paddingBottom: 32,
    paddingHorizontal: 16,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
    marginTop: 16,
  },
  subtitle: {
    fontSize: 14,
    color: '#999',
    marginTop: 8,
    textAlign: 'center',
  },
  searchContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#1a1a1a',
    marginHorizontal: 16,
    marginBottom: 16,
    borderRadius: 12,
    paddingHorizontal: 16,
  },
  searchIcon: {
    marginRight: 8,
  },
  searchInput: {
    flex: 1,
    color: '#fff',
    fontSize: 16,
    paddingVertical: 16,
  },
  universityItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: '#1a1a1a',
    marginHorizontal: 16,
    marginBottom: 8,
    padding: 16,
    borderRadius: 12,
  },
  universityInfo: {
    flex: 1,
  },
  universityName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 4,
  },
  universityCity: {
    fontSize: 14,
    color: '#999',
  },
  emptyContainer: {
    padding: 32,
    alignItems: 'center',
  },
  emptyText: {
    color: '#666',
    fontSize: 16,
  },
  creatingOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(12, 12, 12, 0.95)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  creatingText: {
    color: '#fff',
    fontSize: 18,
    marginTop: 16,
  },
});
