import React from 'react';
import { Menu, X, Plus, Moon } from 'lucide-react';
import { useStore } from '../store/useStore';
import { Dream } from '../api/client';

interface SidebarProps {
  dreams: Dream[];
  onNewChat: () => void;
  onSelectDream: (dream: Dream) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ dreams, onNewChat, onSelectDream }) => {
  const { sidebarOpen, setSidebarOpen } = useStore();

  return (
    <>
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}
      
      {/* Sidebar */}
      <div className={`
        fixed lg:static inset-y-0 left-0 z-50
        w-64 bg-dark-surface border-r border-dark-border
        transform transition-transform duration-200 ease-in-out
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
        flex flex-col
      `}>
        {/* Header */}
        <div className="p-4 border-b border-dark-border flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Moon className="w-6 h-6 text-primary" />
            <h1 className="text-xl font-bold">Dreaimy AI</h1>
          </div>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden p-1 hover:bg-dark-hover rounded"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* New chat button */}
        <div className="p-3">
          <button
            onClick={onNewChat}
            className="w-full flex items-center gap-2 px-4 py-3 bg-primary hover:bg-primary-hover rounded-lg transition-colors"
          >
            <Plus className="w-5 h-5" />
            <span className="font-medium">Новый сон</span>
          </button>
        </div>

        {/* Dreams history */}
        <div className="flex-1 overflow-y-auto p-3">
          <div className="text-xs text-gray-500 uppercase font-semibold mb-2 px-2">
            История ({dreams.length})
          </div>
          <div className="space-y-1">
            {dreams.map((dream) => (
              <button
                key={dream.id}
                onClick={() => onSelectDream(dream)}
                className="w-full text-left px-3 py-2 rounded-lg hover:bg-dark-hover transition-colors group"
              >
                <div className="text-sm font-medium truncate group-hover:text-primary">
                  {dream.dream_text.slice(0, 50)}...
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {new Date(dream.created_at).toLocaleDateString('ru-RU', {
                    day: 'numeric',
                    month: 'short',
                    year: 'numeric'
                  })}
                </div>
              </button>
            ))}
            
            {dreams.length === 0 && (
              <div className="text-center py-8 text-gray-500 text-sm">
                <Moon className="w-12 h-12 mx-auto mb-2 opacity-30" />
                История пуста
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-dark-border">
          <div className="text-xs text-gray-500 text-center">
            Powered by GigaChat
          </div>
        </div>
      </div>

      {/* Mobile menu button */}
      {!sidebarOpen && (
        <button
          onClick={() => setSidebarOpen(true)}
          className="fixed top-4 left-4 z-30 lg:hidden p-2 bg-dark-surface rounded-lg border border-dark-border hover:bg-dark-hover"
        >
          <Menu className="w-6 h-6" />
        </button>
      )}
    </>
  );
};
