import api from './api';

const chatbotService = {
  /**
   * Send message to chatbot and get AI response
   * @param {string} message - User's message
   * @returns {Promise} Response with AI message
   */
  sendMessage: async (message) => {
    const response = await api.post('/chatbot/message', { message });
    return response.data;
  },

  /**
   * Get chat history for current user
   * @param {number} limit - Maximum number of messages (default: 50)
   * @returns {Promise} Array of chat messages
   */
  getChatHistory: async (limit = 50) => {
    const response = await api.get(`/chatbot/history?limit=${limit}`);
    return response.data;
  },

  /**
   * Clear chat history for current user
   * @returns {Promise} Success message
   */
  clearHistory: async () => {
    const response = await api.delete('/chatbot/history');
    return response.data;
  },

  /**
   * Get suggested questions based on user's financial data
   * @returns {Promise} Array of suggested questions
   */
  getSuggestions: async () => {
    const response = await api.get('/chatbot/suggestions');
    return response.data;
  },

  /**
   * Health check for chatbot service
   * @returns {Promise} Service status
   */
  healthCheck: async () => {
    const response = await api.get('/chatbot/health');
    return response.data;
  },
};

export default chatbotService;
