import React, { useEffect, useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { ChatWindow, Message } from './components/ChatWindow';
import { Onboarding } from './components/Onboarding';
import { useStore } from './store/useStore';
import { dreamAPI, Dream } from './api/client';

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
  const { user, dreams, setDreams, addDream } = useStore();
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

  // Debug logging
  useEffect(() => {
    console.log('=== App Component Mounted ===');
    console.log('User from store:', user);
    console.log('User telegram_id:', user?.telegram_id);
    console.log('LocalStorage:', localStorage.getItem('dreaimy-storage'));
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
    console.log('User telegram_id:', user?.telegram_id);
    
    if (!user) {
      console.error('No user found!');
      addMessage('assistant', '😔 Ошибка: пользователь не найден. Пожалуйста, обновите страницу.');
      return;
    }
    
    if (!user.telegram_id) {
      console.error('User telegram_id is undefined!', user);
      addMessage('assistant', '😔 Ошибка: ID пользователя не определён. Пожалуйста, обновите страницу.');
      return;
    }

    setChatFlow(ChatFlow.ANALYZING);
    setIsLoading(true);

    try {
      addMessage('system', `Начинаю ${mode === 'short' ? 'краткий' : 'детальный'} анализ...`);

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

      // Format result
      let resultMessage = '';
      if (mode === 'short') {
        resultMessage = `## 🌙 Краткий анализ вашего сна\n\n${dream.interpretation || ''}\n\n### 🔮 Символы\n${dream.symbols || ''}\n\n### 🧠 Психологические аспекты\n${dream.psychological_aspects || ''}`;
      } else {
        resultMessage = `## 🌙 Детальный анализ вашего сна\n\n${dream.interpretation || ''}\n\n### 🔮 Символы\n${dream.symbols || ''}\n\n### 🧠 Психологические аспекты\n${dream.psychological_aspects || ''}\n\n### 💡 Рекомендации\n${dream.recommendations || ''}\n\n### 🔗 Связанные символы\n${dream.related_symbols || ''}\n\n### 📊 Паттерны\n${dream.patterns || ''}`;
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

  if (!user) {
    return <Onboarding />;
  }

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
