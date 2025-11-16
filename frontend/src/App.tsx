import React, { useEffect, useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { ChatWindow, Message } from './components/ChatWindow';
import { useStore } from './store/useStore';
import { dreamAPI, Dream, DreamCreate } from './api/client';

// Helper to generate unique IDs
const generateId = () => Math.random().toString(36).substr(2, 9);

// Chat flow states
enum ChatFlow {
  INITIAL = 'initial',
  COLLECTING_DREAM = 'collecting_dream',
  COLLECTING_EMOTIONS = 'collecting_emotions',
  COLLECTING_MEMORABLE = 'collecting_memorable',
  COLLECTING_RECURRING = 'collecting_recurring',
  COLLECTING_THEMES = 'collecting_themes',
  CHOOSE_MODE = 'choose_mode',
  ANALYZING = 'analyzing',
  SHOWING_RESULTS = 'showing_results',
}

function App() {
  const { user, dreams, setDreams, addDream, setUser } = useStore();
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [chatFlow, setChatFlow] = useState<ChatFlow>(ChatFlow.INITIAL);
  const [currentDream, setCurrentDream] = useState<{
    dream_text?: string;
    emotions?: string;
    memorable_scene?: string;
    recurring?: string;
    life_themes?: string;
    mode?: 'short' | 'detailed';
  }>({});

  // Hardcoded user ID - always use this ID
  const HARDCODED_USER_ID = 999999999;

  // Debug logging
  useEffect(() => {
    console.log('=== App Component Mounted ===');
    console.log('User from store:', user);
    console.log('User telegram_id:', user?.telegram_id);
    console.log('LocalStorage:', localStorage.getItem('dreaimy-storage'));
    
    // Set hardcoded user if not already set
    if (!user) {
      setUser({
        id: HARDCODED_USER_ID,
        telegram_id: HARDCODED_USER_ID,
        username: null,
        nickname: 'Артём',
        age: null,
        can_save_dreams: true,
        can_process_voice: false,
        onboarding_completed: true,
        created_at: new Date().toISOString(),
      });
    }
  }, []);

  useEffect(() => {
    console.log('User changed:', user);
  }, [user]);

  // Load dreams on mount
  useEffect(() => {
    if (user) {
      loadDreams();
    }
  }, [user]);

  const loadDreams = async () => {
    console.log('loadDreams called, user:', user);
    if (!user) {
      console.log('No user, skipping loadDreams');
      return;
    }
    if (!user.telegram_id) {
      console.error('User telegram_id is undefined in loadDreams!', user);
      return;
    }
    try {
      console.log('Fetching dreams for telegram_id:', user.telegram_id);
      const response = await dreamAPI.getAll(user.telegram_id);
      console.log('Dreams loaded:', response);
      setDreams(response.dreams);
    } catch (error) {
      console.error('Error loading dreams:', error);
    }
  };

  const addMessage = (role: 'user' | 'assistant' | 'system', content: string) => {
    setMessages((prev) => [
      ...prev,
      {
        id: generateId(),
        role,
        content,
        timestamp: new Date(),
      },
    ]);
  };

  const handleNewChat = () => {
    setMessages([]);
    setCurrentDream({});
    addMessage('assistant', '🌙 Расскажите мне о вашем сне. Опишите его максимально подробно.');
    setChatFlow(ChatFlow.COLLECTING_DREAM);
  };

  const handleSendMessage = async (content: string) => {
    addMessage('user', content);

    switch (chatFlow) {
      case ChatFlow.INITIAL:
        // Если пользователь написал первое сообщение, начинаем сбор сна
        setCurrentDream((prev) => ({ ...prev, dream_text: content }));
        addMessage('assistant', '🎭 Какие эмоции вы испытывали во время сна?');
        setChatFlow(ChatFlow.COLLECTING_EMOTIONS);
        break;

      case ChatFlow.COLLECTING_DREAM:
        setCurrentDream((prev) => ({ ...prev, dream_text: content }));
        addMessage('assistant', '🎭 Какие эмоции вы испытывали во время сна?');
        setChatFlow(ChatFlow.COLLECTING_EMOTIONS);
        break;

      case ChatFlow.COLLECTING_EMOTIONS:
        setCurrentDream((prev) => ({ ...prev, emotions: content }));
        addMessage('assistant', '✨ Какая сцена была наиболее запоминающейся?');
        setChatFlow(ChatFlow.COLLECTING_MEMORABLE);
        break;

      case ChatFlow.COLLECTING_MEMORABLE:
        setCurrentDream((prev) => ({ ...prev, memorable_scene: content }));
        addMessage('assistant', '🔁 Повторяется ли этот сон или похожие сны? (да/нет)');
        setChatFlow(ChatFlow.COLLECTING_RECURRING);
        break;

      case ChatFlow.COLLECTING_RECURRING:
        setCurrentDream((prev) => ({ ...prev, recurring: content }));
        addMessage('assistant', '🌟 С какими темами в вашей жизни связан этот сон?');
        setChatFlow(ChatFlow.COLLECTING_THEMES);
        break;

      case ChatFlow.COLLECTING_THEMES:
        setCurrentDream((prev) => ({ ...prev, life_themes: content }));
        addMessage(
          'assistant',
          '🎯 Выберите режим анализа:\n\n**1** - Краткий анализ (quick insights)\n**2** - Детальный анализ (deep dive)\n\nОтветьте цифрой 1 или 2'
        );
        setChatFlow(ChatFlow.CHOOSE_MODE);
        break;

      case ChatFlow.CHOOSE_MODE:
        const mode = content.trim() === '1' ? 'short' : 'detailed';
        setCurrentDream((prev) => ({ ...prev, mode }));
        await analyzeDream(mode);
        break;

      default:
        break;
    }
  };

  const analyzeDream = async (mode: 'short' | 'detailed') => {
    console.log('analyzeDream called with mode:', mode);
    console.log('Current user:', user);

    setChatFlow(ChatFlow.ANALYZING);
    setIsLoading(true);

    try {
      addMessage('system', `Начинаю ${mode === 'short' ? 'краткий' : 'детальный'} анализ...`);

      // Use user's telegram_id if available
      if (!user?.telegram_id) {
        addMessage('assistant', '😔 Ошибка: пользователь не найден. Пожалуйста, пройдите онбординг заново.');
        setChatFlow(ChatFlow.INITIAL);
        setIsLoading(false);
        return;
      }

      const dreamData = {
        telegram_id: user.telegram_id,
        dream_text: currentDream.dream_text || '',
        emotions: currentDream.emotions,
        memorable_scene: currentDream.memorable_scene,
        recurring: currentDream.recurring,
        life_themes: currentDream.life_themes,
        mode,
      };

      console.log('Sending dream data:', dreamData);


      console.log('Sending dream data:', dreamData);

      const dream = await dreamAPI.create(dreamData);

      console.log('Dream analysis result:', dream);
      console.log('Full dream object:', JSON.stringify(dream, null, 2));

      // Helper to format array or object fields
      const formatField = (field: any): string => {
        if (!field) return 'Нет данных';
        
        if (typeof field === 'string') return field;
        
        if (Array.isArray(field)) {
          return field.map((item, index) => `${index + 1}. ${item}`).join('\n\n');
        }
        
        if (typeof field === 'object') {
          // If it's an object with array fields (like the GigaChat response)
          const parts: string[] = [];
          
          if (field.psychological_meaning) {
            parts.push('**Психологическое значение:**\n' + 
              (Array.isArray(field.psychological_meaning) 
                ? field.psychological_meaning.map((item: string, i: number) => `${i + 1}. ${item}`).join('\n\n')
                : field.psychological_meaning));
          }
          
          if (field.main_symbols) {
            parts.push('**Основные символы:**\n' + 
              (Array.isArray(field.main_symbols)
                ? field.main_symbols.map((item: string) => `• ${item}`).join('\n')
                : field.main_symbols));
          }
          
          if (field.life_themes_connection) {
            parts.push('**Связь с жизненными темами:**\n' + 
              (Array.isArray(field.life_themes_connection)
                ? field.life_themes_connection.map((item: string, i: number) => `${i + 1}. ${item}`).join('\n\n')
                : field.life_themes_connection));
          }
          
          if (field.previous_dreams_connection) {
            parts.push('**Связь с предыдущими снами:**\n' + 
              (Array.isArray(field.previous_dreams_connection)
                ? field.previous_dreams_connection.map((item: string) => `• ${item}`).join('\n')
                : field.previous_dreams_connection));
          }
          
          return parts.length > 0 ? parts.join('\n\n') : JSON.stringify(field, null, 2);
        }
        
        return String(field);
      };

      let resultMessage = '';
      if (mode === 'short') {
        resultMessage = `## 🌙 Краткий анализ вашего сна\n\n${formatField(dream.interpretation)}`;
      } else {
        resultMessage = `## 🌙 Детальный анализ вашего сна\n\n${formatField(dream.interpretation)}\n\n### � Дополнительная информация\n\n${formatField(dream.recommendations)}`;
      }

      addMessage('assistant', resultMessage);
      addDream(dream);
      setChatFlow(ChatFlow.SHOWING_RESULTS);
    } catch (error: any) {
      console.error('Error analyzing dream:', error);
      console.error('Error response:', error.response);
      console.error('Error data:', error.response?.data);

      let errorMessage = 'Неизвестная ошибка';

      if (error.response?.data?.detail) {
        // If detail is array of validation errors
        if (Array.isArray(error.response.data.detail)) {
          errorMessage = error.response.data.detail
            .map((err: any) => `${err.loc?.join('.')}: ${err.msg}`)
            .join('\n');
        } else if (typeof error.response.data.detail === 'string') {
          errorMessage = error.response.data.detail;
        } else {
          errorMessage = JSON.stringify(error.response.data.detail);
        }
      } else if (error.message) {
        errorMessage = error.message;
      }

      addMessage('assistant', `😔 Произошла ошибка при анализе:\n\n${errorMessage}\n\nПопробуйте еще раз или начните новый чат.`);
      setChatFlow(ChatFlow.INITIAL);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectDream = async (dream: Dream) => {
    setMessages([]);
    setCurrentDream({});
    setChatFlow(ChatFlow.SHOWING_RESULTS);

    // Show dream details
    addMessage('user', dream.dream_text);

    let resultMessage = '';
    if (dream.mode === 'short') {
      resultMessage = `## 🌙 Краткий анализ вашего сна\n\n${dream.interpretation || ''}\n\n### 🔮 Символы\n${dream.symbols || ''}\n\n### 🧠 Психологические аспекты\n${dream.psychological_aspects || ''}`;
    } else {
      resultMessage = `## 🌙 Детальный анализ вашего сна\n\n${dream.interpretation || ''}\n\n### � Символы\n${dream.symbols || ''}\n\n### 🧠 Психологические аспекты\n${dream.psychological_aspects || ''}\n\n### �💡 Рекомендации\n${dream.recommendations || ''}\n\n### 🔗 Связанные символы\n${dream.related_symbols || ''}\n\n### 📊 Паттерны\n${dream.patterns || ''}`;
    }

    addMessage('assistant', resultMessage);
  };

  // Always show main UI (no onboarding needed)
  return (
    <div className="flex h-screen bg-dark-bg text-white">
      <Sidebar
        dreams={dreams}
        onNewChat={handleNewChat}
        onSelectDream={handleSelectDream}
      />
      <div className="flex-1 flex flex-col">
        <ChatWindow
          messages={messages}
          onSendMessage={handleSendMessage}
          isLoading={isLoading}
        />
      </div>
    </div>
  );
}

export default App;
