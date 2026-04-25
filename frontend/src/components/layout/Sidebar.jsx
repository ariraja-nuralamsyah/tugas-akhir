import { Link, useLocation } from 'react-router-dom';
import { LayoutDashboard, Wallet, MessageSquare, User, LogOut, FileText, Store, UserCheck, Tag, Upload, Menu, X, Package, ShoppingCart } from 'lucide-react';
import Avatar from '../common/Avatar';
import { useAuth } from '../../context/AuthContext';
import { useState, useEffect } from 'react';
import ConfirmDialog from '../common/ConfirmDialog';
import ProtectedComponent from '../common/ProtectedComponent';
import merchantService from '../../services/merchantService';

const Sidebar = () => {
  const location = useLocation();
  const { user, logout, isSuperAdmin } = useAuth();
  const [showLogoutDialog, setShowLogoutDialog] = useState(false);
  const [pendingCount, setPendingCount] = useState(0);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  // Fetch pending users count for admin_merchant
  useEffect(() => {
    if (user?.role === 'admin_merchant' && user?.merchant_id) {
      fetchPendingCount();
      
      // Refresh count every 30 seconds
      const interval = setInterval(fetchPendingCount, 30000);
      
      // Listen for custom event from PendingUsersPage
      const handlePendingUsersUpdate = () => {
        fetchPendingCount();
      };
      window.addEventListener('pendingUsersUpdated', handlePendingUsersUpdate);
      
      return () => {
        clearInterval(interval);
        window.removeEventListener('pendingUsersUpdated', handlePendingUsersUpdate);
      };
    }
  }, [user]);

  const fetchPendingCount = async () => {
    try {
      const response = await merchantService.getPendingUsers(user.merchant_id);
      setPendingCount(response.data?.length || 0);
    } catch (error) {
      // Silently fail - don't show error for background refresh
      console.error('Failed to fetch pending users count:', error);
    }
  };

  // Base navigation for all users
  const baseNavigation = [
    { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard, roles: ['admin_merchant', 'accountant_merchant'] },
    { name: 'Kasir / POS', href: '/sales', icon: ShoppingCart, roles: ['admin_merchant', 'accountant_merchant'] },
    { name: 'Produk', href: '/products', icon: Package, roles: ['admin_merchant', 'accountant_merchant'] },
    { name: 'Transaksi', href: '/transactions', icon: Wallet, roles: ['admin_merchant', 'accountant_merchant'] },
    { name: 'Import Transaksi', href: '/transactions/import', icon: Upload, roles: ['admin_merchant', 'accountant_merchant'] },
    { name: 'Kategori', href: '/categories', icon: Tag, roles: ['admin_merchant'] },
    { name: 'Laporan', href: '/reports', icon: FileText, roles: ['admin_merchant', 'accountant_merchant'] },
    { name: 'Chatbot', href: '/chatbot', icon: MessageSquare, roles: ['admin_merchant', 'accountant_merchant'] },
    { name: 'Pending Users', href: '/pending-users', icon: UserCheck, roles: ['admin_merchant'], badge: pendingCount },
  ];

  // Super admin navigation
  const superAdminNavigation = [
    // { name: 'Merchants', href: '/merchants', icon: Store, roles: ['super_admin'] },
    { name: 'Kategori', href: '/categories', icon: Tag, roles: ['super_admin', 'admin_merchant'] },
  ];

  // Profile is available for all
  const profileNavigation = [
    { name: 'Profile', href: '/profile', icon: User, roles: ['super_admin', 'admin_merchant', 'accountant_merchant'] },
  ];

  // Filter navigation based on user role
  const filterByRole = (navItems) => {
    return navItems.filter(item => 
      item.roles.includes(user?.role)
    );
  };

  // Combine navigation based on role
  const navigation = isSuperAdmin() 
    ? [...filterByRole(superAdminNavigation), ...filterByRole(profileNavigation)]
    : [...filterByRole(baseNavigation), ...filterByRole(profileNavigation)];

  const isActive = (path) => location.pathname === path;

  const handleLogoutClick = () => {
    setShowLogoutDialog(true);
  };

  const handleLogoutConfirm = async () => {
    setShowLogoutDialog(false);
    await logout();
  };

  return (
    <>
      {/* Mobile menu button */}
      <div className="md:hidden fixed top-0 left-0 right-0 z-40 bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
        <div className="flex items-center">
          <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-sm">FK</span>
          </div>
          <span className="ml-2 text-lg font-bold text-gray-900">FinanceKit</span>
        </div>
        <button
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          className="p-2 rounded-lg text-gray-600 hover:bg-gray-100"
        >
          {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
        </button>
      </div>

      {/* Mobile menu overlay */}
      {mobileMenuOpen && (
        <div
          className="md:hidden fixed inset-0 z-30 bg-black bg-opacity-50"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Sidebar - Desktop & Mobile */}
      <div className={`
        fixed inset-y-0 left-0 z-40 w-64 transform transition-transform duration-300 ease-in-out
        md:translate-x-0
        ${mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'}
      `}>
        <div className="flex flex-col h-full bg-white border-r border-gray-200 pt-5 pb-4 overflow-y-auto">
          {/* Logo */}
          <div className="flex items-center flex-shrink-0 px-4 mb-5">
            <div className="flex items-center">
              <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-sm">FK</span>
              </div>
              <span className="ml-2 text-xl font-bold text-gray-900">FinanceKit</span>
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-2 space-y-1">
            {navigation.map((item) => {
              const Icon = item.icon;
              const active = isActive(item.href);
              const showBadge = item.badge !== undefined && item.badge > 0;
              
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  onClick={() => setMobileMenuOpen(false)}
                  className={`
                    group flex items-center justify-between px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200
                    ${
                      active
                        ? 'bg-blue-50 text-blue-600'
                        : 'text-gray-700 hover:bg-gray-50 hover:text-gray-900'
                    }
                  `}
                >
                  <div className="flex items-center">
                    <Icon
                      className={`
                        mr-3 flex-shrink-0 h-5 w-5 transition-colors
                        ${active ? 'text-blue-600' : 'text-gray-400 group-hover:text-gray-500'}
                      `}
                    />
                    {item.name}
                  </div>
                  {showBadge && (
                    <span className="inline-flex items-center justify-center px-2 py-1 text-xs font-bold leading-none text-white bg-red-500 rounded-full">
                      {item.badge}
                    </span>
                  )}
                </Link>
              );
            })}
          </nav>

          {/* User Section */}
          <div className="flex-shrink-0 border-t border-gray-200 p-4">
            <div className="flex items-center">
              <Avatar name={user?.name} size="md" />
              <div className="ml-3 flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-900 truncate">{user?.name}</p>
                <p className="text-xs text-gray-500 truncate">{user?.email}</p>
              </div>
            </div>
            <button
              onClick={handleLogoutClick}
              className="mt-3 w-full flex items-center justify-center px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50 rounded-lg transition-colors"
            >
              <LogOut className="w-4 h-4 mr-2" />
              Keluar
            </button>
          </div>
        </div>
      </div>

      {/* Logout Confirmation Dialog */}
      <ConfirmDialog
        isOpen={showLogoutDialog}
        onClose={() => setShowLogoutDialog(false)}
        onConfirm={handleLogoutConfirm}
        title="Konfirmasi Logout"
        message="Apakah Anda yakin ingin keluar dari aplikasi?"
        confirmText="Ya, Keluar"
        cancelText="Batal"
        type="warning"
      />
    </>
  );
};

export default Sidebar;
