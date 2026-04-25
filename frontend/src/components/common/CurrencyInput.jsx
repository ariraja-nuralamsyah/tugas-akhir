import { useState, useEffect } from 'react';

/**
 * CurrencyInput Component
 * Input field with automatic currency formatting (Rp format)
 */
const CurrencyInput = ({ 
  label, 
  value, 
  onChange, 
  placeholder = 'Rp 0',
  required = false,
  disabled = false,
  error = '',
  className = ''
}) => {
  const [displayValue, setDisplayValue] = useState('');

  // Format number to currency display
  const formatCurrency = (num) => {
    if (!num) return '';
    
    // Remove non-digits
    const number = num.toString().replace(/\D/g, '');
    if (!number) return '';
    
    // Format with thousand separators
    return new Intl.NumberFormat('id-ID').format(parseInt(number));
  };

  // Update display value when prop value changes
  useEffect(() => {
    if (value === '' || value === null || value === undefined) {
      setDisplayValue('');
    } else {
      setDisplayValue(formatCurrency(value));
    }
  }, [value]);

  const handleChange = (e) => {
    const input = e.target.value;
    
    // Remove all non-digits
    const numbers = input.replace(/\D/g, '');
    
    // Update display with formatting
    setDisplayValue(formatCurrency(numbers));
    
    // Send raw number to parent
    onChange(numbers ? parseInt(numbers) : '');
  };

  const handleFocus = (e) => {
    // Select all on focus for easy editing
    e.target.select();
  };

  return (
    <div className={className}>
      {label && (
        <label className="block text-sm font-medium text-gray-700 mb-1">
          {label}
          {required && <span className="text-red-500 ml-1">*</span>}
        </label>
      )}
      
      <div className="relative">
        <span className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 text-sm font-medium">
          Rp
        </span>
        <input
          type="text"
          value={displayValue}
          onChange={handleChange}
          onFocus={handleFocus}
          placeholder={placeholder}
          disabled={disabled}
          className={`
            w-full pl-10 pr-3 py-2 text-sm
            border rounded-lg
            focus:ring-2 focus:ring-blue-500 focus:border-transparent
            disabled:bg-gray-100 disabled:cursor-not-allowed
            ${error ? 'border-red-500' : 'border-gray-300'}
          `}
        />
      </div>
      
      {error && (
        <p className="mt-1 text-xs text-red-500">{error}</p>
      )}
    </div>
  );
};

export default CurrencyInput;
