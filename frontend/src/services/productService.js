import api from './api';

/**
 * Product Service
 * Handles all product-related API calls
 */

const productService = {
  /**
   * Get all products
   * @param {Object} filters - Optional filters (is_active, search)
   * @returns {Promise} - List of products
   */
  getProducts: async (filters = {}) => {
    const params = new URLSearchParams();
    
    if (filters.is_active !== undefined) {
      params.append('is_active', filters.is_active);
    }
    
    if (filters.search) {
      params.append('search', filters.search);
    }
    
    const queryString = params.toString();
    const url = queryString ? `/products?${queryString}` : '/products';
    
    const response = await api.get(url);
    return response.data;
  },

  /**
   * Get a single product by ID
   * @param {string} productId - Product ID
   * @returns {Promise} - Product data
   */
  getProduct: async (productId) => {
    const response = await api.get(`/products/${productId}`);
    return response.data;
  },

  /**
   * Create a new product
   * @param {Object} productData - Product data (name, price, image)
   * @returns {Promise} - Created product
   */
  createProduct: async (productData) => {
    const response = await api.post('/products', productData);
    return response.data;
  },

  /**
   * Update a product
   * @param {string} productId - Product ID
   * @param {Object} productData - Updated product data
   * @returns {Promise} - Updated product
   */
  updateProduct: async (productId, productData) => {
    const response = await api.put(`/products/${productId}`, productData);
    return response.data;
  },

  /**
   * Delete a product
   * @param {string} productId - Product ID
   * @returns {Promise} - Success message
   */
  deleteProduct: async (productId) => {
    const response = await api.delete(`/products/${productId}`);
    return response.data;
  },

  /**
   * Toggle product active status
   * @param {string} productId - Product ID
   * @returns {Promise} - Updated product
   */
  toggleActive: async (productId) => {
    const response = await api.put(`/products/${productId}/toggle`);
    return response.data;
  },

  /**
   * Compress image to base64
   * @param {File} file - Image file
   * @param {number} maxWidth - Maximum width (default: 800)
   * @param {number} maxHeight - Maximum height (default: 800)
   * @param {number} quality - Image quality 0-1 (default: 0.8)
   * @returns {Promise<string>} - Base64 encoded image
   */
  compressImage: (file, maxWidth = 800, maxHeight = 800, quality = 0.8) => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      
      reader.onload = (e) => {
        const img = new Image();
        
        img.onload = () => {
          const canvas = document.createElement('canvas');
          let width = img.width;
          let height = img.height;
          
          // Calculate new dimensions
          if (width > height) {
            if (width > maxWidth) {
              height = height * (maxWidth / width);
              width = maxWidth;
            }
          } else {
            if (height > maxHeight) {
              width = width * (maxHeight / height);
              height = maxHeight;
            }
          }
          
          canvas.width = width;
          canvas.height = height;
          
          const ctx = canvas.getContext('2d');
          ctx.drawImage(img, 0, 0, width, height);
          
          // Convert to base64
          const base64 = canvas.toDataURL('image/jpeg', quality);
          resolve(base64);
        };
        
        img.onerror = () => {
          reject(new Error('Failed to load image'));
        };
        
        img.src = e.target.result;
      };
      
      reader.onerror = () => {
        reject(new Error('Failed to read file'));
      };
      
      reader.readAsDataURL(file);
    });
  },

  /**
   * Validate image file
   * @param {File} file - Image file
   * @returns {Object} - { valid: boolean, error: string }
   */
  validateImage: (file) => {
    // Check file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
    if (!validTypes.includes(file.type)) {
      return {
        valid: false,
        error: 'Format gambar tidak valid. Gunakan JPG, PNG, atau WebP.'
      };
    }
    
    // Check file size (max 5MB)
    const maxSize = 5 * 1024 * 1024; // 5MB
    if (file.size > maxSize) {
      return {
        valid: false,
        error: 'Ukuran gambar terlalu besar. Maksimal 5MB.'
      };
    }
    
    return { valid: true, error: null };
  }
};

export default productService;
