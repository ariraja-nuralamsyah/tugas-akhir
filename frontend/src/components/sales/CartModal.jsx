/**
 * Cart Modal
 * Full screen modal for cart on mobile
 * Only visible on mobile (< 1024px)
 */

import { X, Trash2, ShoppingCart } from 'lucide-react';
import CartItem from './CartItem';
import Button from '../common/Button';

const CartModal = ({ isOpen, onClose, cart, onUpdateQuantity, onRemove, onClearCart, onCheckout, processing }) => {
  const formatPrice = (price) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      minimumFractionDigits: 0
    }).format(price);
  };

  const calculateTotal = () => {
    return cart.reduce((sum, item) => sum + item.subtotal, 0);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 lg:hidden">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black bg-opacity-50"
        onClick={onClose}
      />

      {/* Modal Content */}
      <div className="absolute inset-0 flex flex-col bg-white">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-gray-200">
          <div className="flex items-center gap-2">
            <ShoppingCart className="w-5 h-5 text-gray-700" />
            <h2 className="text-lg font-bold text-gray-900">Keranjang</h2>
            <span className="text-sm text-gray-600">({cart.length} item)</span>
          </div>
          
          <div className="flex items-center gap-2">
            {cart.length > 0 && (
              <button
                onClick={onClearCart}
                className="text-red-600 hover:text-red-700 text-sm flex items-center gap-1 px-2 py-1"
              >
                <Trash2 className="h-4 w-4" />
                <span>Kosongkan</span>
              </button>
            )}
            
            <button
              onClick={onClose}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Cart Items */}
        <div className="flex-1 overflow-y-auto p-4">
          {cart.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center py-12">
              <ShoppingCart className="h-16 w-16 text-gray-300 mb-4" />
              <p className="text-base font-medium text-gray-900 mb-1">Keranjang kosong</p>
              <p className="text-sm text-gray-500 mb-6">Tambahkan produk untuk memulai transaksi</p>
              <Button onClick={onClose} variant="outline">
                Pilih Produk
              </Button>
            </div>
          ) : (
            <div className="space-y-3">
              {cart.map(item => (
                <CartItem
                  key={item.product._id}
                  item={item}
                  onUpdateQuantity={onUpdateQuantity}
                  onRemove={onRemove}
                />
              ))}
            </div>
          )}
        </div>

        {/* Footer */}
        {cart.length > 0 && (
          <div className="p-4 border-t border-gray-200 space-y-4 bg-white">
            {/* Total */}
            <div className="flex items-center justify-between">
              <span className="text-lg font-medium text-gray-700">Total:</span>
              <span className="text-2xl font-bold text-blue-600">
                {formatPrice(calculateTotal())}
              </span>
            </div>

            {/* Checkout Button */}
            <Button
              onClick={onCheckout}
              disabled={processing}
              className="w-full"
              size="lg"
            >
              {processing ? 'Memproses...' : 'Checkout'}
            </Button>
          </div>
        )}
      </div>
    </div>
  );
};

export default CartModal;
