/**
 * Sales/POS Page
 * Main page for Point of Sale system
 * Mobile: Floating cart button + modal
 * Desktop: Cart sidebar
 */

import { useState, useEffect } from 'react';
import { Search, ShoppingCart, CheckCircle } from 'lucide-react';
import productService from '../../services/productService';
import salesService from '../../services/salesService';
import ProductGridItem from '../../components/sales/ProductGridItem';
import ProductQuantityModal from '../../components/sales/ProductQuantityModal';
import FloatingCartButton from '../../components/sales/FloatingCartButton';
import CartModal from '../../components/sales/CartModal';
import CartItem from '../../components/sales/CartItem';
import Modal from '../../components/common/Modal';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import EmptyState from '../../components/common/EmptyState';
import Layout from '../../components/layout/Layout';
import { useToast } from '../../context/ToastContext';
import { formatDate } from '../../utils/formatters';

const SalesPage = () => {
  const toast = useToast();
  
  // State
  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(false);
  const [showSuccessModal, setShowSuccessModal] = useState(false);
  const [lastTransaction, setLastTransaction] = useState(null);
  
  // New modals
  const [showQuantityModal, setShowQuantityModal] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [showCartModal, setShowCartModal] = useState(false);

  // Load products
  useEffect(() => {
    loadProducts();
  }, []);

  const loadProducts = async () => {
    try {
      setLoading(true);
      const response = await productService.getProducts({ is_active: true });
      setProducts(response.data || []);
    } catch (error) {
      toast.error('Gagal memuat produk');
      console.error('Error loading products:', error);
    } finally {
      setLoading(false);
    }
  };

  // Filter products by search query
  const filteredProducts = products.filter(product =>
    product.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  // Helper: Get cart quantity for a product
  const getCartQuantity = (productId) => {
    const cartItem = cart.find(item => item.product._id === productId);
    return cartItem ? cartItem.quantity : 0;
  };

  // Helper: Get available stock (stock - cart quantity)
  const getAvailableStock = (product) => {
    if (product.track_quantity === false) return 999999;
    const cartQty = getCartQuantity(product._id);
    return Math.max(0, (product.quantity || 0) - cartQty);
  };

  // Handle product click - open quantity modal
  const handleProductClick = (product) => {
    setSelectedProduct(product);
    setShowQuantityModal(true);
  };

  // Add product to cart with quantity
  const handleAddToCart = (product, quantity) => {
    const existingItem = cart.find(item => item.product._id === product._id);
    
    if (existingItem) {
      // Update quantity
      setCart(cart.map(item =>
        item.product._id === product._id
          ? { ...item, quantity: item.quantity + quantity, subtotal: (item.quantity + quantity) * product.price }
          : item
      ));
    } else {
      // Add new item
      setCart([...cart, {
        product,
        quantity,
        subtotal: product.price * quantity
      }]);
    }
    
    toast.success(`${product.name} (${quantity}x) ditambahkan ke keranjang`);
  };

  // Update quantity
  const handleUpdateQuantity = (productId, newQuantity) => {
    setCart(cart.map(item =>
      item.product._id === productId
        ? { ...item, quantity: newQuantity, subtotal: newQuantity * item.product.price }
        : item
    ));
  };

  // Remove from cart
  const handleRemoveFromCart = (productId) => {
    setCart(cart.filter(item => item.product._id !== productId));
    toast.info('Item dihapus dari keranjang');
  };

  // Clear cart
  const handleClearCart = () => {
    setCart([]);
    toast.info('Keranjang dikosongkan');
  };

  // Calculate total
  const calculateTotal = () => {
    return cart.reduce((sum, item) => sum + item.subtotal, 0);
  };

  // Format price
  const formatPrice = (price) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      minimumFractionDigits: 0
    }).format(price);
  };

  // Process checkout
  const handleCheckout = async () => {
    if (cart.length === 0) {
      toast.error('Keranjang belanja kosong');
      return;
    }

    try {
      setProcessing(true);
      
      // Prepare items for API
      const items = cart.map(item => ({
        product_id: item.product._id,
        quantity: item.quantity
      }));

      // Call checkout API
      const response = await salesService.checkout(items);
      
      // Save transaction data
      setLastTransaction(response.data);
      
      // Clear cart
      setCart([]);
      
      // Close cart modal if open
      setShowCartModal(false);
      
      // Show success modal
      setShowSuccessModal(true);
      
      // Reload products to refresh stock
      loadProducts();
      
      toast.success('Transaksi berhasil!');
    } catch (error) {
      toast.error(error.response?.data?.message || 'Gagal memproses transaksi');
      console.error('Checkout error:', error);
    } finally {
      setProcessing(false);
    }
  };

  // Close success modal
  const handleCloseSuccessModal = () => {
    setShowSuccessModal(false);
    setLastTransaction(null);
  };

  if (loading) {
    return (
      <Layout>
        <Loading />
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="h-full flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 px-4 sm:px-6 py-3 sm:py-4">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 sm:gap-0">
            <div>
              <h1 className="text-xl sm:text-2xl font-bold text-gray-900">Kasir / POS</h1>
              <p className="text-xs sm:text-sm text-gray-600 mt-1">
                Point of Sale - Sistem Penjualan
              </p>
            </div>
            {/* Desktop: Show cart count */}
            <div className="hidden lg:flex items-center gap-2 bg-blue-50 px-3 sm:px-4 py-1.5 sm:py-2 rounded-lg">
              <ShoppingCart className="h-4 w-4 sm:h-5 sm:w-5 text-blue-600" />
              <span className="text-sm sm:text-base font-medium text-blue-600">
                {cart.length} Item
              </span>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
          {/* Products Section */}
          <div className="flex-1 overflow-y-auto p-3 sm:p-4 lg:p-6 lg:pr-[400px]">
            {/* Search Bar */}
            <div className="mb-4 sm:mb-6">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 sm:h-5 sm:w-5 text-gray-400" />
                <input
                  type="text"
                  placeholder="Cari produk..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-9 sm:pl-10 pr-3 sm:pr-4 py-2 sm:py-3 text-sm sm:text-base border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>

            {/* Products Grid */}
            {filteredProducts.length === 0 ? (
              <EmptyState
                icon={Search}
                title="Produk tidak ditemukan"
                description={searchQuery ? `Tidak ada produk yang cocok dengan "${searchQuery}"` : 'Belum ada produk aktif'}
              />
            ) : (
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-2 sm:gap-3 lg:gap-4">
                {filteredProducts.map(product => (
                  <ProductGridItem
                    key={product._id}
                    product={product}
                    cartQuantity={getCartQuantity(product._id)}
                    availableStock={getAvailableStock(product)}
                    onClick={handleProductClick}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Desktop: Cart Sidebar - Fixed Position */}
          <div className="hidden lg:flex w-96 bg-white border-l border-gray-200 flex-col fixed right-0 top-0 h-screen">
            {/* Cart Header */}
            <div className="p-3 sm:p-4 border-b border-gray-200 flex-shrink-0">
              <div className="flex items-center justify-between mb-2">
                <h2 className="text-base sm:text-lg font-bold text-gray-900">Keranjang</h2>
                {cart.length > 0 && (
                  <button
                    onClick={handleClearCart}
                    className="text-red-600 hover:text-red-700 text-xs sm:text-sm flex items-center gap-1"
                  >
                    <span>Kosongkan</span>
                  </button>
                )}
              </div>
              <p className="text-xs sm:text-sm text-gray-600">{cart.length} item dalam keranjang</p>
            </div>

            {/* Cart Items */}
            <div className="flex-1 overflow-y-auto p-3 sm:p-4 min-h-0">
              {cart.length === 0 ? (
                <div className="text-center py-6 sm:py-8">
                  <ShoppingCart className="h-12 w-12 sm:h-16 sm:w-16 text-gray-300 mx-auto mb-3 sm:mb-4" />
                  <p className="text-sm sm:text-base font-medium text-gray-900 mb-1">Keranjang kosong</p>
                  <p className="text-xs sm:text-sm text-gray-500">Klik produk untuk menambahkan</p>
                </div>
              ) : (
                <div className="space-y-2 sm:space-y-3">
                  {cart.map(item => (
                    <CartItem
                      key={item.product._id}
                      item={item}
                      onUpdateQuantity={handleUpdateQuantity}
                      onRemove={handleRemoveFromCart}
                    />
                  ))}
                </div>
              )}
            </div>

            {/* Cart Footer - Always Visible */}
            <div className="p-3 sm:p-4 border-t border-gray-200 space-y-3 sm:space-y-4 flex-shrink-0 bg-white">
              {cart.length > 0 ? (
                <>
                  {/* Total */}
                  <div className="flex items-center justify-between">
                    <span className="text-base sm:text-lg font-medium text-gray-700">Total:</span>
                    <span className="text-xl sm:text-2xl font-bold text-blue-600">
                      {formatPrice(calculateTotal())}
                    </span>
                  </div>

                  {/* Checkout Button */}
                  <Button
                    onClick={handleCheckout}
                    disabled={processing}
                    className="w-full text-sm sm:text-base"
                    size="lg"
                  >
                    {processing ? 'Memproses...' : 'Checkout'}
                  </Button>
                </>
              ) : (
                <div className="text-center py-2">
                  <p className="text-sm text-gray-500">Tambahkan produk untuk checkout</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Mobile: Floating Cart Button */}
        <FloatingCartButton
          itemCount={cart.length}
          onClick={() => setShowCartModal(true)}
        />

        {/* Mobile: Cart Modal */}
        <CartModal
          isOpen={showCartModal}
          onClose={() => setShowCartModal(false)}
          cart={cart}
          onUpdateQuantity={handleUpdateQuantity}
          onRemove={handleRemoveFromCart}
          onClearCart={handleClearCart}
          onCheckout={handleCheckout}
          processing={processing}
        />

        {/* Product Quantity Modal */}
        <ProductQuantityModal
          isOpen={showQuantityModal}
          onClose={() => {
            setShowQuantityModal(false);
            setSelectedProduct(null);
          }}
          product={selectedProduct}
          cartQuantity={selectedProduct ? getCartQuantity(selectedProduct._id) : 0}
          onAdd={handleAddToCart}
        />

        {/* Success Modal */}
        <Modal
          isOpen={showSuccessModal}
          onClose={handleCloseSuccessModal}
          title="Transaksi Berhasil!"
        >
          <div className="text-center py-6">
            <div className="flex justify-center mb-4">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center">
                <CheckCircle className="h-10 w-10 text-green-600" />
              </div>
            </div>
            
            <h3 className="text-xl font-bold text-gray-900 mb-2">
              Pembayaran Berhasil!
            </h3>
            
            {lastTransaction && (
              <div className="bg-gray-50 rounded-lg p-4 mb-6 text-left">
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Total Item:</span>
                    <span className="font-medium">{lastTransaction.detail_count} item</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Total Pembayaran:</span>
                    <span className="font-bold text-blue-600">
                      {formatPrice(lastTransaction.amount)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Tanggal:</span>
                    <span className="font-medium">
                      {formatDate(lastTransaction.date)}
                    </span>
                  </div>
                </div>
              </div>
            )}

            <Button onClick={handleCloseSuccessModal} className="w-full">
              Selesai
            </Button>
          </div>
        </Modal>
      </div>
    </Layout>
  );
};

export default SalesPage;
