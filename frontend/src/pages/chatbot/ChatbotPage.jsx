import { useState, useEffect, useRef } from 'react';
import { Trash2, Bot, ChevronDown, ChevronUp } from 'lucide-react';
import Layout from '../../components/layout/Layout';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import ChatMessage from '../../components/chatbot/ChatMessage';
import ChatInput from '../../components/chatbot/ChatInput';
import SuggestedQuestions from '../../components/chatbot/SuggestedQuestions';
import TypingIndicator from '../../components/chatbot/TypingIndicator';
import chatbotService from '../../services/chatbotService';
import { useToast } from '../../context/ToastContext';

const ChatbotPage = () => {
  const toast = useToast();
  const messagesEndRef = useRef(null);
  const chatContainerRef = useRef(null);

  const [messages, setMessages] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [loadingSuggestions, setLoadingSuggestions] = useState(false);
  const [showClearDialog, setShowClearDialog] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(true);

  // Load chat history and suggestions on mount
  useEffect(() => {
    loadChatHistory();
    loadSuggestions();
  }, []);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages, sending]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadChatHistory = async () => {
    setLoading(true);
    try {
      const response = await chatbotService.getChatHistory(50);
      setMessages(response.messages || []);
    } catch (error) {
      console.error('Error loading chat history:', error);
      // Don't show error toast for empty history
      if (error.status !== 404) {
        toast.error('Gagal memuat riwayat chat');
      }
    } finally {
      setLoading(false);
    }
  };

  const loadSuggestions = async () => {
    setLoadingSuggestions(true);
    try {
      const response = await chatbotService.getSuggestions();
      setSuggestions(response.suggestions || []);
    } catch (error) {
      console.error('Error loading suggestions:', error);
      // Silently fail for suggestions
    } finally {
      setLoadingSuggestions(false);
    }
  };

  const handleSendMessage = async (message) => {
    if (!message.trim() || sending) return;

    // Add user message to UI immediately
    const userMessage = {
      id: Date.now().toString(),
      role: 'user',
      message: message,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setSending(true);

    try {
      // Send to API
      const response = await chatbotService.sendMessage(message);

      // Add AI response to UI
      const aiMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        message: response.response.message,
        timestamp: new Date().toISOString(),
      };

      setMessages(prev => [...prev, aiMessage]);

      // Reload suggestions after conversation
      loadSuggestions();
    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Gagal mengirim pesan. Silakan coba lagi.');

      // Remove user message if failed
      setMessages(prev => prev.filter(msg => msg.id !== userMessage.id));
    } finally {
      setSending(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    handleSendMessage(suggestion);
  };

  const handleClearHistory = async () => {
    try {
      await chatbotService.clearHistory();
      setMessages([]);
      setShowClearDialog(false);
      toast.success('Riwayat chat berhasil dihapus');
      
      // Reload suggestions
      loadSuggestions();
    } catch (error) {
      console.error('Error clearing history:', error);
      toast.error('Gagal menghapus riwayat chat');
    }
  };

  // Empty state
  const EmptyChat = () => (
    <div className="flex flex-col items-center justify-center h-full py-8 sm:py-12 px-4">
      <div className="w-16 h-16 sm:w-20 sm:h-20 bg-purple-100 rounded-full flex items-center justify-center mb-3 sm:mb-4">
        <Bot className="w-8 h-8 sm:w-10 sm:h-10 text-purple-600" />
      </div>
      <h3 className="text-lg sm:text-xl font-semibold text-gray-900 mb-2 text-center">
        AI Financial Assistant
      </h3>
      <p className="text-sm sm:text-base text-gray-600 text-center max-w-md mb-4 sm:mb-6 px-4">
        Halo! Saya adalah asisten keuangan AI Anda. Tanyakan apa saja tentang keuangan UMKM Anda, dan saya akan membantu dengan analisis dan saran yang personal.
      </p>
      {suggestions.length > 0 && (
        <div className="w-full max-w-2xl px-4">
          <SuggestedQuestions
            suggestions={suggestions.slice(0, 4)}
            onSelect={handleSuggestionClick}
            loading={loadingSuggestions}
          />
        </div>
      )}
    </div>
  );

  return (
    <Layout>
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6 h-[calc(100vh-120px)] sm:h-[calc(100vh-140px)] flex flex-col">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-3 sm:mb-4 gap-2 sm:gap-0">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 mb-1">
              AI Assistant
            </h1>
            <p className="text-xs sm:text-sm text-gray-600">
              Konsultasi keuangan dengan AI
            </p>
          </div>

          {messages.length > 0 && (
            <Button
              onClick={() => setShowClearDialog(true)}
              variant="outline"
              size="sm"
              className="flex items-center justify-center gap-2 text-red-600 border-red-300 hover:bg-red-50 w-full sm:w-auto text-xs sm:text-sm"
            >
              <Trash2 className="w-4 h-4" />
              <span className="sm:inline">Hapus Riwayat</span>
            </Button>
          )}
        </div>

        {/* Chat Container */}
        <Card className="flex-1 flex flex-col overflow-hidden">
          {/* Messages Area */}
          <div
            ref={chatContainerRef}
            className="flex-1 overflow-y-auto p-3 sm:p-4 space-y-3 sm:space-y-4"
            style={{ minHeight: 0 }}
          >
            {loading ? (
              <div className="flex items-center justify-center h-full">
                <div className="text-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto mb-4"></div>
                  <p className="text-gray-600">Memuat riwayat chat...</p>
                </div>
              </div>
            ) : messages.length === 0 ? (
              <EmptyChat />
            ) : (
              <>
                {messages.map((msg) => (
                  <ChatMessage
                    key={msg.id}
                    message={msg.message}
                    role={msg.role}
                    timestamp={msg.timestamp}
                  />
                ))}

                {sending && <TypingIndicator />}

                <div ref={messagesEndRef} />
              </>
            )}
          </div>

          {/* Suggestions (show when not empty and not sending) */}
          {messages.length > 0 && !sending && suggestions.length > 0 && (
            <div className="border-t border-gray-200 bg-gray-50">
              {/* Toggle Button */}
              <button
                onClick={() => setShowSuggestions(!showSuggestions)}
                className="w-full px-3 sm:px-4 py-2 flex items-center justify-between hover:bg-gray-100 transition-colors"
              >
                <span className="text-xs sm:text-sm font-medium text-gray-700">
                  Pertanyaan yang Disarankan
                </span>
                {showSuggestions ? (
                  <ChevronUp className="w-4 h-4 text-gray-500" />
                ) : (
                  <ChevronDown className="w-4 h-4 text-gray-500" />
                )}
              </button>

              {/* Suggestions Content */}
              {showSuggestions && (
                <div className="px-3 sm:px-4 pb-2 sm:pb-3">
                  <SuggestedQuestions
                    suggestions={suggestions.slice(0, 3)}
                    onSelect={handleSuggestionClick}
                    loading={loadingSuggestions}
                  />
                </div>
              )}
            </div>
          )}

          {/* Input Area */}
          <div className="p-3 sm:p-4 border-t border-gray-200 bg-white">
            <ChatInput
              onSend={handleSendMessage}
              disabled={sending || loading}
              placeholder={
                sending
                  ? 'Mengirim pesan...'
                  : 'Tanyakan tentang keuangan Anda...'
              }
            />
          </div>
        </Card>
      </div>

      {/* Clear History Confirmation */}
      <ConfirmDialog
        isOpen={showClearDialog}
        onClose={() => setShowClearDialog(false)}
        onConfirm={handleClearHistory}
        title="Hapus Riwayat Chat"
        message="Apakah Anda yakin ingin menghapus semua riwayat percakapan? Tindakan ini tidak dapat dibatalkan."
        confirmText="Ya, Hapus"
        cancelText="Batal"
        type="danger"
      />
    </Layout>
  );
};

export default ChatbotPage;
