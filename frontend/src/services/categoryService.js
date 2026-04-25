import api from './api';

/**
 * Category Service
 * Handles all category-related API calls
 */

/**
 * Get all categories (default + merchant-specific)
 * @param {string} type - Optional: 'income' or 'expense'
 * @param {boolean} includeInactive - Optional: include inactive categories
 * @returns {Promise} Categories data
 */
export const getCategories = async (type = null, includeInactive = false) => {
  const params = {};
  if (type) params.type = type;
  if (includeInactive) params.include_inactive = 'true';
  
  const response = await api.get('/categories', { params });
  return response.data;
};

/**
 * Get single category by ID
 * @param {string} categoryId - Category ID
 * @returns {Promise} Category data
 */
export const getCategoryById = async (categoryId) => {
  const response = await api.get(`/categories/${categoryId}`);
  return response.data;
};

/**
 * Create a new category
 * @param {Object} categoryData - { name, type }
 * @returns {Promise} Created category data
 */
export const createCategory = async (categoryData) => {
  const response = await api.post('/categories', categoryData);
  return response.data;
};

/**
 * Update category name
 * @param {string} categoryId - Category ID
 * @param {Object} updateData - { name }
 * @returns {Promise} Update response
 */
export const updateCategory = async (categoryId, updateData) => {
  const response = await api.put(`/categories/${categoryId}`, updateData);
  return response.data;
};

/**
 * Toggle category active status
 * @param {string} categoryId - Category ID
 * @param {boolean} isActive - New active status
 * @returns {Promise} Toggle response
 */
export const toggleCategory = async (categoryId, isActive) => {
  const response = await api.patch(`/categories/${categoryId}/toggle`, { is_active: isActive });
  return response.data;
};

/**
 * Delete a category
 * @param {string} categoryId - Category ID
 * @returns {Promise} Delete response
 */
export const deleteCategory = async (categoryId) => {
  const response = await api.delete(`/categories/${categoryId}`);
  return response.data;
};

export default {
  getCategories,
  getCategoryById,
  createCategory,
  updateCategory,
  toggleCategory,
  deleteCategory,
};
