import { useState, useEffect } from 'react';
import { Plus, Search } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import productService from '../../services/productService';
import ProductCard from '../../components/products/ProductCard';
import ProductForm from '../../components/products/ProductForm';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import EmptyState from '../../components/common/EmptyState';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import Layout from '../../components/layout/Layout';

/**
 * ProductListPage Component
 * Main page for product management (mobile-first)
 */
const ProductListPage = () => {
  const { user } = useAuth();
  const toast = useToast();

  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const [productToDelete, setProductToDelete] = useState(null);

  // Check permissions
  const canCreate = user?.role === 'admin_merchant' || user?.role === 'super_admin';
  const canEdit = user?.role === 'admin_merchant' || user?.role === 'super_admin';
  const canDelete = user?.role === 'admin_merchant' || user?.role === 'super_admin';

  // Load products
  const loadProducts = async () => {
    try {
      setLoading(true);
      const filters = {};
      
      if (searchTerm) {
        filters.search = searchTerm;
      }

      const response = await productService.getProducts(filters);
      setProducts(response.data || []);
    } catch (error) {
      toast.error(error.response?.data?.message || 'Gagal memuat produk');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProducts();
  }, []);

  // Handle search
  const handleSearch = (e) => {
    e.preventDefault();
    loadProducts();
  };

  // Handle create
  const handleCreate = () => {
    setSelectedProduct(null);
    setShowForm(true);
  };

  // Handle edit
  const handleEdit = (product) => {
    setSelectedProduct(product);
    setShowForm(true);
  };

  // Handle delete
  const handleDelete = (product) => {
    setProductToDelete(product);
    setShowDeleteDialog(true);
  };

  const confirmDelete = async () => {
    try {
      await productService.deleteProduct(productToDelete._id || productToDelete.id);
      toast.success('Produk berhasil dihapus');
      loadProducts();
    } catch (error) {
      toast.error(error.response?.data?.message || 'Gagal menghapus produk');
    } finally {
      setShowDeleteDialog(false);
      setProductToDelete(null);
    }
  };

  // Handle toggle active
  const handleToggle = async (product) => {
    try {
      await productService.toggleActive(product._id || product.id);
      const status = product.is_active ? 'dinonaktifkan' : 'diaktifkan';
      toast.success(`Produk berhasil ${status}`);
      loadProducts();
    } catch (error) {
      toast.error(error.response?.data?.message || 'Gagal mengubah status produk');
    }
  };

  // Handle form success
  const handleFormSuccess = () => {
    toast.success(
      selectedProduct ? 'Produk berhasil diupdate' : 'Produk berhasil ditambahkan'
    );
    loadProducts();
  };

  return (
    <Layout>
      <div className="min-h-screen bg-gray-50 pb-20 md:pb-6">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-4 sm:px-6 py-3 sm:py-4">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-xl sm:text-2xl font-bold text-gray-900">Produk</h1>
                <p className="text-xs sm:text-sm text-gray-600 mt-1">
                  Kelola produk untuk transaksi penjualan
                </p>
              </div>
              {canCreate && (
                <Button
                  onClick={handleCreate}
                  className="flex items-center gap-2 text-sm sm:text-base"
                  size="sm"
                >
                  <Plus className="w-4 h-4 sm:w-5 sm:h-5" />
                  <span className="hidden sm:inline">Tambah Produk</span>
                  <span className="sm:hidden">Tambah</span>
                </Button>
              )}
            </div>

            {/* Search Bar */}
            <form onSubmit={handleSearch} className="flex gap-2">
              <div className="flex-1 relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Cari produk..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="w-full pl-10 pr-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              <Button type="submit" size="sm" className="px-3">
                <Search className="w-4 h-4" />
              </Button>
            </form>
          </div>
        </div>
      </div>

      {/* Products Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        {loading ? (
          <Loading />
        ) : products.length === 0 ? (
          <EmptyState
            title="Belum ada produk"
            description={
              searchTerm
                ? 'Tidak ada produk yang sesuai dengan pencarian'
                : 'Mulai tambahkan produk untuk transaksi penjualan'
            }
            action={
              canCreate && !searchTerm ? (
                <Button onClick={handleCreate}>
                  <Plus className="w-5 h-5 mr-2" />
                  Tambah Produk
                </Button>
              ) : null
            }
          />
        ) : (
          <>
            {/* Product Count */}
            <div className="mb-4">
              <p className="text-sm text-gray-600">
                Menampilkan <span className="font-semibold">{products.length}</span> produk
              </p>
            </div>

            {/* Products Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-2 sm:gap-3 lg:gap-4">
              {products.map((product) => (
                <ProductCard
                  key={product._id || product.id}
                  product={product}
                  onEdit={handleEdit}
                  onDelete={handleDelete}
                  onToggle={handleToggle}
                  canEdit={canEdit}
                  canDelete={canDelete}
                />
              ))}
            </div>
          </>
        )}
      </div>

      {/* Product Form Modal */}
      <ProductForm
        isOpen={showForm}
        onClose={() => {
          setShowForm(false);
          setSelectedProduct(null);
        }}
        product={selectedProduct}
        onSuccess={handleFormSuccess}
      />

      {/* Delete Confirmation Dialog */}
      <ConfirmDialog
        isOpen={showDeleteDialog}
        onClose={() => {
          setShowDeleteDialog(false);
          setProductToDelete(null);
        }}
        onConfirm={confirmDelete}
        title="Hapus Produk"
        message={`Apakah Anda yakin ingin menghapus produk "${productToDelete?.name}"? Produk yang sudah digunakan dalam transaksi tidak dapat dihapus.`}
        type="danger"
      />
      </div>
    </Layout>
  );
};

export default ProductListPage;
