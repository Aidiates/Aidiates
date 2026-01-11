import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  Modal,
  FlatList,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Fuse from 'fuse.js';
import { useLanguage } from '../../contexts/LanguageContext';
import { useProfile } from '../../contexts/ProfileContext';
import { confessionService } from '../../services/api';
import { useRouter } from 'expo-router';

export default function ConfessScreen() {
  const { t, language } = useLanguage();
  const { profile } = useProfile();
  const router = useRouter();
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [universities, setUniversities] = useState([]);
  const [selectedUniversity, setSelectedUniversity] = useState(null);
  const [uniModalVisible, setUniModalVisible] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const maxLength = 500;

  useEffect(() => {
    loadUniversities();
  }, []);

  const loadUniversities = async () => {
    try {
      const data = await confessionService.getUniversities();
      setUniversities(data);
    } catch (error) {
      console.error('Error loading universities:', error);
    }
  };

  // Fuzzy search logic
  const getFilteredUniversities = () => {
    if (!searchQuery.trim()) return universities;
    
    const fuse = new Fuse(universities, {
      keys: ['name', 'name_en', 'city'],
      threshold: 0.4,
      distance: 100,
    });
    
    const results = fuse.search(searchQuery);
    return results.map(result => result.item);
  };

  const filteredUniversities = getFilteredUniversities();

  const handleSubmit = async () => {
    if (!text.trim()) {
      Alert.alert(t('error'), t('emptyConfession'));
      return;
    }

    setLoading(true);
    try {
      const result = await confessionService.createConfession(
        text.trim(),
        selectedUniversity?.id
      );
      
      if (result.rate_limit?.warning) {
        Alert.alert(t('notice'), result.rate_limit.warning);
      } else {
        Alert.alert(t('success'), t('confessionPosted'));
      }
      
      setText('');
      setSelectedUniversity(null);
      router.push('/(tabs)');
    } catch (error) {
      console.error('Error submitting confession:', error);
      Alert.alert(t('error'), t('submitError'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView contentContainerStyle={styles.scrollContent}>
        <View style={styles.header}>
          <Ionicons name="chatbubble-ellipses" size={48} color="#FF6B9D" />
          <Text style={styles.title}>{t('shareConfession')}</Text>
          <Text style={styles.subtitle}>{t('anonymous')}</Text>
          
          {profile && (
            <View style={styles.profileBadge}>
              <Text style={styles.profileAvatar}>{profile.avatar}</Text>
              <Text style={styles.profileText}>
                {language === 'tr' ? 'Şu şekilde paylaşılacak' : 'Posting as'} <Text style={styles.profileName}>{profile.pseudonym}</Text>
              </Text>
            </View>
          )}
        </View>

        <View style={styles.inputContainer}>
          <TextInput
            style={styles.input}
            placeholder={t('confessionPlaceholder')}
            placeholderTextColor="#666"
            value={text}
            onChangeText={setText}
            multiline
            maxLength={maxLength}
            textAlignVertical="top"
          />
          <Text style={styles.counter}>
            {text.length}/{maxLength}
          </Text>
        </View>

        {/* University Selection (Optional) */}
        <TouchableOpacity
          style={styles.universitySelector}
          onPress={() => setUniModalVisible(true)}
        >
          <Ionicons name="school" size={20} color="#FF6B9D" />
          <Text style={styles.universitySelectorText}>
            {selectedUniversity 
              ? (language === 'tr' ? selectedUniversity.name : selectedUniversity.name_en)
              : t('selectUniversityOptional')
            }
          </Text>
          {selectedUniversity && (
            <TouchableOpacity
              onPress={(e) => {
                e.stopPropagation();
                setSelectedUniversity(null);
              }}
              style={styles.clearButton}
            >
              <Ionicons name="close-circle" size={20} color="#666" />
            </TouchableOpacity>
          )}
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.submitButton, loading && styles.submitButtonDisabled]}
          onPress={handleSubmit}
          disabled={loading || !text.trim()}
        >
          {loading ? (
            <Text style={styles.submitButtonText}>{t('posting')}</Text>
          ) : (
            <>
              <Ionicons name="send" size={20} color="#fff" />
              <Text style={styles.submitButtonText}>{t('postConfession')}</Text>
            </>
          )}
        </TouchableOpacity>

        <View style={styles.infoBox}>
          <Ionicons name="information-circle-outline" size={20} color="#FF6B9D" />
          <Text style={styles.infoText}>{t('confessionInfo')}</Text>
        </View>
      </ScrollView>

      {/* University Selection Modal */}
      <Modal
        visible={uniModalVisible}
        animationType="slide"
        transparent={true}
        onRequestClose={() => setUniModalVisible(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>{t('selectUniversity')}</Text>
              <TouchableOpacity onPress={() => setUniModalVisible(false)}>
                <Ionicons name="close" size={28} color="#fff" />
              </TouchableOpacity>
            </View>
            <View style={styles.searchContainer}>
              <Ionicons name="search" size={20} color="#999" />
              <TextInput
                style={styles.searchInput}
                placeholder={language === 'tr' ? 'Üniversite ara...' : 'Search university...'}
                placeholderTextColor="#666"
                value={searchQuery}
                onChangeText={setSearchQuery}
                autoCapitalize="none"
              />
              {searchQuery.length > 0 && (
                <TouchableOpacity onPress={() => setSearchQuery('')}>
                  <Ionicons name="close-circle" size={20} color="#666" />
                </TouchableOpacity>
              )}
            </View>
            <TouchableOpacity
              style={styles.skipButton}
              onPress={() => {
                setSelectedUniversity(null);
                setUniModalVisible(false);
                setSearchQuery('');
              }}
            >
              <Text style={styles.skipButtonText}>{t('skipUniversity')}</Text>
            </TouchableOpacity>
            <FlatList
              data={filteredUniversities}
              keyExtractor={item => item.id}
              renderItem={({ item }) => (
                <TouchableOpacity
                  style={styles.uniItem}
                  onPress={() => {
                    setSelectedUniversity(item);
                    setUniModalVisible(false);
                    setSearchQuery('');
                  }}
                >
                  <Text style={styles.uniName}>
                    {language === 'tr' ? item.name : item.name_en}
                  </Text>
                  <Text style={styles.uniCity}>{item.city}</Text>
                </TouchableOpacity>
              )}
            />
          </View>
        </View>
      </Modal>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0c0c0c',
  },
  scrollContent: {
    flexGrow: 1,
    paddingTop: 60,
    paddingHorizontal: 16,
  },
  header: {
    alignItems: 'center',
    marginBottom: 32,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginTop: 16,
  },
  subtitle: {
    fontSize: 14,
    color: '#999',
    marginTop: 8,
  },
  profileBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#1a1a1a',
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 20,
    marginTop: 16,
    gap: 8,
  },
  profileAvatar: {
    fontSize: 24,
  },
  profileText: {
    color: '#999',
    fontSize: 14,
  },
  profileName: {
    color: '#FF6B9D',
    fontWeight: '600',
  },
  inputContainer: {
    backgroundColor: '#1a1a1a',
    borderRadius: 16,
    padding: 16,
    marginBottom: 16,
    minHeight: 200,
  },
  input: {
    color: '#fff',
    fontSize: 16,
    lineHeight: 24,
    flex: 1,
  },
  counter: {
    color: '#666',
    fontSize: 12,
    textAlign: 'right',
    marginTop: 8,
  },
  universitySelector: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#1a1a1a',
    padding: 16,
    borderRadius: 12,
    marginBottom: 24,
    gap: 12,
  },
  universitySelectorText: {
    flex: 1,
    color: '#fff',
    fontSize: 14,
  },
  clearButton: {
    padding: 4,
  },
  submitButton: {
    backgroundColor: '#FF6B9D',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 16,
    borderRadius: 12,
    gap: 8,
    marginBottom: 24,
  },
  submitButtonDisabled: {
    backgroundColor: '#666',
  },
  submitButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  infoBox: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    backgroundColor: '#1a1a1a',
    padding: 16,
    borderRadius: 12,
    gap: 12,
  },
  infoText: {
    flex: 1,
    color: '#999',
    fontSize: 14,
    lineHeight: 20,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.9)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#1a1a1a',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    paddingTop: 20,
    maxHeight: '80%',
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingBottom: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#2a2a2a',
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
  },
  skipButton: {
    padding: 16,
    alignItems: 'center',
    borderBottomWidth: 1,
    borderBottomColor: '#2a2a2a',
  },
  skipButtonText: {
    color: '#FF6B9D',
    fontSize: 16,
    fontWeight: '600',
  },
  uniItem: {
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#2a2a2a',
  },
  uniName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 4,
  },
  uniCity: {
    fontSize: 14,
    color: '#999',
  },
  searchContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#2a2a2a',
    marginHorizontal: 20,
    marginVertical: 16,
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 12,
    gap: 10,
  },
  searchInput: {
    flex: 1,
    color: '#fff',
    fontSize: 16,
  },
});
