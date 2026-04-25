import { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import merchantService from '../../services/merchantService';
import Layout from '../../components/layout/Layout';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import EmptyState from '../../components/common/EmptyState';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import { Users, UserCheck, UserX, Clock, RefreshCw } from 'lucide-react';

const PendingUsersPage = () => {
  const { user } = useAuth();
  const { showToast } = useToast();
  const [pendingUsers, setPendingUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null);
  const [confirmDialog, setConfirmDialog] = useState({
    isOpen: false,
    type: null,
    user: null
  });

  useEffect(() => {
    fetchPendingUsers();
  }, []);

  const fetchPendingUsers = async () => {
    try {
      setLoading(true);
      const response = await merchantService.getPendingUsers(user.merchant_id);
      setPendingUsers(response.data || []);
    } catch (error) {
      showToast(error.message || 'Gagal memuat pending users', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = (pendingUser) => {
    setConfirmDialog({
      isOpen: true,
      type: 'approve',
      user: pendingUser
    });
  };

  const handleReject = (pendingUser) => {
    setConfirmDialog({
      isOpen: true,
      type: 'reject',
      user: pendingUser
    });
  };

  const confirmApprove = async () => {
    const userId = confirmDialog.user._id;
    const userName = confirmDialog.user.name;
    try {
      setActionLoading(userId);
      await merchantService.activateUser(user.merchant_id, userId);
      
      // Close modal first
      setConfirmDialog({ isOpen: false, type: null, user: null });
      
      // Show success message
      showToast(
        `User "${userName}" berhasil diaktivasi. User dapat login sekarang.`,
        'success'
      );
      
      // Trigger custom event to update sidebar count
      window.dispatchEvent(new Event('pendingUsersUpdated'));
      
      // Refresh list after a short delay to ensure modal closes
      setTimeout(() => {
        fetchPendingUsers();
      }, 300);
    } catch (error) {
      showToast(error.message || 'Gagal mengaktivasi user', 'error');
      setConfirmDialog({ isOpen: false, type: null, user: null });
    } finally {
      setActionLoading(null);
    }
  };

  const confirmReject = async () => {
    const userId = confirmDialog.user._id;
    try {
      setActionLoading(userId);
      await merchantService.rejectUser(user.merchant_id, userId);
      
      // Close modal first
      setConfirmDialog({ isOpen: false, type: null, user: null });
      
      // Show success message
      showToast('User berhasil ditolak dan dihapus', 'success');
      
      // Trigger custom event to update sidebar count
      window.dispatchEvent(new Event('pendingUsersUpdated'));
      
      // Refresh list after a short delay to ensure modal closes
      setTimeout(() => {
        fetchPendingUsers();
      }, 300);
    } catch (error) {
      showToast(error.message || 'Gagal menolak user', 'error');
      setConfirmDialog({ isOpen: false, type: null, user: null });
    } finally {
      setActionLoading(null);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleDateString('id-ID', {
      day: '2-digit',
      month: 'long',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex justify-center items-center min-h-[400px]">
          <Loading size="lg" />
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-6">
          {/* Header */}
          <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Pending Users</h1>
          <p className="text-gray-600 mt-1">
            Kelola permintaan bergabung ke merchant Anda
          </p>
        </div>
        <Button
          variant="outline"
          onClick={fetchPendingUsers}
          disabled={loading}
        >
          Refresh
        </Button>
      </div>

      {/* Pending Users List */}
      {pendingUsers.length === 0 ? (
        <EmptyState
          icon={Users}
          title="Tidak ada pending users"
          description="Belum ada user yang menunggu aktivasi"
        />
      ) : (
        <div className="grid gap-4">
          {pendingUsers.map((pendingUser) => (
            <Card key={pendingUser._id} className="hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-start space-x-4 flex-1">
                  {/* Avatar */}
                  <div className="w-12 h-12 rounded-full bg-blue-100 flex items-center justify-center flex-shrink-0">
                    <Users className="w-6 h-6 text-blue-600" />
                  </div>

                  {/* User Info */}
                  <div className="flex-1 min-w-0">
                    <h3 className="text-lg font-semibold text-gray-900 truncate">
                      {pendingUser.name}
                    </h3>
                    <p className="text-gray-600 truncate">{pendingUser.email}</p>
                    
                    <div className="flex items-center mt-2 text-sm text-gray-500">
                      <Clock className="w-4 h-4 mr-1" />
                      <span>Requested: {formatDate(pendingUser.requested_at)}</span>
                    </div>

                    <div className="mt-2">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                        Pending Activation
                      </span>
                    </div>
                  </div>
                </div>

                {/* Action Buttons */}
                <div className="flex items-center space-x-2 ml-4">
                  <Button
                    variant="success"
                    size="sm"
                    onClick={() => handleApprove(pendingUser)}
                    disabled={actionLoading === pendingUser._id}
                    className="whitespace-nowrap"
                  >
                    <UserCheck className="w-4 h-4 mr-1" />
                    Approve
                  </Button>
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => handleReject(pendingUser)}
                    disabled={actionLoading === pendingUser._id}
                    className="whitespace-nowrap"
                  >
                    <UserX className="w-4 h-4 mr-1" />
                    Reject
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Confirm Dialog */}
      <ConfirmDialog
        isOpen={confirmDialog.isOpen}
        onClose={() => setConfirmDialog({ isOpen: false, type: null, user: null })}
        onConfirm={confirmDialog.type === 'approve' ? confirmApprove : confirmReject}
        title={confirmDialog.type === 'approve' ? 'Approve User' : 'Reject User'}
        message={
          confirmDialog.type === 'approve'
            ? `Apakah Anda yakin ingin mengaktivasi user "${confirmDialog.user?.name}"? User akan mendapatkan akses sebagai Accountant Merchant.`
            : `Apakah Anda yakin ingin menolak user "${confirmDialog.user?.name}"? Data user akan dihapus permanen.`
        }
        confirmText={confirmDialog.type === 'approve' ? 'Approve' : 'Reject'}
        confirmVariant={confirmDialog.type === 'approve' ? 'primary' : 'danger'}
      />
        </div>
      </div>
    </Layout>
  );
};

export default PendingUsersPage;
