import React, { useState, useEffect, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  RefreshControl,
  ActivityIndicator,
  TouchableOpacity,
  Modal,
  FlatList,
  TextInput,
} from 'react-native';
import { FlashList } from '@shopify/flash-list';
import { Ionicons } from '@expo/vector-icons';
import Fuse from 'fuse.js';
import { useLanguage } from '../../contexts/LanguageContext';
import { useProfile } from '../../contexts/ProfileContext';
import { confessionService } from '../../services/api';
import ConfessionCard from '../../components/ConfessionCard';
import ConfessionDetailModal from '../../components/ConfessionDetailModal';

type FeedFilter = 'turkey' | 'global' | 'university';

export default function FeedScreen() {
  const { t, language, toggleLanguage } = useLanguage();
  const { profile } = useProfile();
  const [confessions, setConfessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [skip, setSkip] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const [activeFilter, setActiveFilter] = useState<FeedFilter>('turkey');
  const [selectedConfession, setSelectedConfession] = useState(null);
  const [modalVisible, setModalVisible] = useState(false);
  const [uniModalVisible, setUniModalVisible] = useState(false);
  const [universities, setUniversities] = useState([]);
  const [selectedUniversity, setSelectedUniversity] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');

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

  const loadConfessions = async (refresh = false) => {
    try {
      const newSkip = refresh ? 0 : skip;
      const universityId = activeFilter === 'university' ? selectedUniversity?.id : undefined;
      const data = await confessionService.getConfessions(
        newSkip,
        20,
        activeFilter,
        universityId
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
  }, [activeFilter, selectedUniversity]);

  const onRefresh = useCallback(async () => {
    setRefreshing(true);
    setHasMore(true);
    await loadConfessions(true);
    setRefreshing(false);
  }, [activeFilter, selectedUniversity]);

  const loadMore = useCallback(async () => {
    if (!loadingMore && hasMore) {
      setLoadingMore(true);
      await loadConfessions(false);
      setLoadingMore(false);
    }
  }, [loadingMore, hasMore, skip, activeFilter, selectedUniversity]);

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
    if (filter === 'university') {
      setUniModalVisible(true);
    } else {
      if (filter !== activeFilter) {
        setActiveFilter(filter);
        setSelectedUniversity(null);
        setSkip(0);
        setHasMore(true);
        setLoading(true);
      }
    }
  };

  const handleUniversitySelect = (uni) => {
    setSelectedUniversity(uni);
    setActiveFilter('university');
    setUniModalVisible(false);
    setSearchQuery('');
    setSkip(0);
    setHasMore(true);
    setLoading(true);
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
        <View style={styles.filterContainer}>
          <TouchableOpacity
            style={[styles.filterTab, (activeFilter === 'turkey' && !selectedUniversity) && styles.filterTabActive]}
            onPress={() => handleFilterChange('turkey')}
          >
            <Ionicons 
              name="flag" 
              size={18} 
              color={(activeFilter === 'turkey' && !selectedUniversity) ? '#FF6B9D' : '#999'} 
            />
            <Text style={[styles.filterText, (activeFilter === 'turkey' && !selectedUniversity) && styles.filterTextActive]}>
              {t('turkey')}
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.filterTab, (activeFilter === 'global' && !selectedUniversity) && styles.filterTabActive]}
            onPress={() => handleFilterChange('global')}
          >
            <Ionicons 
              name="earth" 
              size={18} 
              color={(activeFilter === 'global' && !selectedUniversity) ? '#FF6B9D' : '#999'} 
            />
            <Text style={[styles.filterText, (activeFilter === 'global' && !selectedUniversity) && styles.filterTextActive]}>
              {t('global')}
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.filterTab, selectedUniversity && styles.filterTabActive]}
            onPress={() => handleFilterChange('university')}
          >
            <Ionicons 
              name="school" 
              size={18} 
              color={selectedUniversity ? '#FF6B9D' : '#999'} 
            />
            <Text style={[styles.filterText, selectedUniversity && styles.filterTextActive]}>
              {selectedUniversity ? (language === 'tr' ? selectedUniversity.name.split(' ')[0] : selectedUniversity.name_en.split(' ')[0]) : t('universities')}
            </Text>
          </TouchableOpacity>
        </View>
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
            universities={universities}
            language={language}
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
        universities={universities}
        language={language}
      />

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
            <FlatList
              data={filteredUniversities}
              keyExtractor={item => item.id}
              renderItem={({ item }) => (
                <TouchableOpacity
                  style={styles.uniItem}
                  onPress={() => handleUniversitySelect(item)}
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
    flexDirection: 'row',
    paddingHorizontal: 16,
    paddingBottom: 16,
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
    flex: 1,
    justifyContent: 'center',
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
