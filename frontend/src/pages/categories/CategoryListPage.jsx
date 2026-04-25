import { useState, useEffect } from 'react';
import { Plus, Filter, Tag } from 'lucide-react';
import Layout from '../../components/layout/Layout';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import * as categoryService from '../../services/categoryService';
import CategoryCard from '../../components/categories/CategoryCard';
import CategoryForm from '../../components/categories/CategoryForm';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import EmptyState from '../../components/common/EmptyState';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import ProtectedComponent from '../../components/common/ProtectedComponent';

const CategoryListPage = () => {
  const { user } = useAuth();
  const { showToast } = useToast();

  const [categories, setCategories] = useState([]);
  const [filteredCategories, setFilteredCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [confirmDialog, setConfirmDialog] = useState({ isOpen: false, category: null, action: null });

  // Filters
  const [typeFilter, setTypeFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');
  const [sourceFilter, setSourceFilter] = useState('all');

  useEffect(() => {
    fetchCategories();
  }, []);

  useEffect(() => {
    applyFilters();
  }, [categories, typeFilter, statusFilter, sourceFilter]);

  const fetchCategories = async () => {
    try {
      setLoading(true);
      const response = await categoryService.getCategories(null, true); // Get all including inactive
      
      if (response.success) {
        setCategories(response.data);
      } else {
        showToast(response.message || 'Gagal memuat kategori', 'error');
      }
    } catch (error) {
      console.error('Error fetching categories:', error);
      showToast(error.data?.message || 'Gagal memuat kategori', 'error');
    } finally {
      setLoading(false);
    }
  };

  const applyFilters = () => {
    let filtered = [...categories];

    // Filter by type
    if (typeFilter !== 'all') {
      filtered = filtered.filter((cat) => cat.type === typeFilter);
    }

    // Filter by status
    if (statusFilter !== 'all') {
      filtered = filtered.filter((cat) => 
        statusFilter === 'active' ? cat.is_active : !cat.is_active
      );
    }

    // Filter by source (default/custom)
    if (sourceFilter !== 'all') {
      filtered = filtered.filter((cat) => 
        sourceFilter === 'default' ? cat.is_default : !cat.is_default
      );
    }

    setFilteredCategories(filtered);
  };

  const handleAddCategory = () => {
    setSelectedCategory(null);
    setIsFormOpen(true);
  };

  const handleEditCategory = (category) => {
    setSelectedCategory(category);
    setIsFormOpen(true);
  };

  const handleDeleteCategory = (category) => {
    setConfirmDialog({
      isOpen: true,
      category,
      action: 'delete',
    });
  };

  // const handleToggleCategory = (category) => {
  //   setConfirmDialog({
  //     isOpen: true,
  //     category,
  //     action: 'toggle',
  //   });
  // };

  const handleFormSubmit = async (formData) => {
    try {
      setIsSubmitting(true);

      if (selectedCategory) {
        // Update existing category
        const response = await categoryService.updateCategory(selectedCategory.id, {
          name: formData.name,
        });

        if (response.success) {
          showToast('Kategori berhasil diupdate', 'success');
          setIsFormOpen(false);
          fetchCategories();
        } else {
          showToast(response.message || 'Gagal update kategori', 'error');
        }
      } else {
        // Create new category
        const response = await categoryService.createCategory(formData);

        if (response.success) {
          showToast('Kategori berhasil ditambahkan', 'success');
          setIsFormOpen(false);
          fetchCategories();
        } else {
          showToast(response.message || 'Gagal menambahkan kategori', 'error');
        }
      }
    } catch (error) {
      console.error('Error submitting category:', error);
      showToast(error.data?.message || 'Terjadi kesalahan', 'error');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleConfirmAction = async () => {
    const { category, action } = confirmDialog;

    try {
      if (action === 'delete') {
        const response = await categoryService.deleteCategory(category.id);
        
        if (response.success) {
          showToast('Kategori berhasil dihapus', 'success');
          fetchCategories();
        } else {
          showToast(response.message || 'Gagal menghapus kategori', 'error');
        }
      } else if (action === 'toggle') {
        const newStatus = !category.is_active;
        const response = await categoryService.toggleCategory(category.id, newStatus);
        
        if (response.success) {
          showToast(response.message || 'Status kategori berhasil diubah', 'success');
          fetchCategories();
        } else {
          showToast(response.message || 'Gagal mengubah status kategori', 'error');
        }
      }
    } catch (error) {
      console.error('Error performing action:', error);
      showToast(error.data?.message || error.data.message || 'Terjadi kesalahan', 'error');
    } finally {
      setConfirmDialog({ isOpen: false, category: null, action: null });
    }
  };

  const canAddCategory = () => {
    return user?.role === 'super_admin' || user?.role === 'admin_merchant';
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
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6">
        <div className="space-y-4 sm:space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 sm:gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900">Kategori</h1>
          <p className="text-sm sm:text-base text-gray-600 mt-1">
            Kelola kategori transaksi untuk bisnis Anda
          </p>
        </div>

        <ProtectedComponent condition={canAddCategory()} fallback={null}>
          <Button
            variant="primary"
            onClick={handleAddCategory}
            icon={Plus}
            className="w-full sm:w-auto"
          >
            <span className="text-sm sm:text-base">Tambah Kategori</span>
          </Button>
        </ProtectedComponent>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow-sm border p-3 sm:p-4">
        <div className="flex items-center gap-2 mb-3">
          <Filter className="w-4 h-4 sm:w-5 sm:h-5 text-gray-400" />
          <h3 className="text-sm sm:text-base font-medium text-gray-900">Filter</h3>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4">
          {/* Type Filter */}
          <div>
            <label className="block text-xs sm:text-sm font-medium text-gray-700 mb-1">
              Tipe
            </label>
            <select
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}
              className="w-full px-2 sm:px-3 py-1.5 sm:py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">Semua Tipe</option>
              <option value="income">Pemasukan</option>
              <option value="expense">Pengeluaran</option>
            </select>
          </div>

          {/* Status Filter */}
          <div>
            <label className="block text-xs sm:text-sm font-medium text-gray-700 mb-1">
              Status
            </label>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="w-full px-2 sm:px-3 py-1.5 sm:py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">Semua Status</option>
              <option value="active">Aktif</option>
              <option value="inactive">Nonaktif</option>
            </select>
          </div>

          {/* Source Filter */}
          <div className="sm:col-span-2 lg:col-span-1">
            <label className="block text-xs sm:text-sm font-medium text-gray-700 mb-1">
              Sumber
            </label>
            <select
              value={sourceFilter}
              onChange={(e) => setSourceFilter(e.target.value)}
              className="w-full px-2 sm:px-3 py-1.5 sm:py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">Semua</option>
              <option value="default">Default</option>
              <option value="custom">Custom</option>
            </select>
          </div>
        </div>
      </div>

      {/* Category Count */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 text-xs sm:text-sm text-gray-600">
        <span>
          Menampilkan {filteredCategories.length} dari {categories.length} kategori
        </span>
        {(typeFilter !== 'all' || statusFilter !== 'all' || sourceFilter !== 'all') && (
          <button
            onClick={() => {
              setTypeFilter('all');
              setStatusFilter('all');
              setSourceFilter('all');
            }}
            className="text-blue-600 hover:text-blue-700 font-medium text-left sm:text-right"
          >
            Reset Filter
          </button>
        )}
      </div>

      {/* Categories Grid */}
      {filteredCategories.length === 0 ? (
        <EmptyState
          icon={Tag}
          title="Tidak ada kategori"
          description={
            categories.length === 0
              ? 'Belum ada kategori. Tambahkan kategori pertama Anda.'
              : 'Tidak ada kategori yang sesuai dengan filter.'
          }
        />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4">
          {filteredCategories.map((category) => (
            <CategoryCard
              key={category.id}
              category={category}
              onEdit={handleEditCategory}
              onDelete={handleDeleteCategory}
              // onToggle={handleToggleCategory}
            />
          ))}
        </div>
      )}

      {/* Category Form Modal */}
      {isFormOpen && (
        <CategoryForm
          category={selectedCategory}
          onSubmit={handleFormSubmit}
          onCancel={() => setIsFormOpen(false)}
          isLoading={isSubmitting}
        />
      )}

      {/* Confirm Dialog */}
      {confirmDialog.isOpen && (
            <ConfirmDialog
            isOpen={confirmDialog.isOpen}
            title={
            confirmDialog.action === 'delete'
              ? 'Hapus Kategori'
              : confirmDialog.category?.is_active
              ? 'Nonaktifkan Kategori'
              : 'Aktifkan Kategori'
          }
          message={
            confirmDialog.action === 'delete'
              ? `Apakah Anda yakin ingin menghapus kategori "${confirmDialog.category?.name}"? Kategori yang masih digunakan tidak dapat dihapus.`
              : confirmDialog.category?.is_active
              ? `Apakah Anda yakin ingin menonaktifkan kategori "${confirmDialog.category?.name}"? Kategori yang nonaktif tidak akan muncul saat membuat transaksi.`
              : `Apakah Anda yakin ingin mengaktifkan kategori "${confirmDialog.category?.name}"?`
          }
          confirmText={confirmDialog.action === 'delete' ? 'Hapus' : 'Ya'}
          cancelText="Batal"
          onConfirm={handleConfirmAction}
          onClose={() => setConfirmDialog({ isOpen: false, category: null, action: null })}
          variant={confirmDialog.action === 'delete' ? 'danger' : 'primary'}
        />
      )}
        </div>
      </div>
    </Layout>
  );
};

export default CategoryListPage;
