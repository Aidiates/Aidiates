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
import { confessionService } from '../../services/api';

export default function ReportScreen() {
  const { t } = useLanguage();
  const [confessionId, setConfessionId] = useState('');
  const [reason, setReason] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    if (!confessionId.trim() || !reason.trim()) {
      Alert.alert(t('error'), t('fillAllFields'));
      return;
    }

    setLoading(true);
    try {
      await confessionService.reportConfession(confessionId.trim(), reason.trim());
      Alert.alert(t('success'), t('reportSubmitted'));
      setConfessionId('');
      setReason('');
    } catch (error) {
      console.error('Error submitting report:', error);
      Alert.alert(t('error'), t('reportError'));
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
          <Ionicons name="flag" size={48} color="#FF6B9D" />
          <Text style={styles.title}>{t('reportConfession')}</Text>
          <Text style={styles.subtitle}>{t('reportSubtitle')}</Text>
        </View>

        <View style={styles.inputGroup}>
          <Text style={styles.label}>{t('confessionId')}</Text>
          <TextInput
            style={styles.input}
            placeholder={t('enterConfessionId')}
            placeholderTextColor="#666"
            value={confessionId}
            onChangeText={setConfessionId}
          />
        </View>

        <View style={styles.inputGroup}>
          <Text style={styles.label}>{t('reason')}</Text>
          <TextInput
            style={[styles.input, styles.textArea]}
            placeholder={t('reasonPlaceholder')}
            placeholderTextColor="#666"
            value={reason}
            onChangeText={setReason}
            multiline
            numberOfLines={4}
            textAlignVertical="top"
          />
        </View>

        <TouchableOpacity
          style={[styles.submitButton, loading && styles.submitButtonDisabled]}
          onPress={handleSubmit}
          disabled={loading || !confessionId.trim() || !reason.trim()}
        >
          {loading ? (
            <Text style={styles.submitButtonText}>{t('submitting')}</Text>
          ) : (
            <>
              <Ionicons name="checkmark-circle" size={20} color="#fff" />
              <Text style={styles.submitButtonText}>{t('submitReport')}</Text>
            </>
          )}
        </TouchableOpacity>

        <View style={styles.infoBox}>
          <Ionicons name="information-circle-outline" size={20} color="#FF6B9D" />
          <Text style={styles.infoText}>{t('reportInfo')}</Text>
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
    textAlign: 'center',
  },
  inputGroup: {
    marginBottom: 24,
  },
  label: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#1a1a1a',
    color: '#fff',
    fontSize: 16,
    padding: 16,
    borderRadius: 12,
  },
  textArea: {
    minHeight: 120,
    textAlignVertical: 'top',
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
