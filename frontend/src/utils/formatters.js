/**
 * Utility functions for formatting data
 */

/**
 * Format number to Indonesian Rupiah currency
 * @param {number} amount - Amount to format
 * @returns {string} Formatted currency string
 */
export const formatCurrency = (amount) => {
  if (amount === null || amount === undefined) return 'Rp 0';
  
  return new Intl.NumberFormat('id-ID', {
    style: 'currency',
    currency: 'IDR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount);
};

/**
 * Format date to Indonesian format
 * @param {string|Date} date - Date to format
 * @param {string} format - Format type ('short', 'long', 'full')
 * @returns {string} Formatted date string
 */
export const formatDate = (date, format = 'short') => {
  if (!date) return '-';
  
  const dateObj =
    typeof date === 'string'
      ? new Date(date.endsWith('Z') ? date : `${date}Z`)
      : date;
  
  if (isNaN(dateObj.getTime())) return '-';

  const baseOptions = {
    timeZone: 'Asia/Jakarta',
  };
  
  const options = {
    short: { ...baseOptions, day: 'numeric', month: 'short', year: 'numeric' },
    long: { ...baseOptions, day: 'numeric', month: 'long', year: 'numeric' },
    full: { ...baseOptions, weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' },
    time: { ...baseOptions, hour: '2-digit', minute: '2-digit' },
  };
  
  return new Intl.DateTimeFormat('id-ID', options[format] || options.short).format(dateObj);
};

/**
 * Format date to input value (YYYY-MM-DD)
 * @param {string|Date} date - Date to format
 * @returns {string} Formatted date string for input
 */
export const formatDateForInput = (date) => {
  if (!date) return '';
  
  const dateObj = typeof date === 'string' ? new Date(date) : date;
  
  if (isNaN(dateObj.getTime())) return '';
  
  const year = dateObj.getFullYear();
  const month = String(dateObj.getMonth() + 1).padStart(2, '0');
  const day = String(dateObj.getDate()).padStart(2, '0');
  
  return `${year}-${month}-${day}`;
};

/**
 * Format date to ISO string for API
 * @param {string|Date} date - Date to format
 * @returns {string} ISO formatted date string
 */
export const formatDateForAPI = (date) => {
  if (!date) return '';
  
  const dateObj = typeof date === 'string' ? new Date(date) : date;
  
  if (isNaN(dateObj.getTime())) return '';
  
  return dateObj.toISOString();
};

/**
 * Parse currency string to number
 * @param {string} currencyString - Currency string to parse
 * @returns {number} Parsed number
 */
export const parseCurrency = (currencyString) => {
  if (!currencyString) return 0;
  
  // Remove all non-digit characters except decimal point
  const cleaned = currencyString.replace(/[^\d]/g, '');
  
  return parseInt(cleaned, 10) || 0;
};

/**
 * Format number with thousand separators
 * @param {number} number - Number to format
 * @returns {string} Formatted number string
 */
export const formatNumber = (number) => {
  if (number === null || number === undefined) return '0';
  
  return new Intl.NumberFormat('id-ID').format(number);
};

/**
 * Get transaction type label
 * @param {string} type - Transaction type ('income' or 'expense')
 * @returns {string} Label in Indonesian
 */
export const getTransactionTypeLabel = (type) => {
  const labels = {
    income: 'Pemasukan',
    expense: 'Pengeluaran',
  };
  
  return labels[type] || type;
};

/**
 * Get transaction type color
 * @param {string} type - Transaction type ('income' or 'expense')
 * @returns {string} Tailwind color class
 */
export const getTransactionTypeColor = (type) => {
  const colors = {
    income: 'text-green-600',
    expense: 'text-red-600',
  };
  
  return colors[type] || 'text-gray-600';
};

/**
 * Get transaction type background color
 * @param {string} type - Transaction type ('income' or 'expense')
 * @returns {string} Tailwind background color class
 */
export const getTransactionTypeBgColor = (type) => {
  const colors = {
    income: 'bg-green-50',
    expense: 'bg-red-50',
  };
  
  return colors[type] || 'bg-gray-50';
};

/**
 * Truncate text to specified length
 * @param {string} text - Text to truncate
 * @param {number} maxLength - Maximum length
 * @returns {string} Truncated text
 */
export const truncateText = (text, maxLength = 50) => {
  if (!text) return '';
  if (text.length <= maxLength) return text;
  
  return text.substring(0, maxLength) + '...';
};
