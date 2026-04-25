/**
 * Product Quantity Modal
 * Modal for selecting product quantity
 * Mobile: Shows numpad
 * Desktop: Shows input field with keyboard support
 */

import { useState, useEffect } from 'react';
import { X, Plus, Minus } from 'lucide-react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import Numpad from './Numpad';

const ProductQuantityModal = ({ isOpen, onClose, product, onAdd, cartQuantity = 0 }) => {
  const [quantity, setQuantity] = useState('0');
  const [isMobile, setIsMobile] = useState(false);

  // Detect mobile
  useEffect(() => {
    const checkMobile = () => {
      setIsMobile(window.innerWidth < 1024);
    };
    
    checkMobile();
    window.addEventListener('resize', checkMobile);
    
    return () => window.removeEventListener('resize', checkMobile);
  }, []);

  // Reset quantity when modal opens
  useEffect(() => {
    if (isOpen) {
      setQuantity('0');
    }
  }, [isOpen]);

  // Keyboard support for desktop
  useEffect(() => {
    if (!isOpen || isMobile) return;

    const handleKeyDown = (e) => {
      // Numbers 0-9
      if (e.key >= '0' && e.key <= '9') {
        e.preventDefault();
        handleNumberClick(e.key);
      }
      // Enter - Add to cart
      else if (e.key === 'Enter') {
        e.preventDefault();
        handleAdd();
      }
      // Escape - Close modal
      else if (e.key === 'Escape') {
        e.preventDefault();
        onClose();
      }
      // Backspace - Delete last digit
      else if (e.key === 'Backspace') {
        e.preventDefault();
        handleBackspace();
      }
      // Plus - Increase
      else if (e.key === '+' || e.key === '=') {
        e.preventDefault();
        handleIncrease();
      }
      // Minus - Decrease
      else if (e.key === '-' || e.key === '_') {
        e.preventDefault();
        handleDecrease();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, isMobile, quantity]);

  const handleNumberClick = (num) => {
    setQuantity(prev => {
      // If current is 0 or empty, replace with new number
      if (prev === '0' || prev === '') {
        return num;
      }
      // Limit to 4 digits
      if (prev.length >= 4) {
        return prev;
      }
      return prev + num;
    });
  };

  const handleClear = () => {
    setQuantity('0');
  };

  const handleBackspace = () => {
    setQuantity(prev => {
      if (prev.length <= 1) {
        return '0';
      }
      return prev.slice(0, -1);
    });
  };

  const handleIncrease = () => {
    setQuantity(prev => {
      const num = parseInt(prev) || 0;
      const maxQty = getMaxQuantity();
      return Math.min(num + 1, maxQty).toString();
    });
  };

  const handleDecrease = () => {
    setQuantity(prev => {
      const num = parseInt(prev) || 0;
      return Math.max(num - 1, 0).toString();
    });
  };

  const getMaxQuantity = () => {
    if (!product) return 9999;
    const trackQuantity = product.track_quantity !== false;
    if (!trackQuantity) return 9999;
    // Calculate available stock: total stock - quantity already in cart
    const totalStock = product.quantity || 0;
    const availableStock = Math.max(0, totalStock - cartQuantity);
    return availableStock;
  };

  const getStockStatus = () => {
    if (!product) return null;
    const trackQuantity = product.track_quantity !== false;
    if (!trackQuantity) return null;
    
    // Calculate available stock after cart deduction
    const totalStock = product.quantity || 0;
    const availableStock = Math.max(0, totalStock - cartQuantity);
    const currentQty = parseInt(quantity) || 0;
    
    if (availableStock === 0) {
      return { type: 'error', message: 'Stok habis (semua di keranjang)' };
    }
    if (currentQty > availableStock) {
      return { type: 'error', message: `Stok tidak cukup. Tersedia: ${availableStock}` };
    }
    if (availableStock <= (product.low_stock_threshold || 5)) {
      return { type: 'warning', message: `Stok terbatas: ${availableStock} tersedia` };
    }
    
    // Show cart info if items already in cart
    if (cartQuantity > 0) {
      return { type: 'success', message: `Tersedia: ${availableStock} (${cartQuantity} di keranjang)` };
    }
    
    return { type: 'success', message: `Stok tersedia: ${availableStock}` };
  };

  const handleInputChange = (e) => {
    const value = e.target.value.replace(/\D/g, ''); // Only numbers
    if (value === '') {
      setQuantity('0');
    } else if (value.length <= 4) {
      setQuantity(value);
    }
  };

  const handleAdd = () => {
    const qty = parseInt(quantity) || 0;
    const maxQty = getMaxQuantity();
    
    if (qty > 0 && qty <= maxQty) {
      onAdd(product, qty);
      onClose();
    }
  };

  const formatPrice = (price) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      minimumFractionDigits: 0
    }).format(price);
  };

  const calculateSubtotal = () => {
    const qty = parseInt(quantity) || 0;
    return product.price * qty;
  };

  if (!product) return null;

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Tambah ke Keranjang"
      maxWidth="max-w-md"
    >
      <div className="space-y-4">
        {/* Product Info */}
        <div className="flex items-center gap-4 p-4 bg-gray-50 rounded-lg">
          {product.image_url && (
            <img
              src={product.image_url}
              alt={product.name}
              className="w-16 h-16 object-cover rounded-lg"
            />
          )}
          <div className="flex-1 min-w-0">
            <h3 className="font-semibold text-gray-900 truncate">{product.name}</h3>
            <p className="text-sm text-gray-600">{formatPrice(product.price)}</p>
          </div>
        </div>

        {/* Quantity Display */}
        <div className="text-center">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Jumlah
          </label>
          <div className="text-5xl font-bold text-blue-600 mb-2">
            {quantity}
          </div>
          <p className="text-sm text-gray-600 mb-2">
            Subtotal: {formatPrice(calculateSubtotal())}
          </p>
          
          {/* Stock Status */}
          {(() => {
            const status = getStockStatus();
            if (!status) return null;
            
            const bgColor = status.type === 'error' ? 'bg-red-50 text-red-700 border-red-200' :
                           status.type === 'warning' ? 'bg-yellow-50 text-yellow-700 border-yellow-200' :
                           'bg-green-50 text-green-700 border-green-200';
            
            return (
              <div className={`text-xs px-3 py-2 rounded-lg border ${bgColor}`}>
                {status.message}
              </div>
            );
          })()}
        </div>

        {/* Mobile: Numpad */}
        {isMobile && (
          <Numpad
            onNumberClick={handleNumberClick}
            onClear={handleClear}
            onBackspace={handleBackspace}
          />
        )}

        {/* Desktop: Input + Controls */}
        {!isMobile && (
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <button
                onClick={handleDecrease}
                className="w-12 h-12 flex items-center justify-center bg-gray-200 hover:bg-gray-300 rounded-lg transition-colors"
              >
                <Minus className="w-5 h-5" />
              </button>
              
              <input
                type="text"
                value={quantity}
                onChange={handleInputChange}
                className="flex-1 text-center text-2xl font-bold border-2 border-gray-300 rounded-lg py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                autoFocus
              />
              
              <button
                onClick={handleIncrease}
                className="w-12 h-12 flex items-center justify-center bg-gray-200 hover:bg-gray-300 rounded-lg transition-colors"
              >
                <Plus className="w-5 h-5" />
              </button>
            </div>

            <div className="text-xs text-gray-500 text-center">
              Tip: Gunakan keyboard (0-9, +, -, Enter, Esc)
            </div>
          </div>
        )}

        {/* Add Button */}
        <div className="flex gap-2 pt-2">
          <Button
            onClick={onClose}
            variant="outline"
            className="flex-1"
          >
            Batal
          </Button>
          <Button
            onClick={handleAdd}
            variant="primary"
            className="flex-1"
            disabled={parseInt(quantity) === 0 || parseInt(quantity) > getMaxQuantity()}
          >
            Tambah ke Keranjang
          </Button>
        </div>
      </div>
    </Modal>
  );
};

export default ProductQuantityModal;
