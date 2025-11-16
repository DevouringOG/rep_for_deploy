import React, { useState } from 'react';
import { Moon, ArrowRight } from 'lucide-react';
import { useStore } from '../store/useStore';
import { userAPI } from '../api/client';

export const Onboarding: React.FC = () => {
  const { onboardingStep, setOnboardingStep, onboardingData, setOnboardingData, setUser } = useStore();
  const [nickname, setNickname] = useState('');
  const [age, setAge] = useState('');
  const [loading, setLoading] = useState(false);

  const handleComplete = async () => {
    setLoading(true);
    try {
      // Generate random telegram_id for anonymous session
      const telegramId = Math.floor(Math.random() * 1000000000);
      
      console.log('Creating user with telegram_id:', telegramId);
      
      const user = await userAPI.createOrGet({
        telegram_id: telegramId,
        nickname: nickname || 'Аноним',
        age: age ? parseInt(age) : undefined,
        can_save_dreams: true,
        can_process_voice: false,
        onboarding_completed: true,
      });
      
      console.log('User created:', user);
      console.log('User telegram_id:', user.telegram_id);
      
      setUser(user);
      setOnboardingData({ nickname, age: age ? parseInt(age) : undefined });
    } catch (error) {
      console.error('Error creating user:', error);
      alert('Произошла ошибка. Попробуйте еще раз.');
    } finally {
      setLoading(false);
    }
  };

  const steps = [
    {
      title: '🌙 Добро пожаловать в Dreaimy AI',
      description: 'Я помогу вам понять значение ваших снов и получить ценные инсайты',
      content: (
        <div className="space-y-4">
          <p className="text-gray-400">
            Dreaimy AI использует передовой искусственный интеллект GigaChat для анализа и интерпретации ваших сновидений.
          </p>
          <div className="space-y-2 text-sm">
            <div className="flex items-start gap-2">
              <span className="text-primary">✓</span>
              <span>Глубокий психологический анализ</span>
            </div>
            <div className="flex items-start gap-2">
              <span className="text-primary">✓</span>
              <span>Персонализированные рекомендации</span>
            </div>
            <div className="flex items-start gap-2">
              <span className="text-primary">✓</span>
              <span>История всех ваших снов</span>
            </div>
            <div className="flex items-start gap-2">
              <span className="text-primary">✓</span>
              <span>Анонимность и безопасность</span>
            </div>
          </div>
        </div>
      ),
      action: () => setOnboardingStep(1),
    },
    {
      title: '👤 Расскажите о себе',
      description: 'Это поможет мне лучше понять контекст ваших снов',
      content: (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">
              Как к вам обращаться?
            </label>
            <input
              type="text"
              value={nickname}
              onChange={(e) => setNickname(e.target.value)}
              placeholder="Введите имя или оставьте пустым"
              className="w-full bg-dark-surface border border-dark-border rounded-lg px-4 py-3 focus:outline-none focus:border-primary"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-2">
              Ваш возраст (необязательно)
            </label>
            <input
              type="number"
              value={age}
              onChange={(e) => setAge(e.target.value)}
              placeholder="Например: 25"
              className="w-full bg-dark-surface border border-dark-border rounded-lg px-4 py-3 focus:outline-none focus:border-primary"
              min="1"
              max="120"
            />
          </div>
          <p className="text-xs text-gray-500">
            Эта информация поможет AI давать более персонализированные интерпретации
          </p>
        </div>
      ),
      action: handleComplete,
    },
  ];

  const currentStep = steps[onboardingStep];

  return (
    <div className="min-h-screen bg-dark-bg flex items-center justify-center p-4">
      <div className="max-w-2xl w-full">
        <div className="bg-dark-surface rounded-2xl shadow-2xl overflow-hidden">
          {/* Header */}
          <div className="bg-gradient-to-r from-primary to-blue-600 p-8 text-center">
            <Moon className="w-16 h-16 mx-auto mb-4" />
            <h1 className="text-3xl font-bold">Dreaimy AI</h1>
          </div>

          {/* Content */}
          <div className="p-8">
            <div className="mb-6">
              <h2 className="text-2xl font-bold mb-2">{currentStep.title}</h2>
              <p className="text-gray-400">{currentStep.description}</p>
            </div>

            <div className="mb-8">
              {currentStep.content}
            </div>

            {/* Progress */}
            <div className="flex gap-2 mb-6">
              {steps.map((_, index) => (
                <div
                  key={index}
                  className={`h-2 flex-1 rounded-full ${
                    index <= onboardingStep ? 'bg-primary' : 'bg-dark-border'
                  }`}
                />
              ))}
            </div>

            {/* Actions */}
            <div className="flex gap-3">
              {onboardingStep > 0 && (
                <button
                  onClick={() => setOnboardingStep(onboardingStep - 1)}
                  className="px-6 py-3 border border-dark-border rounded-lg hover:bg-dark-hover transition-colors"
                  disabled={loading}
                >
                  Назад
                </button>
              )}
              <button
                onClick={currentStep.action}
                disabled={loading}
                className="flex-1 px-6 py-3 bg-primary hover:bg-primary-hover disabled:bg-gray-700 rounded-lg transition-colors flex items-center justify-center gap-2"
              >
                {loading ? (
                  'Загрузка...'
                ) : (
                  <>
                    {onboardingStep === steps.length - 1 ? 'Начать' : 'Далее'}
                    <ArrowRight className="w-5 h-5" />
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
