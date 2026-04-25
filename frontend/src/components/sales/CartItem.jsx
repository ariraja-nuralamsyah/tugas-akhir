/**
 * Cart Item Component
 * Display item in shopping cart with quantity controls
 */

import { Plus, Minus, X } from 'lucide-react';
import PropTypes from 'prop-types';

const CartItem = ({ item, onUpdateQuantity, onRemove }) => {
  const formatPrice = (price) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      minimumFractionDigits: 0
    }).format(price);
  };

  const handleIncrease = () => {
    // Check if product tracks quantity
    if (item.product.track_quantity !== false) {
      const availableStock = item.product.quantity || 0;
      const currentCartQty = item.quantity;
      
      // Check if we can add more
      if (currentCartQty >= availableStock) {
        // Cannot add more - already at max stock
        return;
      }
    }
    
    onUpdateQuantity(item.product._id, item.quantity + 1);
  };

  const handleDecrease = () => {
    if (item.quantity > 1) {
      onUpdateQuantity(item.product._id, item.quantity - 1);
    }
  };

  // Check if at max stock
  const isAtMaxStock = () => {
    if (item.product.track_quantity === false) {
      return false; // No limit if not tracking
    }
    const availableStock = item.product.quantity || 0;
    return item.quantity >= availableStock;
  };

  const handleRemove = () => {
    onRemove(item.product._id);
  };

  return (
    <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
      {/* Product Image */}
      <div className="w-16 h-16 bg-gray-200 rounded flex-shrink-0 overflow-hidden">
        {item.product.image ? (
          <img
            src={item.product.image}
            alt={item.product.name}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-400 text-2xl">
            📦
          </div>
        )}
      </div>

      {/* Product Info */}
      <div className="flex-1 min-w-0">
        <h4 className="font-medium text-gray-900 truncate" title={item.product.name}>
          {item.product.name}
        </h4>
        <p className="text-sm text-gray-600">
          {formatPrice(item.product.price)} × {item.quantity}
        </p>
        <p className="text-sm font-bold text-blue-600">
          {formatPrice(item.subtotal)}
        </p>
        
        {/* Stock Warning */}
        {item.product.track_quantity !== false && (
          <p className="text-xs text-gray-500 mt-0.5">
            Stock: {item.product.quantity || 0}
          </p>
        )}
      </div>

      {/* Quantity Controls */}
      <div className="flex flex-col gap-2">
        {/* Quantity Buttons */}
        <div className="flex items-center gap-1">
          <button
            onClick={handleDecrease}
            className="w-7 h-7 flex items-center justify-center bg-white border border-gray-300 rounded hover:bg-gray-50 transition-colors"
            disabled={item.quantity <= 1}
          >
            <Minus className="h-3 w-3" />
          </button>
          <span className="w-8 text-center font-medium">{item.quantity}</span>
          <button
            onClick={handleIncrease}
            className="w-7 h-7 flex items-center justify-center bg-white border border-gray-300 rounded hover:bg-gray-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={isAtMaxStock()}
            title={isAtMaxStock() ? 'Stock maksimal tercapai' : 'Tambah quantity'}
          >
            <Plus className="h-3 w-3" />
          </button>
        </div>

        {/* Remove Button */}
        <button
          onClick={handleRemove}
          className="text-red-600 hover:text-red-700 text-xs flex items-center justify-center gap-1 transition-colors"
        >
          <X className="h-3 w-3" />
          <span>Hapus</span>
        </button>
      </div>
    </div>
  );
};

CartItem.propTypes = {
  item: PropTypes.shape({
    product: PropTypes.shape({
      _id: PropTypes.string.isRequired,
      name: PropTypes.string.isRequired,
      price: PropTypes.number.isRequired,
      image: PropTypes.string
    }).isRequired,
    quantity: PropTypes.number.isRequired,
    subtotal: PropTypes.number.isRequired
  }).isRequired,
  onUpdateQuantity: PropTypes.func.isRequired,
  onRemove: PropTypes.func.isRequired
};

export default CartItem;
