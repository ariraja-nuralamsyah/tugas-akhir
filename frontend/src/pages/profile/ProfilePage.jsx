import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { User, Mail, Calendar, Edit2, Lock, LogOut, Key, Copy, RefreshCw } from 'lucide-react';
import Layout from '../../components/layout/Layout';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Avatar from '../../components/common/Avatar';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { formatDate } from '../../utils/formatters';
import EditProfileModal from '../../components/profile/EditProfileModal';
import ChangePasswordModal from '../../components/profile/ChangePasswordModal';
import merchantService from '../../services/merchantService';

const ProfilePage = () => {
  const { user, logout } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [showEditProfile, setShowEditProfile] = useState(false);
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [showLogoutDialog, setShowLogoutDialog] = useState(false);
  const [showRegenerateDialog, setShowRegenerateDialog] = useState(false);
  const [merchantData, setMerchantData] = useState(null);
  const [loadingMerchant, setLoadingMerchant] = useState(false);
  const [regenerating, setRegenerating] = useState(false);

  // Fetch merchant data if user is admin_merchant
  useEffect(() => {
    if (user?.role === 'admin_merchant' && user?.merchant_id) {
      fetchMerchantData();
    }
  }, [user]);

  const fetchMerchantData = async () => {
    try {
      setLoadingMerchant(true);
      const response = await merchantService.getMerchantById(user.merchant_id);
      setMerchantData(response.data);
    } catch (error) {
      console.error('Failed to fetch merchant data:', error);
    } finally {
      setLoadingMerchant(false);
    }
  };

  const handleCopyCode = () => {
    if (merchantData?.merchant_code) {
      navigator.clipboard.writeText(merchantData.merchant_code);
      showToast('Kode merchant berhasil disalin!', 'success');
    }
  };

  const handleRegenerateCode = async () => {
    try {
      setRegenerating(true);
      const response = await merchantService.regenerateMerchantCode(user.merchant_id);
      setMerchantData(response.data);
      showToast('Kode merchant berhasil di-generate ulang!', 'success');
      setShowRegenerateDialog(false);
    } catch (error) {
      showToast(error.message || 'Gagal regenerate kode merchant', 'error');
    } finally {
      setRegenerating(false);
    }
  };

  const handleLogout = async () => {
    try {
      await logout();
      showToast('Berhasil logout', 'success');
      navigate('/login');
    } catch {
      showToast('Gagal logout', 'error');
    }
  };

  return (
    <Layout>
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6">
        {/* Header */}
        <div className="mb-4 sm:mb-6 lg:mb-8">
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 mb-1 sm:mb-2">
            Profile
          </h1>
          <p className="text-sm sm:text-base text-gray-600">
            Kelola informasi akun Anda
          </p>
        </div>

        {/* Profile Card */}
        <Card className="mb-4 sm:mb-6">
          <div className="flex flex-col md:flex-row items-center md:items-start gap-4 sm:gap-6">
            {/* Avatar */}
            <div className="flex-shrink-0">
              <Avatar name={user?.name} size="xl" />
            </div>

            {/* User Info */}
            <div className="flex-1 text-center md:text-left">
              <h2 className="text-xl sm:text-2xl font-bold text-gray-900 mb-2">
                {user?.name}
              </h2>
              
              <div className="space-y-2 mb-3 sm:mb-4">
                <div className="flex items-center justify-center md:justify-start gap-2 text-gray-600">
                  <Mail className="w-4 h-4" />
                  <span className="text-xs sm:text-sm">{user?.email}</span>
                </div>
                
                <div className="flex items-center justify-center md:justify-start gap-2 text-gray-600">
                  <Calendar className="w-4 h-4" />
                  <span className="text-xs sm:text-sm">
                    Bergabung sejak {formatDate(user?.created_at, 'long')}
                  </span>
                </div>
              </div>

              <div className="flex flex-col sm:flex-row gap-2 sm:gap-3">
                <Button
                  onClick={() => setShowEditProfile(true)}
                  variant="primary"
                  className="flex items-center justify-center gap-2 w-full sm:w-auto text-sm sm:text-base"
                >
                  <Edit2 className="w-4 h-4" />
                  Edit Profile
                </Button>
                
                <Button
                  onClick={() => setShowChangePassword(true)}
                  variant="outline"
                  className="flex items-center justify-center gap-2 w-full sm:w-auto text-sm sm:text-base"
                >
                  <Lock className="w-4 h-4" />
                  Ubah Password
                </Button>
              </div>
            </div>
          </div>
        </Card>

        {/* Account Info */}
        <Card title="Informasi Akun" className="mb-4 sm:mb-6">
          <div className="space-y-3 sm:space-y-4">
            <div className="flex items-center justify-between py-2 sm:py-3 border-b border-gray-200">
              <div className="min-w-0 flex-1">
                <p className="text-xs sm:text-sm font-medium text-gray-900">Nama Lengkap</p>
                <p className="text-xs sm:text-sm text-gray-600 truncate">{user?.name}</p>
              </div>
              <User className="w-4 h-4 sm:w-5 sm:h-5 text-gray-400 flex-shrink-0" />
            </div>

            <div className="flex items-center justify-between py-2 sm:py-3 border-b border-gray-200">
              <div className="min-w-0 flex-1">
                <p className="text-xs sm:text-sm font-medium text-gray-900">Email</p>
                <p className="text-xs sm:text-sm text-gray-600 truncate">{user?.email}</p>
              </div>
              <Mail className="w-4 h-4 sm:w-5 sm:h-5 text-gray-400 flex-shrink-0" />
            </div>

            <div className="flex items-center justify-between py-2 sm:py-3">
              <div className="min-w-0 flex-1">
                <p className="text-xs sm:text-sm font-medium text-gray-900">Tanggal Bergabung</p>
                <p className="text-xs sm:text-sm text-gray-600">
                  {formatDate(user?.created_at, 'full')}
                </p>
              </div>
              <Calendar className="w-4 h-4 sm:w-5 sm:h-5 text-gray-400 flex-shrink-0" />
            </div>
          </div>
        </Card>

        {/* Merchant Code - Only for admin_merchant */}
        {user?.role === 'admin_merchant' && merchantData && (
          <Card title="Kode Merchant" className="mb-4 sm:mb-6 bg-blue-50 border-blue-200">
            <div className="space-y-3 sm:space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between py-2 sm:py-3 border-b border-blue-200 gap-3">
                <div className="flex-1">
                  <p className="text-xs sm:text-sm font-medium text-gray-900 mb-2">Kode Merchant Anda</p>
                  <div className="flex flex-col sm:flex-row items-start sm:items-center gap-2 sm:gap-3">
                    <code className="text-lg sm:text-xl lg:text-2xl font-bold text-blue-600 bg-white px-3 sm:px-4 py-1.5 sm:py-2 rounded-lg border-2 border-blue-300 w-full sm:w-auto text-center">
                      {merchantData.merchant_code}
                    </code>
                    <Button
                      onClick={handleCopyCode}
                      variant="outline"
                      size="sm"
                      className="flex items-center gap-2 w-full sm:w-auto text-xs sm:text-sm"
                    >
                      <Copy className="w-4 h-4" />
                      Copy
                    </Button>
                  </div>
                  <p className="text-xs text-gray-600 mt-2">
                    Bagikan kode ini kepada user yang ingin bergabung ke merchant Anda
                  </p>
                </div>
                <Key className="w-4 h-4 sm:w-5 sm:h-5 text-blue-500 flex-shrink-0 hidden sm:block" />
              </div>

              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between py-2 sm:py-3 gap-2 sm:gap-0">
                <div className="flex-1">
                  <p className="text-xs sm:text-sm font-medium text-gray-900">Regenerate Kode</p>
                  <p className="text-xs sm:text-sm text-gray-600">
                    Generate kode baru jika kode lama sudah tidak aman
                  </p>
                </div>
                <Button
                  onClick={() => setShowRegenerateDialog(true)}
                  variant="outline"
                  size="sm"
                  className="flex items-center justify-center gap-2 text-orange-600 border-orange-300 hover:bg-orange-50 w-full sm:w-auto text-xs sm:text-sm"
                  disabled={loadingMerchant}
                >
                  <RefreshCw className="w-4 h-4" />
                  Regenerate
                </Button>
              </div>
            </div>
          </Card>
        )}

        {/* Security */}
        <Card title="Keamanan" className="mb-4 sm:mb-6">
          <div className="space-y-3 sm:space-y-4">
            <div className="flex items-center justify-between py-2 sm:py-3 border-b border-gray-200 gap-3">
              <div className="flex-1 min-w-0">
                <p className="text-xs sm:text-sm font-medium text-gray-900">Password</p>
                <p className="text-xs sm:text-sm text-gray-600">••••••••</p>
              </div>
              <Button
                onClick={() => setShowChangePassword(true)}
                variant="outline"
                size="sm"
                className="text-xs sm:text-sm flex-shrink-0"
              >
                Ubah
              </Button>
            </div>

            <div className="flex items-center justify-between py-2 sm:py-3 gap-3">
              <div className="flex-1 min-w-0">
                <p className="text-xs sm:text-sm font-medium text-gray-900">Logout</p>
                <p className="text-xs sm:text-sm text-gray-600">Keluar dari akun Anda</p>
              </div>
              <Button
                onClick={() => setShowLogoutDialog(true)}
                variant="outline"
                size="sm"
                className="text-red-600 border-red-300 hover:bg-red-50 flex-shrink-0"
              >
                <LogOut className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </Card>

        {/* Danger Zone */}
        <Card className="border-red-200 bg-red-50">
          <div className="flex items-start gap-3 sm:gap-4">
            <div className="flex-shrink-0 w-8 h-8 sm:w-10 sm:h-10 bg-red-100 rounded-full flex items-center justify-center">
              <span className="text-red-600 text-lg sm:text-xl">⚠️</span>
            </div>
            <div className="flex-1 min-w-0">
              <h3 className="text-xs sm:text-sm font-semibold text-red-900 mb-1">
                Danger Zone
              </h3>
              <p className="text-xs sm:text-sm text-red-700 mb-2 sm:mb-3">
                Tindakan di bawah ini bersifat permanen dan tidak dapat dibatalkan.
              </p>
              <Button
                variant="outline"
                size="sm"
                className="text-red-600 border-red-300 hover:bg-red-100 text-xs sm:text-sm w-full sm:w-auto"
                disabled
              >
                Hapus Akun (Coming Soon)
              </Button>
            </div>
          </div>
        </Card>
      </div>

      {/* Modals */}
      <EditProfileModal
        isOpen={showEditProfile}
        onClose={() => setShowEditProfile(false)}
      />

      <ChangePasswordModal
        isOpen={showChangePassword}
        onClose={() => setShowChangePassword(false)}
      />

      <ConfirmDialog
        isOpen={showLogoutDialog}
        onClose={() => setShowLogoutDialog(false)}
        onConfirm={handleLogout}
        title="Konfirmasi Logout"
        message="Apakah Anda yakin ingin keluar dari akun?"
        confirmText="Ya, Keluar"
        cancelText="Batal"
        type="warning"
      />

      <ConfirmDialog
        isOpen={showRegenerateDialog}
        onClose={() => setShowRegenerateDialog(false)}
        onConfirm={handleRegenerateCode}
        title="Regenerate Kode Merchant"
        message="Apakah Anda yakin ingin generate kode merchant baru? Kode lama akan tidak berlaku lagi dan user yang belum terdaftar harus menggunakan kode baru."
        confirmText="Ya, Regenerate"
        cancelText="Batal"
        type="warning"
        loading={regenerating}
      />
    </Layout>
  );
};

export default ProfilePage;
