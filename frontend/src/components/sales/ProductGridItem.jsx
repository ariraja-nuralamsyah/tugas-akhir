/**
 * Product Grid Item Component
 * Display product card for POS system
 */

import { Plus } from 'lucide-react';
import PropTypes from 'prop-types';

const ProductGridItem = ({ product, cartQuantity = 0, availableStock = 0, onClick }) => {
  const formatPrice = (price) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      minimumFractionDigits: 0
    }).format(price);
  };

  // Check stock status using available stock (after cart deduction)
  const trackQuantity = product.track_quantity !== false;
  const isOutOfStock = trackQuantity && availableStock === 0;
  const isLowStock = trackQuantity && availableStock > 0 && availableStock <= (product.low_stock_threshold || 5);

  return (
    <div 
      onClick={() => !isOutOfStock && onClick(product)}
      className={`bg-white rounded-lg shadow hover:shadow-md transition-shadow border border-gray-200 ${
        isOutOfStock 
          ? 'opacity-50 cursor-not-allowed' 
          : 'cursor-pointer hover:border-blue-300'
      }`}
    >
      {/* Product Image */}
      <div className="aspect-square bg-gray-100 rounded-t-lg overflow-hidden">
        {product.image ? (
          <img
            src={product.image}
            alt={product.name}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-400">
            <div className="text-center">
              <div className="text-4xl mb-2">📦</div>
              <div className="text-sm">No Image</div>
            </div>
          </div>
        )}
      </div>

      {/* Product Info */}
      <div className="p-3">
        <h3 className="font-medium text-gray-900 mb-1 truncate" title={product.name}>
          {product.name}
        </h3>
        <p className="text-lg font-bold text-blue-600 mb-2">
          {formatPrice(product.price)}
        </p>

        {/* Stock Badge */}
        {trackQuantity && (
          <div className="mt-2">
            {isOutOfStock ? (
              <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-red-100 text-red-800">
                Habis
              </span>
            ) : isLowStock ? (
              <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                Tersedia: {availableStock}
              </span>
            ) : (
              <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                Tersedia: {availableStock}
              </span>
            )}
            {cartQuantity > 0 && (
              <div className="text-xs text-gray-500 mt-1">
                {cartQuantity} di keranjang
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

ProductGridItem.propTypes = {
  product: PropTypes.shape({
    _id: PropTypes.string.isRequired,
    name: PropTypes.string.isRequired,
    price: PropTypes.number.isRequired,
    image: PropTypes.string,
    is_active: PropTypes.bool,
    track_quantity: PropTypes.bool,
    quantity: PropTypes.number,
    low_stock_threshold: PropTypes.number
  }).isRequired,
  cartQuantity: PropTypes.number,
  availableStock: PropTypes.number,
  onClick: PropTypes.func.isRequired
};

export default ProductGridItem;
