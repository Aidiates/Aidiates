import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

interface Confession {
  id: string;
  text: string;
  created_at: string;
  region: string;
  university_id: string;
  pseudonym: string;
  avatar: string;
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
  onPress?: () => void;
  universities: any[];
  language: string;
}

const emojiMap = {
  shocked: '😳',
  laugh: '😂',
  heart: '❤️',
  shush: '🤫',
  sad: '🥲',
};

export default function ConfessionCard({ confession, onReaction, onPress, universities, language }: Props) {
  const getTimeAgo = (date: string, t: any) => {
    const now = new Date();
    const created = new Date(date);
    const diffMs = now.getTime() - created.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return language === 'tr' ? 'Az önce' : 'Just now';
    if (diffMins < 60) return `${diffMins} ${language === 'tr' ? 'dk önce' : 'min ago'}`;
    if (diffHours < 24) return `${diffHours} ${language === 'tr' ? 'sa önce' : 'h ago'}`;
    return `${diffDays} ${language === 'tr' ? 'g önce' : 'd ago'}`;
  };

  const getUniversityShortName = () => {
    if (!confession.university_id || confession.university_id === '') return null;
    const uni = universities.find(u => u.id === confession.university_id);
    if (!uni) return null;
    // Get first word only (short form)
    const name = language === 'tr' ? uni.name : uni.name_en;
    return name.split(' ')[0];
  };

  const universityShortName = getUniversityShortName();

  return (
    <TouchableOpacity 
      style={styles.card}
      onPress={onPress}
      activeOpacity={onPress ? 0.7 : 1}
    >
      {/* Header */}
      <View style={styles.header}>
        <View style={styles.headerLeft}>
          <Text style={styles.avatar}>{confession.avatar}</Text>
          <View style={styles.userInfo}>
            <View style={styles.nameRow}>
              <Text style={styles.pseudonym}>{confession.pseudonym}</Text>
              {universityShortName && (
                <View style={styles.universityBadge}>
                  <Text style={styles.universityBadgeText}>{universityShortName}</Text>
                </View>
              )}
            </View>
            <View style={styles.metaRow}>
              <Ionicons name="location-outline" size={12} color="#666" />
              <Text style={styles.region}>{confession.region}</Text>
              <Text style={styles.separator}>•</Text>
              <Text style={styles.time}>{getTimeAgo(confession.created_at, null)}</Text>
            </View>
          </View>
        </View>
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
    </TouchableOpacity>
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
    alignItems: 'flex-start',
    marginBottom: 12,
  },
  headerLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  avatar: {
    fontSize: 32,
    marginRight: 12,
  },
  userInfo: {
    flex: 1,
  },
  nameRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 4,
  },
  pseudonym: {
    color: '#FF6B9D',
    fontSize: 15,
    fontWeight: '600',
  },
  universityBadge: {
    backgroundColor: '#2a2a2a',
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
  },
  universityBadgeText: {
    color: '#FF6B9D',
    fontSize: 11,
    fontWeight: '600',
  },
  metaRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  region: {
    color: '#666',
    fontSize: 12,
  },
  separator: {
    color: '#666',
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
