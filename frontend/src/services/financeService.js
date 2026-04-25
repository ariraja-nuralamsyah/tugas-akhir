import api from './api';

const financeService = {
  // Get all transactions with optional filters
  getTransactions: async (filters = {}) => {
    try {
      const params = new URLSearchParams();
      
      if (filters.type) params.append('type', filters.type);
      if (filters.category) params.append('category', filters.category);
      if (filters.start_date) params.append('start_date', filters.start_date);
      if (filters.end_date) params.append('end_date', filters.end_date);
      
      const queryString = params.toString();
      const url = `/finance/transactions${queryString ? `?${queryString}` : ''}`;
      
      const response = await api.get(url);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get single transaction by ID
  getTransaction: async (id) => {
    try {
      const response = await api.get(`/finance/transactions/${id}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Create new transaction
  createTransaction: async (data) => {
    try {
      const response = await api.post('/finance/transactions', data);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Update transaction
  updateTransaction: async (id, data) => {
    try {
      const response = await api.put(`/finance/transactions/${id}`, data);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Delete transaction
  deleteTransaction: async (id) => {
    try {
      const response = await api.delete(`/finance/transactions/${id}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get financial summary
  getSummary: async (filters = {}) => {
    try {
      const params = new URLSearchParams();
      
      if (filters.start_date) params.append('start_date', filters.start_date);
      if (filters.end_date) params.append('end_date', filters.end_date);
      
      const queryString = params.toString();
      const url = `/finance/summary${queryString ? `?${queryString}` : ''}`;
      
      const response = await api.get(url);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get summary by period
  getSummaryByPeriod: async (periodType, date = null) => {
    try {
      const params = new URLSearchParams();
      if (date) params.append('date', date);
      
      const queryString = params.toString();
      const url = `/finance/summary/${periodType}${queryString ? `?${queryString}` : ''}`;
      
      const response = await api.get(url);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get financial trends
  getTrends: async (periodType = 'monthly', count = 6) => {
    try {
      const params = new URLSearchParams();
      params.append('period_type', periodType);
      params.append('count', count);
      
      const response = await api.get(`/finance/trends?${params.toString()}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get statistics
  getStatistics: async () => {
    try {
      const response = await api.get('/finance/statistics');
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get available categories
  getCategories: async () => {
    try {
      const response = await api.get('/finance/categories');
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Download Excel template for import
  downloadTemplate: async () => {
    try {
      const response = await api.get('/finance/template/download', {
        responseType: 'blob'
      });
      return response;
    } catch (error) {
      throw error;
    }
  },

  // Import transactions from Excel file
  importTransactions: async (file) => {
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const response = await api.post('/finance/import', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  },
};

export default financeService;
