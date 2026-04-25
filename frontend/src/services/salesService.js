/**
 * Sales Service
 * API integration for POS sales operations
 */

import api from './api';

const salesService = {
  /**
   * Process checkout - create sales transaction
   * @param {Array} items - Array of {product_id, quantity}
   * @returns {Promise} Transaction data
   */
  checkout: async (items) => {
    const response = await api.post('/sales/checkout', { items });
    return response.data;
  },

  /**
   * Get transaction details
   * @param {string} transactionId - Transaction ID
   * @returns {Promise} Transaction details
   */
  getTransactionDetails: async (transactionId) => {
    const response = await api.get(`/transactions/${transactionId}/details`);
    return response.data;
  }
};

export default salesService;
