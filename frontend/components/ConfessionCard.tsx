import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useLanguage } from '../contexts/LanguageContext';

interface Confession {
  id: string;
  text: string;
  created_at: string;
  region: string;
  votes: {
    shocked: number;
    laugh: number;
    heart: number;
    shush: number;
    sad: number;
  };
  reports: number;
}

interface Props {
  confession: Confession;
  onReaction: (confessionId: string, emoji: string) => void;
}

const emojiMap = {
  shocked: '😳',
  laugh: '😂',
  heart: '❤️',
  shush: '🤫',
  sad: '🥲',
};

export default function ConfessionCard({ confession, onReaction }: Props) {
  const { t } = useLanguage();

  const getTimeAgo = (date: string) => {
    const now = new Date();
    const created = new Date(date);
    const diffMs = now.getTime() - created.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return t('justNow');
    if (diffMins < 60) return `${diffMins} ${t('minutesAgo')}`;
    if (diffHours < 24) return `${diffHours} ${t('hoursAgo')}`;
    return `${diffDays} ${t('daysAgo')}`;
  };

  return (
    <View style={styles.card}>
      {/* Header */}
      <View style={styles.header}>
        <View style={styles.headerLeft}>
          <Ionicons name="location-outline" size={14} color="#999" />
          <Text style={styles.region}>{confession.region}</Text>
        </View>
        <Text style={styles.time}>{getTimeAgo(confession.created_at)}</Text>
      </View>

      {/* Content */}
      <Text style={styles.text}>{confession.text}</Text>

      {/* ID (for reporting) */}
      <Text style={styles.id}>ID: {confession.id.slice(-6)}</Text>

      {/* Reactions */}
      <View style={styles.reactions}>
        {Object.entries(emojiMap).map(([key, emoji]) => (
          <TouchableOpacity
            key={key}
            style={styles.reactionButton}
            onPress={() => onReaction(confession.id, key)}
          >
            <Text style={styles.emoji}>{emoji}</Text>
            <Text style={styles.reactionCount}>
              {confession.votes[key as keyof typeof confession.votes]}
            </Text>
          </TouchableOpacity>
        ))}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#1a1a1a',
    borderRadius: 16,
    padding: 16,
    marginHorizontal: 16,
    marginVertical: 8,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  headerLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  region: {
    color: '#999',
    fontSize: 12,
  },
  time: {
    color: '#666',
    fontSize: 12,
  },
  text: {
    color: '#fff',
    fontSize: 16,
    lineHeight: 24,
    marginBottom: 12,
  },
  id: {
    color: '#666',
    fontSize: 10,
    marginBottom: 12,
  },
  reactions: {
    flexDirection: 'row',
    gap: 8,
  },
  reactionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#2a2a2a',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 20,
    gap: 4,
  },
  emoji: {
    fontSize: 16,
  },
  reactionCount: {
    color: '#fff',
    fontSize: 12,
    fontWeight: '600',
  },
});
