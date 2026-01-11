import React, { useState } from 'react';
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
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useLanguage } from '../../contexts/LanguageContext';
import { useProfile } from '../../contexts/ProfileContext';
import { confessionService } from '../../services/api';
import { useRouter } from 'expo-router';

export default function ConfessScreen() {
  const { t } = useLanguage();
  const { profile } = useProfile();
  const router = useRouter();
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const maxLength = 500;

  const handleSubmit = async () => {
    if (!text.trim()) {
      Alert.alert(t('error'), t('emptyConfession'));
      return;
    }

    if (!profile?.university_id) {
      Alert.alert(t('error'), 'Profile not found. Please restart the app.');
      return;
    }

    setLoading(true);
    try {
      const result = await confessionService.createConfession(
        text.trim(),
        profile.university_id
      );
      
      // Show rate limit warning if exists
      if (result.rate_limit?.warning) {
        Alert.alert(t('notice'), result.rate_limit.warning);
      } else {
        Alert.alert(t('success'), t('confessionPosted'));
      }
      
      setText('');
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
          <Ionicons name="chatbubble-ellipses" size={48} color="#FF6B9D" />\n          <Text style={styles.title}>{t('shareConfession')}</Text>
          <Text style={styles.subtitle}>{t('anonymous')}</Text>
          
          {/* Show user's pseudonym & avatar */}
          {profile && (
            <View style={styles.profileBadge}>
              <Text style={styles.profileAvatar}>{profile.avatar}</Text>
              <Text style={styles.profileText}>
                Posting as <Text style={styles.profileName}>{profile.pseudonym}</Text>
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
    marginBottom: 24,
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
});
