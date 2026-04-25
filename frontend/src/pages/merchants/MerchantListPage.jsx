import { useState, useEffect } from 'react';
import { Plus, Edit2, Trash2, Users, BarChart3, Power } from 'lucide-react';
import Layout from '../../components/layout/Layout';
import Button from '../../components/common/Button';
import Card from '../../components/common/Card';
import EmptyState from '../../components/common/EmptyState';
import { TransactionSkeleton } from '../../components/common/Skeleton';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import MerchantForm from '../../components/merchant/MerchantForm';
import merchantService from '../../services/merchantService';
import { useToast } from '../../context/ToastContext';
import { formatDate } from '../../utils/formatters';

const MerchantListPage = () => {
  const toast = useToast();
  const [merchants, setMerchants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingMerchant, setEditingMerchant] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  useEffect(() => {
    loadMerchants();
  }, []);

  const loadMerchants = async () => {
    setLoading(true);
    try {
      const response = await merchantService.getAllMerchants();
      setMerchants(response.data || []);
    } catch (error) {
      toast.error(error.message || 'Gagal memuat merchants');
      console.error('Error loading merchants:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAddMerchant = () => {
    setEditingMerchant(null);
    setShowForm(true);
  };

  const handleEditMerchant = (merchant) => {
    setEditingMerchant(merchant);
    setShowForm(true);
  };

  const handleDeleteClick = (id) => {
    setDeletingId(id);
  };

  const handleDeleteConfirm = async () => {
    try {
      await merchantService.deleteMerchant(deletingId);
      toast.success('Merchant berhasil dihapus');
      loadMerchants();
    } catch (error) {
      toast.error(error.message || 'Gagal menghapus merchant');
      console.error('Error deleting merchant:', error);
    } finally {
      setDeletingId(null);
    }
  };

  const handleToggleStatus = async (merchantId) => {
    try {
      await merchantService.toggleMerchantStatus(merchantId);
      toast.success('Status merchant berhasil diubah');
      loadMerchants();
    } catch (error) {
      toast.error(error.message || 'Gagal mengubah status merchant');
      console.error('Error toggling status:', error);
    }
  };

  const handleSubmitMerchant = async (data) => {
    try {
      if (editingMerchant) {
        await merchantService.updateMerchant(editingMerchant._id, data);
        toast.success('Merchant berhasil diupdate');
      } else {
        await merchantService.createMerchant(data);
        toast.success('Merchant berhasil ditambahkan');
      }
      loadMerchants();
    } catch (error) {
      toast.error(error.message || (editingMerchant ? 'Gagal mengupdate merchant' : 'Gagal menambahkan merchant'));
      throw error;
    }
  };

  const getStatusBadge = (status) => {
    if (status === 'active') {
      return (
        <span className="px-2 py-1 text-xs font-medium bg-green-100 text-green-800 rounded-full">
          Aktif
        </span>
      );
    }
    return (
      <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-800 rounded-full">
        Tidak Aktif
      </span>
    );
  };

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Manajemen Merchant
          </h1>
          <p className="text-gray-600">
            Kelola semua merchant yang terdaftar di sistem
          </p>
        </div>

        {/* Actions */}
        <div className="flex justify-between items-center mb-6">
          <div className="text-sm text-gray-600">
            Total: <span className="font-semibold">{merchants.length}</span> merchant
          </div>
          <Button
            onClick={handleAddMerchant}
            variant="primary"
            className="flex items-center gap-2"
          >
            <Plus className="w-4 h-4" />
            Tambah Merchant
          </Button>
        </div>

        {/* Merchant List */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {loading ? (
            <>
              {[...Array(6)].map((_, i) => (
                <Card key={i}>
                  <TransactionSkeleton />
                </Card>
              ))}
            </>
          ) : merchants.length === 0 ? (
            <div className="col-span-full">
              <EmptyState
                title="Belum ada merchant"
                description="Mulai tambahkan merchant pertama Anda"
                actionLabel="Tambah Merchant"
                onAction={handleAddMerchant}
              />
            </div>
          ) : (
            merchants.map((merchant) => (
              <Card key={merchant._id} className="hover:shadow-lg transition-shadow">
                <div className="space-y-4">
                  {/* Header */}
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-gray-900 mb-1">
                        {merchant.name}
                      </h3>
                      {getStatusBadge(merchant.status)}
                    </div>
                  </div>

                  {/* Info */}
                  <div className="space-y-2 text-sm">
                    <div className="flex items-center text-gray-600">
                      <span className="font-medium w-20">Email:</span>
                      <span className="truncate">{merchant.email}</span>
                    </div>
                    {merchant.phone && (
                      <div className="flex items-center text-gray-600">
                        <span className="font-medium w-20">Telepon:</span>
                        <span>{merchant.phone}</span>
                      </div>
                    )}
                    {merchant.address && (
                      <div className="flex items-start text-gray-600">
                        <span className="font-medium w-20">Alamat:</span>
                        <span className="flex-1">{merchant.address}</span>
                      </div>
                    )}
                    <div className="flex items-center text-gray-500 text-xs pt-2 border-t">
                      <span>Dibuat: {formatDate(merchant.created_at)}</span>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex gap-2 pt-2 border-t">
                    <button
                      onClick={() => handleToggleStatus(merchant._id)}
                      className="flex-1 flex items-center justify-center gap-2 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors"
                      title={merchant.status === 'active' ? 'Nonaktifkan' : 'Aktifkan'}
                    >
                      <Power className="w-4 h-4" />
                      {merchant.status === 'active' ? 'Nonaktifkan' : 'Aktifkan'}
                    </button>
                    
                    <button
                      onClick={() => handleEditMerchant(merchant)}
                      className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                      title="Edit"
                    >
                      <Edit2 className="w-4 h-4" />
                    </button>
                    
                    <button
                      onClick={() => handleDeleteClick(merchant._id)}
                      className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                      title="Hapus"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </Card>
            ))
          )}
        </div>
      </div>

      {/* Merchant Form Modal */}
      <MerchantForm
        isOpen={showForm}
        onClose={() => {
          setShowForm(false);
          setEditingMerchant(null);
        }}
        onSubmit={handleSubmitMerchant}
        merchant={editingMerchant}
      />

      {/* Delete Confirmation */}
      <ConfirmDialog
        isOpen={!!deletingId}
        onClose={() => setDeletingId(null)}
        onConfirm={handleDeleteConfirm}
        title="Hapus Merchant"
        message="Apakah Anda yakin ingin menghapus merchant ini? Merchant yang memiliki user tidak dapat dihapus."
        confirmText="Ya, Hapus"
        cancelText="Batal"
        type="danger"
      />
    </Layout>
  );
};

export default MerchantListPage;
