import api from './api';

const merchantService = {
  /**
   * Get all merchants
   * @param {string} status - Optional status filter ('active' or 'inactive')
   * @returns {Promise} List of merchants
   */
  getAllMerchants: async (status = null) => {
    try {
      const params = status ? { status } : {};
      const response = await api.get('/merchants', { params });
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal memuat merchants' };
    }
  },

  /**
   * Get merchant by ID
   * @param {string} merchantId - Merchant ID
   * @returns {Promise} Merchant data
   */
  getMerchantById: async (merchantId) => {
    try {
      const response = await api.get(`/merchants/${merchantId}`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal memuat merchant' };
    }
  },

  /**
   * Create new merchant
   * @param {Object} merchantData - Merchant data
   * @returns {Promise} Created merchant
   */
  createMerchant: async (merchantData) => {
    try {
      const response = await api.post('/merchants', merchantData);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal membuat merchant' };
    }
  },

  /**
   * Update merchant
   * @param {string} merchantId - Merchant ID
   * @param {Object} merchantData - Updated merchant data
   * @returns {Promise} Updated merchant
   */
  updateMerchant: async (merchantId, merchantData) => {
    try {
      const response = await api.put(`/merchants/${merchantId}`, merchantData);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal mengupdate merchant' };
    }
  },

  /**
   * Delete merchant
   * @param {string} merchantId - Merchant ID
   * @returns {Promise} Success message
   */
  deleteMerchant: async (merchantId) => {
    try {
      const response = await api.delete(`/merchants/${merchantId}`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal menghapus merchant' };
    }
  },

  /**
   * Toggle merchant status
   * @param {string} merchantId - Merchant ID
   * @returns {Promise} Updated merchant
   */
  toggleMerchantStatus: async (merchantId) => {
    try {
      const response = await api.patch(`/merchants/${merchantId}/toggle-status`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal mengubah status merchant' };
    }
  },

  /**
   * Get merchant users
   * @param {string} merchantId - Merchant ID
   * @returns {Promise} List of users
   */
  getMerchantUsers: async (merchantId) => {
    try {
      const response = await api.get(`/merchants/${merchantId}/users`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal memuat users merchant' };
    }
  },

  /**
   * Get merchant statistics
   * @param {string} merchantId - Merchant ID
   * @returns {Promise} Merchant statistics
   */
  getMerchantStatistics: async (merchantId) => {
    try {
      const response = await api.get(`/merchants/${merchantId}/statistics`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal memuat statistik merchant' };
    }
  },

  /**
   * Verify merchant code
   * @param {string} merchantCode - Merchant code to verify (e.g., "MRC-XXXX")
   * @returns {Promise} Merchant data if valid
   */
  verifyMerchantCode: async (merchantCode) => {
    try {
      const response = await api.post('/merchants/verify-code', { merchant_code: merchantCode });
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal memverifikasi kode merchant' };
    }
  },

  /**
   * Get pending users for a merchant (waiting for activation)
   * @param {string} merchantId - Merchant ID
   * @returns {Promise} List of pending users
   */
  getPendingUsers: async (merchantId) => {
    try {
      const response = await api.get(`/merchants/${merchantId}/pending-users`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal memuat pending users' };
    }
  },

  /**
   * Activate a pending user
   * @param {string} merchantId - Merchant ID
   * @param {string} userId - User ID to activate
   * @returns {Promise} Activated user data
   */
  activateUser: async (merchantId, userId) => {
    try {
      const response = await api.post(`/merchants/${merchantId}/users/${userId}/activate`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal mengaktivasi user' };
    }
  },

  /**
   * Reject and delete a pending user
   * @param {string} merchantId - Merchant ID
   * @param {string} userId - User ID to reject
   * @returns {Promise} Success message
   */
  rejectUser: async (merchantId, userId) => {
    try {
      const response = await api.delete(`/merchants/${merchantId}/users/${userId}/reject`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal menolak user' };
    }
  },

  /**
   * Regenerate merchant code
   * @param {string} merchantId - Merchant ID
   * @returns {Promise} Updated merchant with new code
   */
  regenerateMerchantCode: async (merchantId) => {
    try {
      const response = await api.post(`/merchants/${merchantId}/regenerate-code`);
      return response.data;
    } catch (error) {
      throw error.data || { message: 'Gagal regenerate kode merchant' };
    }
  },
};

export default merchantService;
