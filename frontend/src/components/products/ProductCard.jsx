import { Edit2, Trash2, Power } from 'lucide-react';
import { formatCurrency } from '../../utils/formatters';

/**
 * ProductCard Component
 * Display product information in a card format (mobile-first, compact like POS)
 */
const ProductCard = ({ product, onEdit, onDelete, onToggle, canEdit, canDelete }) => {
  const handleEdit = (e) => {
    e.stopPropagation();
    onEdit(product);
  };

  const handleDelete = (e) => {
    e.stopPropagation();
    onDelete(product);
  };

  const handleToggle = (e) => {
    e.stopPropagation();
    onToggle(product);
  };

  return (
    <div className={`bg-white rounded-lg shadow hover:shadow-md transition-shadow border ${product.is_active ? 'border-gray-200' : 'border-gray-300 opacity-60'}`}>
      {/* Product Image */}
      <div className="relative aspect-square bg-gray-100 rounded-t-lg overflow-hidden">
        {product.image ? (
          <img
            src={product.image}
            alt={product.name}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-400">
            <div className="text-center">
              <div className="text-3xl sm:text-4xl mb-1 sm:mb-2">📦</div>
              <div className="text-xs sm:text-sm">No Image</div>
            </div>
          </div>
        )}
        
        {/* Status Badge */}
        <div className="absolute top-1 sm:top-2 right-1 sm:right-2">
          <span className={`px-1.5 sm:px-2 py-0.5 sm:py-1 text-xs font-medium rounded-full ${
            product.is_active 
              ? 'bg-green-100 text-green-800' 
              : 'bg-gray-100 text-gray-800'
          }`}>
            {product.is_active ? 'Aktif' : 'Nonaktif'}
          </span>
        </div>
      </div>

      {/* Product Info */}
      <div className="p-2 sm:p-3">
        {/* Product Name */}
        <h3 className="font-medium text-gray-900 text-sm sm:text-base mb-1 line-clamp-2 min-h-[2.5rem] sm:min-h-[3rem]">
          {product.name}
        </h3>

        {/* Product Price */}
        <p className="text-base sm:text-lg font-bold text-blue-600 mb-1">
          {formatCurrency(product.price)}
        </p>

        {/* Stock Badge */}
        {product.track_quantity !== false ? (
          <div className="mb-2 sm:mb-3">
            {(() => {
              const quantity = product.quantity || 0;
              const threshold = product.low_stock_threshold || 5;
              const isOutOfStock = quantity === 0;
              const isLowStock = quantity > 0 && quantity <= threshold;

              if (isOutOfStock) {
                return (
                  <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                    Stok: Habis
                  </span>
                );
              } else if (isLowStock) {
                return (
                  <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                    Stok: {quantity}
                  </span>
                );
              } else {
                return (
                  <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                    Stok: {quantity}
                  </span>
                );
              }
            })()}
          </div>
        ) : <div className="mb-2 sm:mb-3">
              <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
          </span>
        </div>}

        {/* Action Buttons - Responsive */}
        <div className="space-y-1.5 sm:space-y-2">
          {/* Row 1: Toggle & Edit */}
          <div className="flex gap-1.5 sm:gap-2">
            {/* Toggle Active Button */}
            {canEdit && (
              <button
                onClick={handleToggle}
                className={`flex-1 flex items-center justify-center gap-1 px-2 py-1.5 sm:py-2 rounded-lg text-xs sm:text-sm font-medium transition-colors ${
                  product.is_active
                    ? 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    : 'bg-green-100 text-green-700 hover:bg-green-200'
                }`}
                title={product.is_active ? 'Nonaktifkan' : 'Aktifkan'}
              >
                <Power className="w-3 h-3 sm:w-4 sm:h-4" />
                <span className="hidden lg:inline">
                  {product.is_active ? 'Off' : 'On'}
                </span>
              </button>
            )}

            {/* Edit Button */}
            {canEdit && (
              <button
                onClick={handleEdit}
                className="flex-1 flex items-center justify-center gap-1 px-2 py-1.5 sm:py-2 bg-blue-100 text-blue-700 rounded-lg hover:bg-blue-200 transition-colors text-xs sm:text-sm font-medium"
                title="Edit"
              >
                <Edit2 className="w-3 h-3 sm:w-4 sm:h-4" />
                <span className="hidden lg:inline">Edit</span>
              </button>
            )}
          </div>

          {/* Row 2: Delete Button (Full Width) */}
          {canDelete && (
            <button
              onClick={handleDelete}
              className="w-full flex items-center justify-center gap-1 px-2 py-1.5 sm:py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors text-xs sm:text-sm font-medium"
              title="Hapus"
            >
              <Trash2 className="w-3 h-3 sm:w-4 sm:h-4" />
              <span className="hidden lg:inline">Hapus</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default ProductCard;
