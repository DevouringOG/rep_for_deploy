import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { User, Dream } from '../api/client';

interface AppState {
  // User
  user: User | null;
  setUser: (user: User | null) => void;
  
  // Current chat
  currentChatId: string | null;
  setCurrentChatId: (id: string | null) => void;
  
  // Dreams history
  dreams: Dream[];
  setDreams: (dreams: Dream[]) => void;
  addDream: (dream: Dream) => void;
  
  // UI state
  sidebarOpen: boolean;
  setSidebarOpen: (open: boolean) => void;
  
  // Onboarding
  onboardingStep: number;
  setOnboardingStep: (step: number) => void;
  onboardingData: {
    nickname?: string;
    age?: number;
  };
  setOnboardingData: (data: any) => void;
}

export const useStore = create<AppState>()(
  persist(
    (set) => ({
      // User
      user: null,
      setUser: (user) => set({ user }),
      
      // Current chat
      currentChatId: null,
      setCurrentChatId: (id) => set({ currentChatId: id }),
      
      // Dreams
      dreams: [],
      setDreams: (dreams) => set({ dreams }),
      addDream: (dream) => set((state) => ({ dreams: [dream, ...state.dreams] })),
      
      // UI
      sidebarOpen: true,
      setSidebarOpen: (open) => set({ sidebarOpen: open }),
      
      // Onboarding
      onboardingStep: 0,
      setOnboardingStep: (step) => set({ onboardingStep: step }),
      onboardingData: {},
      setOnboardingData: (data) => set((state) => ({ 
        onboardingData: { ...state.onboardingData, ...data } 
      })),
    }),
    {
      name: 'dreaimy-storage', // localStorage key
      partialize: (state) => ({ 
        user: state.user,
        onboardingData: state.onboardingData 
      }), // Only persist user and onboarding data
    }
  )
);
