import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Modal,
  KeyboardAvoidingView,
  Platform,
  ActivityIndicator,
} from 'react-native';
import { FlashList } from '@shopify/flash-list';
import { Ionicons } from '@expo/vector-icons';
import { confessionService } from '../services/api';

interface Comment {
  id: string;
  confession_id: string;
  text: string;
  pseudonym: string;
  avatar: string;
  created_at: string;
}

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
  visible: boolean;
  confession: Confession | null;
  onClose: () => void;
  onReaction: (confessionId: string, emoji: string) => void;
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

export default function ConfessionDetailModal({ visible, confession, onClose, onReaction, universities, language }: Props) {
  const [comments, setComments] = useState<Comment[]>([]);
  const [commentText, setCommentText] = useState('');
  const [loading, setLoading] = useState(false);
  const [posting, setPosting] = useState(false);

  useEffect(() => {
    if (visible && confession) {
      loadComments();
    }
  }, [visible, confession]);

  const loadComments = async () => {
    if (!confession) return;
    setLoading(true);
    try {
      const data = await confessionService.getComments(confession.id);
      setComments(data.reverse());
    } catch (error) {
      console.error('Error loading comments:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePostComment = async () => {
    if (!commentText.trim() || !confession) return;

    setPosting(true);
    try {
      const newComment = await confessionService.addComment(confession.id, commentText.trim());
      setComments(prev => [...prev, newComment]);
      setCommentText('');
    } catch (error) {
      console.error('Error posting comment:', error);
    } finally {
      setPosting(false);
    }
  };

  const getTimeAgo = (date: string) => {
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

  const getUniversityFullDisplay = () => {
    if (!confession || !confession.university_id || confession.university_id === '') return null;
    const uni = universities.find(u => u.id === confession.university_id);
    if (!uni) return null;
    const name = language === 'tr' ? uni.name : uni.name_en;
    const shortName = name.split(' ')[0];
    return `${shortName} (${uni.city})`;
  };

  const universityDisplay = getUniversityFullDisplay();

  if (!confession) return null;

  return (
    <Modal
      visible={visible}
      animationType="slide"
      transparent={false}
      onRequestClose={onClose}
    >
      <KeyboardAvoidingView
        style={styles.container}
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        keyboardVerticalOffset={0}
      >
        {/* Header */}
        <View style={styles.header}>
          <TouchableOpacity onPress={onClose} style={styles.closeButton}>
            <Ionicons name="close" size={28} color="#fff" />
          </TouchableOpacity>
          <Text style={styles.headerTitle}>{language === 'tr' ? 'Yorumlar' : 'Comments'}</Text>
          <View style={styles.placeholder} />
        </View>

        {/* Confession */}
        <View style={styles.confessionContainer}>
          <View style={styles.confessionHeader}>
            <Text style={styles.avatar}>{confession.avatar}</Text>
            <View style={styles.confessionInfo}>
              <Text style={styles.pseudonym}>{confession.pseudonym}</Text>
              {universityDisplay && (
                <Text style={styles.universityText}>{universityDisplay}</Text>
              )}
              <Text style={styles.meta}>
                {confession.region} • {getTimeAgo(confession.created_at)}
              </Text>
            </View>
          </View>
          <Text style={styles.confessionText}>{confession.text}</Text>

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

        {/* Comments List */}
        <View style={styles.commentsSection}>
          <Text style={styles.commentsTitle}>
            {language === 'tr' ? 'Yorumlar' : 'Comments'} ({comments.length})
          </Text>

          {loading ? (
            <View style={styles.loadingContainer}>
              <ActivityIndicator size="small" color="#FF6B9D" />
            </View>
          ) : comments.length === 0 ? (
            <View style={styles.emptyContainer}>
              <Text style={styles.emptyText}>{language === 'tr' ? 'Henüz yorum yok' : 'No comments yet'}</Text>
            </View>
          ) : (
            <FlashList
              data={comments}
              estimatedItemSize={80}
              renderItem={({ item }) => (
                <View style={styles.commentCard}>
                  <Text style={styles.commentAvatar}>{item.avatar}</Text>
                  <View style={styles.commentContent}>
                    <View style={styles.commentHeader}>
                      <Text style={styles.commentPseudonym}>{item.pseudonym}</Text>
                      <Text style={styles.commentTime}>{getTimeAgo(item.created_at)}</Text>
                    </View>
                    <Text style={styles.commentText}>{item.text}</Text>
                  </View>
                </View>
              )}
              keyExtractor={item => item.id}
            />
          )}
        </View>

        {/* Comment Input */}
        <View style={styles.inputContainer}>
          <TextInput
            style={styles.input}
            placeholder={language === 'tr' ? 'Yorum ekle...' : 'Add a comment...'}
            placeholderTextColor="#666"
            value={commentText}
            onChangeText={setCommentText}
            multiline
            maxLength={300}
          />
          <TouchableOpacity
            style={[styles.postButton, (!commentText.trim() || posting) && styles.postButtonDisabled]}
            onPress={handlePostComment}
            disabled={!commentText.trim() || posting}
          >
            <Ionicons name="send" size={20} color="#fff" />
          </TouchableOpacity>
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0c0c0c',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingTop: 60,
    paddingBottom: 16,
    backgroundColor: '#1a1a1a',
  },
  closeButton: {
    padding: 4,
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
  },
  placeholder: {
    width: 36,
  },
  confessionContainer: {
    backgroundColor: '#1a1a1a',
    padding: 16,
    marginBottom: 8,
  },
  confessionHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  avatar: {
    fontSize: 32,
    marginRight: 12,
  },
  confessionInfo: {
    flex: 1,
  },
  pseudonym: {
    color: '#FF6B9D',
    fontSize: 15,
    fontWeight: '600',
    marginBottom: 2,
  },
  universityText: {
    color: '#FF6B9D',
    fontSize: 12,
    marginBottom: 4,
  },
  meta: {
    color: '#666',
    fontSize: 12,
  },
  confessionText: {
    color: '#fff',
    fontSize: 16,
    lineHeight: 24,
    marginBottom: 16,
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
  commentsSection: {
    flex: 1,
    backgroundColor: '#0c0c0c',
  },
  commentsTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
    paddingHorizontal: 16,
    paddingVertical: 12,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingTop: 40,
  },
  emptyText: {
    color: '#666',
    fontSize: 14,
  },
  commentCard: {
    flexDirection: 'row',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#1a1a1a',
  },
  commentAvatar: {
    fontSize: 24,
    marginRight: 12,
  },
  commentContent: {
    flex: 1,
  },
  commentHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 6,
  },
  commentPseudonym: {
    color: '#FF6B9D',
    fontSize: 14,
    fontWeight: '600',
  },
  commentTime: {
    color: '#666',
    fontSize: 12,
  },
  commentText: {
    color: '#fff',
    fontSize: 14,
    lineHeight: 20,
  },
  inputContainer: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    padding: 16,
    backgroundColor: '#1a1a1a',
    borderTopWidth: 1,
    borderTopColor: '#2a2a2a',
    gap: 12,
  },
  input: {
    flex: 1,
    backgroundColor: '#2a2a2a',
    borderRadius: 20,
    paddingHorizontal: 16,
    paddingVertical: 10,
    color: '#fff',
    fontSize: 14,
    maxHeight: 100,
  },
  postButton: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#FF6B9D',
    justifyContent: 'center',
    alignItems: 'center',
  },
  postButtonDisabled: {
    backgroundColor: '#666',
  },
});
