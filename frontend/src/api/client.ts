import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface User {
  id: number;
  telegram_id: number;
  username: string | null;
  nickname: string | null;
  age: number | null;
  can_save_dreams: boolean;
  can_process_voice: boolean;
  onboarding_completed: boolean;
  created_at: string;
}

export interface Dream {
  id: number;
  user_id: number;
  dream_text: string;
  emotions: string | null;
  memorable_scene: string | null;
  recurring: string | null;
  life_themes: string | null;
  most_memorable: string | null;
  mode: 'short' | 'detailed';
  interpretation: string | null;
  symbols: string | null;
  psychological_aspects: string | null;
  recommendations: string | null;
  related_symbols: string | null;
  patterns: string | null;
  created_at: string;
}

export interface DreamCreate {
  telegram_id: number;
  dream_text: string;
  emotions?: string;
  memorable_scene?: string;
  recurring?: string;
  life_themes?: string;
  most_memorable?: string;
  mode: 'short' | 'detailed';
}

export interface UserCreate {
  telegram_id: number;
  username?: string;
  nickname?: string;
  age?: number;
  can_save_dreams?: boolean;
  can_process_voice?: boolean;
  onboarding_completed?: boolean;
}

// API Methods
export const userAPI = {
  createOrGet: async (userData: UserCreate): Promise<User> => {
    const response = await api.post('/api/v1/users', userData);
    // Map id to telegram_id for compatibility
    const user = response.data;
    return {
      ...user,
      telegram_id: user.id,
    };
  },
  
  get: async (telegramId: number): Promise<User> => {
    const response = await api.get(`/api/v1/users/${telegramId}`);
    const user = response.data;
    return {
      ...user,
      telegram_id: user.id,
    };
  },
};export const dreamAPI = {
  create: async (dreamData: DreamCreate): Promise<Dream> => {
    const response = await api.post('/api/v1/dreams', dreamData);
    return response.data;
  },

  getAll: async (telegramId: number, limit: number = 20, offset: number = 0): Promise<{ dreams: Dream[], total: number }> => {
    const response = await api.get(`/api/v1/dreams/user/${telegramId}`, {
      params: { limit, offset }
    });
    return response.data;
  },

  getById: async (dreamId: number): Promise<Dream> => {
    const response = await api.get(`/api/v1/dreams/${dreamId}`);
    return response.data;
  },

  delete: async (dreamId: number): Promise<void> => {
    await api.delete(`/api/v1/dreams/${dreamId}`);
  },
};
