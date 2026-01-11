import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_BASE_URL = process.env.EXPO_PUBLIC_BACKEND_URL + '/api';

let deviceId: string | null = null;

// Get or create device ID
async function getDeviceId(): Promise<string> {
  if (deviceId) return deviceId;
  
  try {
    let id = await AsyncStorage.getItem('device_id');
    if (!id) {
      id = `device_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      await AsyncStorage.setItem('device_id', id);
    }
    deviceId = id;
    return id;
  } catch (error) {
    console.error('Error getting device ID:', error);
    return `temp_${Date.now()}`;
  }
}

export const confessionService = {
  async getUniversities() {
    const response = await axios.get(`${API_BASE_URL}/universities`);
    return response.data;
  },

  async createProfile(university_id: string, language: string = 'en') {
    const device_id = await getDeviceId();
    const response = await axios.post(`${API_BASE_URL}/profile`, {
      device_id,
      university_id,
      language,
    });
    return response.data;
  },

  async getProfile() {
    const device_id = await getDeviceId();
    const response = await axios.get(`${API_BASE_URL}/profile/${device_id}`);
    return response.data;
  },

  async getConfessions(skip = 0, limit = 20, filter = 'global', university_id?: string) {
    const params: any = { skip, limit, filter };
    if (university_id) {
      params.university_id = university_id;
    }
    const response = await axios.get(`${API_BASE_URL}/confessions`, { params });
    return response.data;
  },

  async createConfession(text: string, university_id: string) {
    const device_id = await getDeviceId();
    const response = await axios.post(`${API_BASE_URL}/confession`, {
      text,
      device_id,
      university_id,
    });
    return response.data;
  },

  async addReaction(confessionId: string, emoji: string) {
    const device_id = await getDeviceId();
    const response = await axios.post(`${API_BASE_URL}/reaction`, {
      confession_id: confessionId,
      emoji,
      device_id,
    });
    return response.data;
  },

  async reportConfession(confessionId: string, reason: string) {
    const device_id = await getDeviceId();
    const response = await axios.post(`${API_BASE_URL}/report`, {
      confession_id: confessionId,
      reason,
      device_id,
    });
    return response.data;
  },

  async getComments(confessionId: string) {
    const response = await axios.get(`${API_BASE_URL}/confession/${confessionId}/comments`);
    return response.data;
  },

  async addComment(confessionId: string, text: string) {
    const device_id = await getDeviceId();
    const response = await axios.post(`${API_BASE_URL}/confession/${confessionId}/comment`, {
      confession_id: confessionId,
      text,
      device_id,
    });
    return response.data;
  },
};
