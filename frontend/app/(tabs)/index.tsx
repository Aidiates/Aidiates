import React, { useState, useEffect, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  RefreshControl,
  ActivityIndicator,
  TouchableOpacity,
  ScrollView,
} from 'react-native';
import { FlashList } from '@shopify/flash-list';
import { Ionicons } from '@expo/vector-icons';
import { useLanguage } from '../../contexts/LanguageContext';
import { useProfile } from '../../contexts/ProfileContext';
import { confessionService } from '../../services/api';
import ConfessionCard from '../../components/ConfessionCard';
import ConfessionDetailModal from '../../components/ConfessionDetailModal';

type FeedFilter = 'university' | 'turkey' | 'global';

export default function FeedScreen() {
  const { t, language, toggleLanguage } = useLanguage();
  const { profile } = useProfile();
  const [confessions, setConfessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [skip, setSkip] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const [activeFilter, setActiveFilter] = useState<FeedFilter>('university');
  const [selectedConfession, setSelectedConfession] = useState(null);
  const [modalVisible, setModalVisible] = useState(false);

  const loadConfessions = async (refresh = false) => {
    try {
      const newSkip = refresh ? 0 : skip;
      const data = await confessionService.getConfessions(
        newSkip,
        20,
        activeFilter,
        profile?.university_id
      );
      
      if (refresh) {
        setConfessions(data);
        setSkip(data.length);
      } else {
        setConfessions(prev => [...prev, ...data]);
        setSkip(prev => prev + data.length);
      }
      
      if (data.length < 20) {
        setHasMore(false);
      }
    } catch (error) {
      console.error('Error loading confessions:', error);
    }
  };

  useEffect(() => {
    loadConfessions(true).finally(() => setLoading(false));
  }, [activeFilter]);

  const onRefresh = useCallback(async () => {
    setRefreshing(true);
    setHasMore(true);
    await loadConfessions(true);
    setRefreshing(false);
  }, [activeFilter]);

  const loadMore = useCallback(async () => {
    if (!loadingMore && hasMore) {
      setLoadingMore(true);
      await loadConfessions(false);
      setLoadingMore(false);
    }
  }, [loadingMore, hasMore, skip, activeFilter]);

  const handleReaction = async (confessionId: string, emoji: string) => {
    try {
      const updated = await confessionService.addReaction(confessionId, emoji);
      setConfessions(prev =>
        prev.map(c => (c.id === confessionId ? updated : c))
      );
    } catch (error) {
      console.error('Error adding reaction:', error);
    }
  };

  const handleFilterChange = (filter: FeedFilter) => {
    if (filter !== activeFilter) {
      setActiveFilter(filter);
      setSkip(0);
      setHasMore(true);
      setLoading(true);
    }
  };

  const renderFooter = () => {
    if (!loadingMore) return null;
    return (
      <View style={styles.footerLoader}>
        <ActivityIndicator size="small" color="#FF6B9D" />
      </View>
    );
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
        <View style={styles.headerTop}>
          <Text style={styles.title}>{t('appName')}</Text>
          <TouchableOpacity onPress={toggleLanguage} style={styles.langButton}>
            <Text style={styles.langText}>{language === 'en' ? 'TR' : 'EN'}</Text>
          </TouchableOpacity>
        </View>

        {/* Filter Tabs */}
        <ScrollView 
          horizontal 
          showsHorizontalScrollIndicator={false}
          style={styles.filterContainer}
          contentContainerStyle={styles.filterContent}
        >
          <TouchableOpacity
            style={[styles.filterTab, activeFilter === 'university' && styles.filterTabActive]}
            onPress={() => handleFilterChange('university')}
          >
            <Ionicons 
              name="school" 
              size={18} 
              color={activeFilter === 'university' ? '#FF6B9D' : '#999'} 
            />
            <Text style={[styles.filterText, activeFilter === 'university' && styles.filterTextActive]}>
              {t('university')}
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.filterTab, activeFilter === 'turkey' && styles.filterTabActive]}
            onPress={() => handleFilterChange('turkey')}
          >
            <Ionicons 
              name="flag" 
              size={18} 
              color={activeFilter === 'turkey' ? '#FF6B9D' : '#999'} 
            />
            <Text style={[styles.filterText, activeFilter === 'turkey' && styles.filterTextActive]}>
              {t('turkey')}
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.filterTab, activeFilter === 'global' && styles.filterTabActive]}
            onPress={() => handleFilterChange('global')}
          >
            <Ionicons 
              name="earth" 
              size={18} 
              color={activeFilter === 'global' ? '#FF6B9D' : '#999'} 
            />
            <Text style={[styles.filterText, activeFilter === 'global' && styles.filterTextActive]}>
              {t('global')}
            </Text>
          </TouchableOpacity>
        </ScrollView>
      </View>

      {/* Feed */}
      <FlashList
        data={confessions}
        renderItem={({ item }) => (
          <ConfessionCard 
            confession={item} 
            onReaction={handleReaction}
            onPress={() => {
              setSelectedConfession(item);
              setModalVisible(true);
            }}
          />
        )}
        keyExtractor={item => item.id}
        estimatedItemSize={200}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={onRefresh}
            tintColor="#FF6B9D"
          />
        }
        onEndReached={loadMore}
        onEndReachedThreshold={0.5}
        ListFooterComponent={renderFooter}
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Ionicons name="chatbubbles-outline" size={64} color="#666" />
            <Text style={styles.emptyText}>{t('noConfessions')}</Text>
          </View>
        }
      />

      {/* Comments Modal */}
      <ConfessionDetailModal
        visible={modalVisible}
        confession={selectedConfession}
        onClose={() => setModalVisible(false)}
        onReaction={handleReaction}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0c0c0c',
  },
  header: {
    backgroundColor: '#1a1a1a',
    paddingTop: 60,
  },
  headerTop: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingBottom: 16,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#FF6B9D',
  },
  langButton: {
    backgroundColor: '#2a2a2a',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
  },
  langText: {
    color: '#FF6B9D',
    fontSize: 14,
    fontWeight: '600',
  },
  filterContainer: {
    paddingBottom: 16,
  },
  filterContent: {
    paddingHorizontal: 16,
    gap: 8,
  },
  filterTab: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 16,
    paddingVertical: 10,
    backgroundColor: '#2a2a2a',
    borderRadius: 20,
    marginRight: 8,
  },
  filterTabActive: {
    backgroundColor: 'rgba(255, 107, 157, 0.2)',
  },
  filterText: {
    color: '#999',
    fontSize: 14,
    fontWeight: '600',
  },
  filterTextActive: {
    color: '#FF6B9D',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#0c0c0c',
  },
  footerLoader: {
    paddingVertical: 20,
    alignItems: 'center',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingTop: 100,
  },
  emptyText: {
    color: '#666',
    fontSize: 16,
    marginTop: 16,
  },
});
